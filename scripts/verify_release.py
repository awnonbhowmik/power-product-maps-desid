#!/usr/bin/env python3
"""Fail-closed verification for release artifacts and computations."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SUPPLEMENTARY = ROOT / "supplementary"
MANIFEST = SUPPLEMENTARY / "SHA256SUMS.txt"
EXPECTED_AGGREGATES = ROOT / "data" / "expected" / "census_aggregates.json"
REFERENCE_CENSUS = SUPPLEMENTARY / "census_summary_q503.csv"
REFERENCE_CASES = SUPPLEMENTARY / "verification_cases_seed20260801.csv"
REFERENCE_LOG = SUPPLEMENTARY / "verification_run.log"
REFERENCE_SUMMARY = SUPPLEMENTARY / "reference_run.json"
MANIFEST_FILES = {
    "README_CODE_DATA.md",
    "census_summary_q503.csv",
    "reference_run.json",
    "standalone_reproduction.py",
    "verification_cases_seed20260801.csv",
    "verification_run.log",
}
CSV_FIELDS = [
    "q",
    "parameter_pairs",
    "predicted_count",
    "observed_count",
    "exceptions",
    "prime_diagonal_parameter_values",
    "prime_diagonal_permutation_count",
]
CASE_FIELDS = [
    "trial",
    "q",
    "e",
    "alpha",
    "a",
    "b",
    "c",
    "predicted_count",
    "observed_count",
    "mismatch",
]
MANIFEST_LINE = re.compile(r"([0-9a-f]{64})  ([^\r\n]+)")
NONNEGATIVE_INTEGER = re.compile(r"0|[1-9][0-9]*")


class VerificationError(RuntimeError):
    """Raised when a release invariant does not hold."""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_manifest(path: Path) -> dict[str, str]:
    """Parse a strict, flat SHA-256 manifest and reject unsafe entries."""
    if not path.is_file():
        raise VerificationError(f"manifest is missing: {path}")
    entries: dict[str, str] = {}
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = MANIFEST_LINE.fullmatch(line)
        if match is None:
            raise VerificationError(f"malformed manifest entry at line {line_number}")
        digest, filename = match.groups()
        pure = PurePosixPath(filename)
        if (
            pure.is_absolute()
            or len(pure.parts) != 1
            or filename in {".", ".."}
            or "\\" in filename
            or "\x00" in filename
            or re.match(r"^[A-Za-z]:", filename)
        ):
            raise VerificationError(f"unsafe manifest path at line {line_number}: {filename}")
        if filename in entries:
            raise VerificationError(f"duplicate manifest filename: {filename}")
        entries[filename] = digest
    if not entries:
        raise VerificationError("manifest contains no entries")
    return entries


def verify_manifest(path: Path = MANIFEST) -> dict[str, str]:
    entries = parse_manifest(path)
    if path.resolve() == MANIFEST.resolve() and set(entries) != MANIFEST_FILES:
        missing = sorted(MANIFEST_FILES - set(entries))
        extra = sorted(set(entries) - MANIFEST_FILES)
        raise VerificationError(f"manifest file set mismatch: missing={missing}, extra={extra}")
    base = path.parent.resolve()
    for filename, expected in entries.items():
        candidate = path.parent / filename
        if not candidate.is_file():
            raise VerificationError(f"manifest file is missing: {filename}")
        resolved = candidate.resolve()
        if resolved.parent != base:
            raise VerificationError(f"manifest path escapes its directory: {filename}")
        observed = sha256(candidate)
        if observed != expected:
            raise VerificationError(
                f"checksum mismatch for {filename}: expected={expected}, observed={observed}"
            )
    return entries


def is_prime(value: int) -> bool:
    if value < 2:
        return False
    if value % 2 == 0:
        return value == 2
    divisor = 3
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 2
    return True


def odd_primes_up_to(limit: int) -> list[int]:
    return [value for value in range(3, limit + 1, 2) if is_prime(value)]


def totient(value: int) -> int:
    return sum(math.gcd(candidate, value) == 1 for candidate in range(1, value + 1))


def predicted_count_formula(q: int) -> int:
    """Return the union size of the two documented conjectured families."""
    count = totient(q - 1)
    if q > 3 and q % 4 == 3:
        count += totient((q - 1) // 2)
    return count


def _parse_integer(row_number: int, field: str, value: str) -> int:
    if NONNEGATIVE_INTEGER.fullmatch(value) is None:
        raise VerificationError(f"invalid integer in CSV row {row_number}, field {field}")
    return int(value)


def validate_census(path: Path, limit: int, expected: dict[str, int]) -> dict[str, int]:
    """Independently validate the census schema, rows, formulas, and totals."""
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != CSV_FIELDS:
            raise VerificationError(
                f"unexpected census schema: expected={CSV_FIELDS}, observed={reader.fieldnames}"
            )
        raw_rows = list(reader)

    expected_primes = odd_primes_up_to(limit)
    if len(raw_rows) != len(expected_primes):
        raise VerificationError(
            "unexpected census row count: "
            f"expected={len(expected_primes)}, observed={len(raw_rows)}"
        )

    totals = {
        "prime_count": len(raw_rows),
        "parameter_pairs": 0,
        "predicted_count": 0,
        "observed_count": 0,
        "exceptions": 0,
        "prime_diagonal_permutation_count": 0,
    }
    for row_number, (row, expected_q) in enumerate(zip(raw_rows, expected_primes, strict=True), 2):
        if None in row or any(row[field] is None for field in CSV_FIELDS):
            raise VerificationError(f"malformed census row {row_number}")
        values = {
            field: _parse_integer(row_number, field, row[field])
            for field in CSV_FIELDS
            if field != "prime_diagonal_parameter_values"
        }
        q = values["q"]
        if q != expected_q:
            raise VerificationError(
                f"unexpected prime in CSV row {row_number}: expected={expected_q}, observed={q}"
            )
        expected_pairs = (q - 2) * (q - 1)
        if values["parameter_pairs"] != expected_pairs:
            raise VerificationError(f"parameter-pair formula mismatch at q={q}")
        if values["predicted_count"] != predicted_count_formula(q):
            raise VerificationError(f"conjectured-family count formula mismatch at q={q}")
        if values["predicted_count"] != values["observed_count"]:
            raise VerificationError(f"predicted/observed count mismatch at q={q}")
        if values["exceptions"] != 0:
            raise VerificationError(f"nonzero exception count at q={q}")

        diagonal_text = row["prime_diagonal_parameter_values"]
        diagonal_values = [] if not diagonal_text else diagonal_text.split(";")
        if any(NONNEGATIVE_INTEGER.fullmatch(value) is None for value in diagonal_values):
            raise VerificationError(f"invalid diagonal parameter value at q={q}")
        diagonal_integers = [int(value) for value in diagonal_values]
        if diagonal_integers != sorted(set(diagonal_integers)) or any(
            not is_prime(value) or not 2 <= value < q for value in diagonal_integers
        ):
            raise VerificationError(f"invalid diagonal parameter domain at q={q}")
        if values["prime_diagonal_permutation_count"] != len(diagonal_values):
            raise VerificationError(f"diagonal value/count mismatch at q={q}")
        if q == 3 and (diagonal_values != ["2"] or len(diagonal_values) != 1):
            raise VerificationError("q=3 must record diagonal parameter value 2 and count 1")

        for field in totals:
            if field != "prime_count":
                totals[field] += values[field]

    if totals != expected:
        raise VerificationError(
            f"census aggregate mismatch: expected={expected}, observed={totals}"
        )
    return totals


def validate_cases(path: Path, trials: int, expected_unique: int | None = None) -> int:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != CASE_FIELDS:
            raise VerificationError(
                f"unexpected case schema: expected={CASE_FIELDS}, observed={reader.fieldnames}"
            )
        rows = list(reader)
    if len(rows) != trials:
        raise VerificationError(
            f"unexpected deterministic case count: expected={trials}, observed={len(rows)}"
        )
    unique: set[tuple[int, ...]] = set()
    for row_number, row in enumerate(rows, 1):
        if None in row or any(row[field] is None for field in CASE_FIELDS):
            raise VerificationError(f"malformed deterministic case row {row_number + 1}")
        parsed = {field: _parse_integer(row_number + 1, field, row[field]) for field in CASE_FIELDS}
        if parsed["trial"] != row_number:
            raise VerificationError(f"nonsequential trial number at case row {row_number + 1}")
        if parsed["predicted_count"] != parsed["observed_count"] or parsed["mismatch"] != 0:
            raise VerificationError(f"prime-power mismatch at trial {row_number}")
        unique.add(
            tuple(parsed[field] for field in ("q", "e", "alpha", "a", "b", "c"))
        )
    if expected_unique is not None and len(unique) != expected_unique:
        raise VerificationError(
            f"unexpected unique case count: expected={expected_unique}, observed={len(unique)}"
        )
    return len(unique)


def compare_bytes(observed: Path, expected: Path, label: str) -> None:
    if observed.read_bytes() != expected.read_bytes():
        raise VerificationError(f"byte-for-byte comparison failed: {label}")


def run_checked(
    command: list[str], env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[bytes]:
    result = subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        stderr = result.stderr.decode("utf-8", errors="replace").strip()
        raise VerificationError(
            f"command failed with exit code {result.returncode}: "
            f"{' '.join(command)}; stderr={stderr}"
        )
    return result


def load_expected() -> dict[str, Any]:
    try:
        return json.loads(EXPECTED_AGGREGATES.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise VerificationError(f"cannot read expected aggregates: {error}") from error


def validate_reference_summary(expected: dict[str, Any]) -> dict[str, Any]:
    try:
        summary = json.loads(REFERENCE_SUMMARY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise VerificationError(f"cannot read reference summary: {error}") from error
    required = {
        "schema_version",
        "software_version",
        "release_tag",
        "release_status",
        "reproduction_command",
        "prime_limit",
        "parameter_domains",
        "census_aggregates",
        "prime_power_verification",
        "direct_cross_check",
        "result_sha256",
    }
    if set(summary) != required:
        raise VerificationError("reference summary schema mismatch")
    if summary["schema_version"] != 1 or summary["software_version"] != "1.1.0":
        raise VerificationError("reference summary version mismatch")
    if summary["release_tag"] != "v1.1.0" or summary["release_status"] != "planned":
        raise VerificationError("reference summary release metadata mismatch")
    if summary["prime_limit"] != 503 or summary["census_aggregates"] != expected["q503"]:
        raise VerificationError("reference summary census metadata mismatch")
    expected_prime_power = expected["prime_power"]
    if expected_prime_power != {
        "random_mismatches": 0,
        "random_trials": 600,
        "repeated_selections": 17,
        "seed": 20260801,
        "unique_trials": 583,
    }:
        raise VerificationError("documented prime-power aggregates are invalid")
    if summary["prime_power_verification"] != {
        "seed": expected_prime_power["seed"],
        "total_trials": expected_prime_power["random_trials"],
        "unique_trials": expected_prime_power["unique_trials"],
        "repeated_selections": expected_prime_power["repeated_selections"],
        "mismatches": expected_prime_power["random_mismatches"],
    }:
        raise VerificationError("reference summary prime-power metadata mismatch")
    expected_direct = expected["direct_cross_check"]
    if expected_direct != {
        "limit": 101,
        "prime_count": 25,
        "parameter_pairs": 72566,
        "mismatches": 0,
    }:
        raise VerificationError("documented direct cross-check aggregates are invalid")
    if summary["direct_cross_check"] != expected_direct:
        raise VerificationError("reference summary direct cross-check metadata mismatch")
    result_files = {
        "census_summary_q503.csv": REFERENCE_CENSUS,
        "verification_cases_seed20260801.csv": REFERENCE_CASES,
        "verification_run.log": REFERENCE_LOG,
    }
    observed_hashes = {name: sha256(path) for name, path in result_files.items()}
    if summary["result_sha256"] != observed_hashes:
        raise VerificationError("reference summary result hashes do not match tracked files")
    return summary


def _subprocess_environment() -> dict[str, str]:
    environment = os.environ.copy()
    source = str(ROOT / "src")
    prior = environment.get("PYTHONPATH")
    environment["PYTHONPATH"] = source if not prior else source + os.pathsep + prior
    return environment


def verify(mode: str) -> dict[str, Any]:
    entries = verify_manifest()
    expected = load_expected()
    validate_reference_summary(expected)
    if mode == "manifest-only":
        return {"manifest_entries": len(entries), "mode": mode, "status": "ok"}

    full = mode == "full"
    limit = 503 if full else 101
    trials = 600 if full else 40
    expected_aggregates = expected[f"q{limit}"]
    environment = _subprocess_environment()

    with tempfile.TemporaryDirectory(prefix="power-product-release-") as temporary:
        temp = Path(temporary)
        standalone_census = temp / "standalone.csv"
        package_census = temp / "package.csv"
        cases = temp / "cases.csv"
        log = temp / "verification.log"
        reference_summary = temp / "reference_run.json"
        standalone_command = [
            sys.executable,
            str(SUPPLEMENTARY / "standalone_reproduction.py"),
            "--limit",
            str(limit),
            "--output",
            str(standalone_census),
            "--cases-output",
            str(cases),
            "--log-output",
            str(log),
            "--count-checks",
            str(trials),
            "--seed",
            "20260801",
            "--direct-cross-check-limit",
            "101",
        ]
        if full:
            standalone_command.extend(
                ["--reference-summary-output", str(reference_summary)]
            )
        standalone_result = run_checked(standalone_command)
        if standalone_result.stdout != log.read_bytes():
            raise VerificationError("standalone stdout and generated log differ")

        package_script = "run_full_census.py" if full else "run_quick_census.py"
        package_command = [
            sys.executable,
            str(ROOT / "scripts" / package_script),
            "--output",
            str(package_census),
        ]
        run_checked(package_command, environment)
        compare_bytes(standalone_census, package_census, "standalone/package census")
        totals = validate_census(standalone_census, limit, expected_aggregates)
        unique_cases = validate_cases(cases, trials, 583 if full else None)

        lifting_result = run_checked(
            [
                sys.executable,
                str(ROOT / "scripts" / "verify_prime_power_counts.py"),
                "--trials",
                str(trials),
                "--seed",
                "20260801",
            ],
            environment,
        )
        try:
            lifting = json.loads(lifting_result.stdout)
        except json.JSONDecodeError as error:
            raise VerificationError("package prime-power verifier emitted invalid JSON") from error
        if lifting["random_mismatches"] != 0 or lifting["exhaustive_small_mismatches"] != 0:
            raise VerificationError("package prime-power verification reported mismatches")

        direct_line = (
            b"Direct cross-check: limit=101, primes=25, "
            b"parameter_pairs=72566, mismatches=0.\n"
        )
        if direct_line not in log.read_bytes():
            raise VerificationError("direct-evaluation cross-check result is missing")

        if full:
            compare_bytes(standalone_census, REFERENCE_CENSUS, "standalone/reference census")
            compare_bytes(package_census, REFERENCE_CENSUS, "package/reference census")
            compare_bytes(cases, REFERENCE_CASES, "deterministic case file")
            compare_bytes(log, REFERENCE_LOG, "verification log")
            compare_bytes(reference_summary, REFERENCE_SUMMARY, "structured reference summary")

    return {
        "direct_cross_check_pairs": 72566,
        "manifest_entries": len(entries),
        "mode": mode,
        "parameter_pairs": totals["parameter_pairs"],
        "prime_count": totals["prime_count"],
        "prime_power_trials": trials,
        "prime_power_unique_trials": unique_cases,
        "status": "ok",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--quick", action="store_true", help="verify computations through q=101")
    modes.add_argument("--full", action="store_true", help="verify all q<=503 release artifacts")
    modes.add_argument(
        "--manifest-only",
        action="store_true",
        help="validate the checksum manifest without running computations",
    )
    args = parser.parse_args()
    mode = "full" if args.full else "quick" if args.quick else "manifest-only"
    try:
        summary = verify(mode)
    except (KeyError, OSError, TypeError, ValueError, VerificationError) as error:
        print(json.dumps({"error": str(error), "mode": mode, "status": "error"}, sort_keys=True))
        raise SystemExit(1) from error
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
