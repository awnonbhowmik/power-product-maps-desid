#!/usr/bin/env python3
"""Reproduce the prime-field census and deterministic prime-power checks.

For an odd prime q, 1 <= a <= q - 2, and b in F_q^*, this program checks
whether

    L_{a,b;q}(x) = x^a b^x (mod q),  x in {1,...,q-1},

is a permutation. It compares the observed maps with the two conjectured
families described in the accompanying work. It can also cross-check the
optimized census against direct modular evaluation and run deterministic
fixed-seed checks of the prime-power solution-count theorem.

Only the Python standard library is used.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

SOFTWARE_VERSION = "1.1.0"
REFERENCE_DIR = Path(__file__).resolve().parent
PROTECTED_REFERENCE_PATHS = {
    (REFERENCE_DIR / name).resolve()
    for name in (
        "census_summary_q503.csv",
        "reference_run.json",
        "verification_cases_seed20260801.csv",
        "verification_run.log",
    )
}
REPRODUCTION_COMMAND = [
    "python3",
    "supplementary/standalone_reproduction.py",
    "--limit",
    "503",
    "--output",
    "data/generated/reproduced_census_q503.csv",
    "--cases-output",
    "data/generated/reproduced_verification_cases.csv",
    "--log-output",
    "data/generated/reproduced_verification_run.log",
    "--count-checks",
    "600",
    "--seed",
    "20260801",
    "--direct-cross-check-limit",
    "101",
]


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    divisor = 3
    while divisor * divisor <= n:
        if n % divisor == 0:
            return False
        divisor += 2
    return True


def primes_up_to(limit: int) -> list[int]:
    return [n for n in range(3, limit + 1, 2) if is_prime(n)]


def prime_factors(n: int) -> list[int]:
    factors: list[int] = []
    divisor = 2
    while divisor * divisor <= n:
        if n % divisor == 0:
            factors.append(divisor)
            while n % divisor == 0:
                n //= divisor
        divisor += 1 if divisor == 2 else 2
    if n > 1:
        factors.append(n)
    return factors


def primitive_root_prime(q: int) -> int:
    if not is_prime(q):
        raise ValueError(f"q={q} is not prime")
    phi = q - 1
    factors = prime_factors(phi)
    for generator in range(2, q):
        if all(pow(generator, phi // prime, q) != 1 for prime in factors):
            return generator
    raise RuntimeError(f"no primitive root found modulo {q}")


def discrete_log_table(q: int, generator: int) -> list[int]:
    logs = [-1] * q
    value = 1
    for exponent in range(q - 1):
        logs[value] = exponent
        value = value * generator % q
    return logs


def is_power_product_permutation(q: int, a: int, b: int) -> bool:
    """Test a parameter pair by direct modular evaluation."""
    seen = bytearray(q)
    for x in range(1, q):
        output = pow(x, a, q) * pow(b, x, q) % q
        if seen[output]:
            return False
        seen[output] = 1
    return True


def is_log_coordinate_permutation(q: int, a: int, t: int, logs: Sequence[int]) -> bool:
    """Test a pair in discrete-log coordinates without the product shortcut."""
    seen = bytearray(q - 1)
    for x in range(1, q):
        output_log = (a * logs[x] + t * x) % (q - 1)
        if seen[output_log]:
            return False
        seen[output_log] = 1
    return True


def predicted_permutation(q: int, a: int, b: int) -> bool:
    n = q - 1
    family_i = b == 1 and math.gcd(a, n) == 1
    family_ii = b == q - 1 and a % 2 == 0 and math.gcd(a, n // 2) == 1
    return family_i or family_ii


@dataclass(frozen=True)
class CensusRow:
    q: int
    parameter_pairs: int
    predicted_count: int
    observed_count: int
    exceptions: int
    prime_diagonal_parameter_values: str
    prime_diagonal_permutation_count: int


@dataclass(frozen=True)
class PrimePowerCase:
    trial: int
    q: int
    e: int
    alpha: int
    a: int
    b: int
    c: int
    predicted_count: int
    observed_count: int
    mismatch: int


@dataclass(frozen=True)
class DirectCrossCheckResult:
    limit: int
    prime_count: int
    parameter_pairs: int
    mismatches: int


def census_prime(q: int) -> CensusRow:
    """Exhaustively enumerate all pairs using discrete-log coordinates.

    Writing b = g^t and x = g^ell_x, a collision-free map has output
    exponents a*ell_x + t*x modulo q - 1. The product obstruction classifies
    exactly half of all parameter pairs as nonpermutations before map outputs
    are evaluated. Every parameter pair is still enumerated and classified.
    """
    if q == 2 or not is_prime(q):
        raise ValueError("q must be an odd prime")
    n = q - 1
    generator = primitive_root_prime(q)
    logs = discrete_log_table(q, generator)
    seen = [0] * n
    stamp = 0

    def is_perm_at(a: int, t: int) -> bool:
        nonlocal stamp
        stamp += 1
        for x in range(1, q):
            output_log = (a * logs[x] + t * x) % n
            if seen[output_log] == stamp:
                return False
            seen[output_log] = stamp
        return True

    predicted_count = 0
    observed_count = 0
    exceptions = 0
    for a in range(1, q - 1):
        for t in range(n):
            b = pow(generator, t, q)
            predicted = predicted_permutation(q, a, b)
            predicted_count += int(predicted)

            # Wilson's product identity requires (-1)^a chi(b) = -1.
            # Since chi(g^t) = (-1)^t, a + t must be odd.
            observed = False if (a + t) % 2 == 0 else is_perm_at(a, t)
            observed_count += int(observed)
            exceptions += predicted != observed

    diagonal_values: list[str] = []
    for p in range(2, q):
        if is_prime(p) and is_perm_at(p % n, logs[p]):
            diagonal_values.append(str(p))

    phi_n = sum(math.gcd(k, n) == 1 for k in range(1, n + 1))
    predicted_formula = phi_n
    if q % 4 == 3 and q > 3:
        half = n // 2
        predicted_formula += sum(math.gcd(k, half) == 1 for k in range(1, half + 1))
    if predicted_count != predicted_formula:
        raise AssertionError(
            f"internal predicted-count mismatch for q={q}: "
            f"loop={predicted_count}, formula={predicted_formula}"
        )

    return CensusRow(
        q=q,
        parameter_pairs=(q - 2) * (q - 1),
        predicted_count=predicted_count,
        observed_count=observed_count,
        exceptions=exceptions,
        prime_diagonal_parameter_values=";".join(diagonal_values),
        prime_diagonal_permutation_count=len(diagonal_values),
    )


def write_census(rows: Sequence[CensusRow], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(asdict(rows[0])), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(asdict(row) for row in rows)


def direct_evaluation_cross_check(limit: int = 101) -> DirectCrossCheckResult:
    """Compare direct, optimized, and shortcut results for every pair."""
    if limit < 3:
        raise ValueError("direct cross-check limit must be at least 3")
    pair_count = 0
    primes = primes_up_to(limit)
    for q in primes:
        generator = primitive_root_prime(q)
        logs = discrete_log_table(q, generator)
        for a in range(1, q - 1):
            for b in range(1, q):
                pair_count += 1
                t = logs[b]
                direct = is_power_product_permutation(q, a, b)
                optimized = is_log_coordinate_permutation(q, a, t, logs)
                shortcut = False if (a + t) % 2 == 0 else optimized
                if direct != optimized:
                    raise AssertionError(
                        "direct/optimized permutation mismatch: "
                        f"q={q}, a={a}, b={b}, direct={direct}, optimized={optimized}"
                    )
                if direct != shortcut:
                    raise AssertionError(
                        "product-obstruction shortcut mismatch: "
                        f"q={q}, a={a}, b={b}, direct={direct}, shortcut={shortcut}"
                    )
    return DirectCrossCheckResult(limit, len(primes), pair_count, 0)


def multiplicative_order_mod_prime(b: int, q: int) -> int:
    order = q - 1
    for prime in prime_factors(order):
        while order % prime == 0 and pow(b, order // prime, q) == 1:
            order //= prime
    return order


def theorem_solution_count(q: int, e: int, alpha: int, a: int, b: int, c: int) -> int:
    """Count predicted by the nonsingular prime-power theorem."""
    if a % q == 0:
        raise ValueError("the theorem assumes q does not divide a")
    n = q - 1
    divisor = math.gcd(a, n)
    order = multiplicative_order_mod_prime(b % q, q)
    target = c * pow(alpha, -1, q) % q
    power_image_order = n // divisor
    product_order = math.lcm(power_image_order, order)
    if pow(target, product_order, q) != 1:
        return 0
    return divisor * math.gcd(order, power_image_order)


def brute_solution_count(q: int, e: int, alpha: int, a: int, b: int, c: int) -> int:
    modulus = q**e
    period = multiplicative_order_mod_prime(b % q, q) * modulus
    return sum(
        1
        for x in range(period)
        if x % q != 0
        and (alpha * pow(x, a, modulus) * pow(b, x, modulus) - c) % modulus == 0
    )


def deterministic_solution_count_cases(trials: int, seed: int) -> list[PrimePowerCase]:
    """Return the fixed-seed case sequence, failing at the first mismatch."""
    if trials < 0:
        raise ValueError("trials must be nonnegative")
    rng = random.Random(seed)
    cases: list[PrimePowerCase] = []
    for trial in range(1, trials + 1):
        q = rng.choice([3, 5, 7, 11, 13])
        e = rng.choice([1, 2, 3])
        modulus = q**e

        def unit() -> int:
            value = rng.randrange(1, modulus)
            while value % q == 0:
                value = rng.randrange(1, modulus)
            return value

        alpha, b, c = unit(), unit(), unit()
        a = rng.randrange(1, 3 * q + 1)
        while a % q == 0:
            a = rng.randrange(1, 3 * q + 1)

        predicted = theorem_solution_count(q, e, alpha, a, b, c)
        observed = brute_solution_count(q, e, alpha, a, b, c)
        case = PrimePowerCase(
            trial=trial,
            q=q,
            e=e,
            alpha=alpha,
            a=a,
            b=b,
            c=c,
            predicted_count=predicted,
            observed_count=observed,
            mismatch=int(predicted != observed),
        )
        cases.append(case)
        if case.mismatch:
            raise AssertionError(
                "prime-power count mismatch: "
                f"trial={trial}, q={q}, e={e}, alpha={alpha}, a={a}, "
                f"b={b}, c={c}, predicted={predicted}, observed={observed}"
            )
    return cases


def write_cases(cases: Sequence[PrimePowerCase], path: Path) -> None:
    fieldnames = list(PrimePowerCase.__dataclass_fields__)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(asdict(case) for case in cases)


def aggregate(rows: Sequence[CensusRow]) -> dict[str, int]:
    return {
        "prime_count": len(rows),
        "parameter_pairs": sum(row.parameter_pairs for row in rows),
        "predicted_count": sum(row.predicted_count for row in rows),
        "observed_count": sum(row.observed_count for row in rows),
        "exceptions": sum(row.exceptions for row in rows),
        "prime_diagonal_permutation_count": sum(
            row.prime_diagonal_permutation_count for row in rows
        ),
    }


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _prepare_output(path: Path, regenerate_reference: bool) -> Path:
    resolved = path.resolve()
    if resolved in PROTECTED_REFERENCE_PATHS and not regenerate_reference:
        raise ValueError(
            f"refusing to overwrite tracked reference artifact {path}; "
            "pass --regenerate-reference to replace it deliberately"
        )
    if path.exists() and not path.is_file():
        raise ValueError(f"output path is not a regular file: {path}")
    if path.parent.exists() and not path.parent.is_dir():
        raise ValueError(f"output parent is not a directory: {path.parent}")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _unique_case_count(cases: Sequence[PrimePowerCase]) -> int:
    return len({(case.q, case.e, case.alpha, case.a, case.b, case.c) for case in cases})


def _write_reference_summary(
    path: Path,
    census_path: Path,
    cases_path: Path,
    log_path: Path,
    rows: Sequence[CensusRow],
    cases: Sequence[PrimePowerCase],
    direct: DirectCrossCheckResult,
    seed: int,
) -> None:
    unique_cases = _unique_case_count(cases)
    summary = {
        "schema_version": 1,
        "software_version": SOFTWARE_VERSION,
        "release_tag": "v1.1.0",
        "release_status": "planned",
        "reproduction_command": REPRODUCTION_COMMAND,
        "prime_limit": rows[-1].q,
        "parameter_domains": {
            "a": "1 <= a <= q - 2",
            "b": "b in F_q^*",
        },
        "census_aggregates": aggregate(rows),
        "prime_power_verification": {
            "seed": seed,
            "total_trials": len(cases),
            "unique_trials": unique_cases,
            "repeated_selections": len(cases) - unique_cases,
            "mismatches": sum(case.mismatch for case in cases),
        },
        "direct_cross_check": asdict(direct),
        "result_sha256": {
            "census_summary_q503.csv": sha256(census_path),
            "verification_cases_seed20260801.csv": sha256(cases_path),
            "verification_run.log": sha256(log_path),
        },
    }
    path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=503, help="largest odd prime q to test")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/generated/reproduced_census_q503.csv"),
        help="per-prime summary CSV output path",
    )
    parser.add_argument(
        "--cases-output",
        type=Path,
        default=Path("data/generated/reproduced_verification_cases.csv"),
        help="deterministic prime-power case CSV output path",
    )
    parser.add_argument(
        "--log-output",
        type=Path,
        default=Path("data/generated/reproduced_verification_run.log"),
        help="deterministic verification log output path",
    )
    parser.add_argument(
        "--reference-summary-output",
        type=Path,
        help="optional structured summary output (full reference settings only)",
    )
    parser.add_argument(
        "--count-checks",
        type=int,
        default=600,
        help="number of deterministic fixed-seed prime-power checks",
    )
    parser.add_argument("--seed", type=int, default=20260801)
    parser.add_argument(
        "--direct-cross-check-limit",
        type=int,
        default=0,
        help="largest q for the direct-evaluation cross-check; 0 disables it",
    )
    parser.add_argument(
        "--regenerate-reference",
        action="store_true",
        help="allow deliberate replacement of tracked reference artifacts",
    )
    args = parser.parse_args()

    if args.limit < 3:
        parser.error("--limit must be at least 3")
    if args.count_checks < 0:
        parser.error("--count-checks must be nonnegative")
    if args.direct_cross_check_limit not in (0,) and args.direct_cross_check_limit < 3:
        parser.error("--direct-cross-check-limit must be 0 or at least 3")
    if args.reference_summary_output is not None and (
        args.limit != 503
        or args.count_checks != 600
        or args.seed != 20260801
        or args.direct_cross_check_limit != 101
    ):
        parser.error("--reference-summary-output requires the full reference settings")

    requested_paths = [args.output, args.cases_output, args.log_output]
    if args.reference_summary_output is not None:
        requested_paths.append(args.reference_summary_output)
    if len({path.resolve() for path in requested_paths}) != len(requested_paths):
        parser.error("output paths must be distinct")
    try:
        for path in requested_paths:
            _prepare_output(path, args.regenerate_reference)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    rows: list[CensusRow] = []
    log_lines: list[str] = []
    for q in primes_up_to(args.limit):
        row = census_prime(q)
        rows.append(row)
        log_lines.append(
            f"q={q:3d}: observed={row.observed_count:4d}, "
            f"predicted={row.predicted_count:4d}, exceptions={row.exceptions}"
        )
    write_census(rows, args.output)

    if args.direct_cross_check_limit:
        direct = direct_evaluation_cross_check(args.direct_cross_check_limit)
    else:
        direct = DirectCrossCheckResult(0, 0, 0, 0)
    log_lines.append(
        "Direct cross-check: "
        f"limit={direct.limit}, primes={direct.prime_count}, "
        f"parameter_pairs={direct.parameter_pairs}, mismatches={direct.mismatches}."
    )

    cases = deterministic_solution_count_cases(args.count_checks, args.seed)
    write_cases(cases, args.cases_output)
    unique_cases = _unique_case_count(cases)
    log_lines.append(
        f"Completed {len(rows)} odd primes through {args.limit}; "
        f"total conjecture exceptions={sum(row.exceptions for row in rows)}."
    )
    log_lines.append(
        f"Completed {len(cases)} deterministic prime-power checks with seed {args.seed}; "
        f"unique_cases={unique_cases}, repeated_selections={len(cases) - unique_cases}, "
        f"random_mismatches={sum(case.mismatch for case in cases)}."
    )
    log_text = "\n".join(log_lines) + "\n"
    args.log_output.write_text(log_text, encoding="utf-8", newline="\n")
    sys.stdout.write(log_text)

    if args.reference_summary_output is not None:
        _write_reference_summary(
            args.reference_summary_output,
            args.output,
            args.cases_output,
            args.log_output,
            rows,
            cases,
            direct,
            args.seed,
        )


if __name__ == "__main__":
    main()
