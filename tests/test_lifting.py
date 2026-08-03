import pytest

from power_product_maps.lifting import brute_solution_count, theorem_solution_count
from power_product_maps.verification import (
    exhaustive_small_prime_power_checks,
    randomized_prime_power_checks,
)


def test_known_counts() -> None:
    for e in (1, 2, 3):
        assert theorem_solution_count(5, e, 1, 1, 2, 3) == brute_solution_count(5, e, 1, 1, 2, 3)


def test_exhaustive_small() -> None:
    assert exhaustive_small_prime_power_checks() == 0


def test_fixed_seed_random() -> None:
    assert randomized_prime_power_checks(40, 20260801).mismatches == 0


def test_singular_and_nonunit_rejected() -> None:
    with pytest.raises(ValueError):
        theorem_solution_count(5, 2, 1, 5, 2, 1)
    with pytest.raises(ValueError):
        theorem_solution_count(5, 2, 5, 1, 2, 1)
