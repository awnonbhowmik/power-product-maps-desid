import math

from power_product_maps.permutation import is_permutation_naive, is_permutation_optimized


def test_power_permutation_family() -> None:
    for q in (3, 5, 7, 11, 13, 17, 19, 23):
        for a in range(1, q - 1):
            assert is_permutation_naive(q, a, 1) == (math.gcd(a, q - 1) == 1)


def test_minus_one_classification() -> None:
    for q in (3, 5, 7, 11, 13, 17, 19, 23):
        for a in range(1, q - 1):
            expected = a % 2 == 0 and math.gcd(a, (q - 1) // 2) == 1
            assert is_permutation_naive(q, a, q - 1) == expected


def test_optimized_agrees_with_naive() -> None:
    for q in (3, 5, 7, 11, 13):
        for a in range(1, q - 1):
            for b in range(1, q):
                assert is_permutation_optimized(q, a, b) == is_permutation_naive(q, a, b)


def test_representative_nonpermutations() -> None:
    assert not is_permutation_naive(7, 2, 1)
    assert not is_permutation_naive(11, 1, 2)
    assert not is_permutation_naive(13, 4, 3)
