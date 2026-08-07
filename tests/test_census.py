import pytest

from power_product_maps.census import aggregate, run_census


def test_quick_census_totals() -> None:
    result = aggregate(run_census(101))
    assert result == {
        "prime_count": 25,
        "parameter_pairs": 72_566,
        "predicted_count": 631,
        "observed_count": 631,
        "exceptions": 0,
        "prime_diagonal_permutation_count": 1,
    }


@pytest.mark.slow
def test_full_census_totals() -> None:
    result = aggregate(run_census(503))
    assert result == {
        "prime_count": 95,
        "parameter_pairs": 7_222_070,
        "predicted_count": 12_931,
        "observed_count": 12_931,
        "exceptions": 0,
        "prime_diagonal_permutation_count": 1,
    }


def test_diagonal_schema_is_explicit_at_q3() -> None:
    row = run_census(3)[0]
    assert row.prime_diagonal_parameter_values == "2"
    assert row.prime_diagonal_permutation_count == 1
