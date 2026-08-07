import subprocess
import sys
from pathlib import Path

import pytest

from supplementary.standalone_reproduction import (
    PROTECTED_REFERENCE_PATHS,
    _prepare_output,
    deterministic_solution_count_cases,
    direct_evaluation_cross_check,
)

ROOT = Path(__file__).resolve().parents[1]
STANDALONE = ROOT / "supplementary" / "standalone_reproduction.py"


def test_direct_evaluation_cross_check() -> None:
    result = direct_evaluation_cross_check(13)
    assert result.prime_count == 5
    assert result.parameter_pairs == 266
    assert result.mismatches == 0


def test_fixed_seed_case_generation_is_deterministic() -> None:
    first = deterministic_solution_count_cases(40, 20260801)
    second = deterministic_solution_count_cases(40, 20260801)
    assert first == second
    assert all(case.mismatch == 0 for case in first)


def test_protected_reference_requires_explicit_regeneration() -> None:
    reference = next(iter(PROTECTED_REFERENCE_PATHS))
    with pytest.raises(ValueError, match="refusing to overwrite"):
        _prepare_output(reference, regenerate_reference=False)


@pytest.mark.parametrize("arguments", [["--limit", "2"], ["--count-checks", "-1"]])
def test_invalid_cli_arguments_fail(arguments: list[str]) -> None:
    result = subprocess.run(
        [sys.executable, str(STANDALONE), *arguments],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    assert result.returncode != 0


def test_cli_creates_output_parents(tmp_path: Path) -> None:
    output = tmp_path / "nested" / "census.csv"
    cases = tmp_path / "nested" / "cases.csv"
    log = tmp_path / "nested" / "run.log"
    result = subprocess.run(
        [
            sys.executable,
            str(STANDALONE),
            "--limit",
            "3",
            "--output",
            str(output),
            "--cases-output",
            str(cases),
            "--log-output",
            str(log),
            "--count-checks",
            "0",
        ],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr.decode()
    assert output.is_file() and cases.is_file() and log.is_file()
