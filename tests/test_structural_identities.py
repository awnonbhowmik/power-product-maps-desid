import pytest

from power_product_maps.canonical_maps import canonical_value, scaled_value
from power_product_maps.permutation import (
    collision_certificate,
    product_obstruction_passes,
    reflection_collision_certificate,
    reflection_identity,
)


def test_scalar_invariance() -> None:
    for q in (5, 7, 11):
        for a in range(1, q - 1):
            for b in range(1, q):
                base = [canonical_value(q, a, b, x) for x in range(1, q)]
                scaled = [scaled_value(q, 2, a, b, x) for x in range(1, q)]
                assert len(set(base)) == len(set(scaled))


def test_product_obstruction_is_necessary() -> None:
    for q in (3, 5, 7, 11, 13):
        for a in range(1, q - 1):
            for b in range(1, q):
                if collision_certificate(q, a, b) is None:
                    assert product_obstruction_passes(q, a, b)


def test_reflection_identity_and_certificate() -> None:
    for x in range(1, 10):
        assert reflection_identity(11, 4, 3, x)
    certificate = reflection_collision_certificate(11, 2, 3)
    if certificate is not None:
        x, y = certificate
        assert canonical_value(11, 2, 3, x) == canonical_value(11, 2, 3, y)


def test_canonical_representative_validation() -> None:
    with pytest.raises(ValueError):
        canonical_value(7, 2, 3, 0)
    with pytest.raises(ValueError):
        canonical_value(8, 2, 3, 1)
