import hashlib
from pathlib import Path

import pytest

from power_product_maps.census import run_census, write_summary
from scripts.verify_release import (
    VerificationError,
    parse_manifest,
    predicted_count_formula,
    validate_census,
    verify_manifest,
)


def test_manifest_parser_and_hash_validation(tmp_path: Path) -> None:
    artifact = tmp_path / "artifact.txt"
    artifact.write_bytes(b"deterministic\n")
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    manifest = tmp_path / "SHA256SUMS.txt"
    manifest.write_text(f"{digest}  artifact.txt\n", encoding="utf-8")
    assert verify_manifest(manifest) == {"artifact.txt": digest}


@pytest.mark.parametrize(
    "contents, message",
    [
        ("not-a-checksum  file.txt\n", "malformed"),
        (f"{'0' * 64}  ../file.txt\n", "unsafe"),
        (f"{'0' * 64}  C:\\file.txt\n", "unsafe"),
        (f"{'0' * 64}  file.txt\n{'1' * 64}  file.txt\n", "duplicate"),
    ],
)
def test_manifest_parser_rejects_bad_entries(
    tmp_path: Path, contents: str, message: str
) -> None:
    manifest = tmp_path / "SHA256SUMS.txt"
    manifest.write_text(contents, encoding="utf-8")
    with pytest.raises(VerificationError, match=message):
        parse_manifest(manifest)


def test_independent_census_schema_validation(tmp_path: Path) -> None:
    output = tmp_path / "q3.csv"
    write_summary(run_census(3), output)
    expected = {
        "prime_count": 1,
        "parameter_pairs": 2,
        "predicted_count": 1,
        "observed_count": 1,
        "exceptions": 0,
        "prime_diagonal_permutation_count": 1,
    }
    assert validate_census(output, 3, expected) == expected
    assert predicted_count_formula(3) == 1
    assert predicted_count_formula(7) == 4


def test_census_validator_rejects_schema_mutation(tmp_path: Path) -> None:
    output = tmp_path / "bad.csv"
    output.write_text("q,parameter_pairs\n3,2\n", encoding="utf-8")
    with pytest.raises(VerificationError, match="schema"):
        validate_census(output, 3, {})
