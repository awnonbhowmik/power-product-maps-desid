"""Permutation criteria, obstructions, and collision certificates."""

from __future__ import annotations

import math

from .arithmetic import discrete_log_table, multiplicative_order, primitive_root_prime
from .canonical_maps import canonical_value


def is_permutation_naive(q: int, a: int, b: int) -> bool:
    """Test bijectivity by direct canonical evaluation."""
    return len({canonical_value(q, a, b, x) for x in range(1, q)}) == q - 1


def is_permutation_optimized(q: int, a: int, b: int) -> bool:
    """Test bijectivity exactly in discrete-log coordinates."""
    generator = primitive_root_prime(q)
    logs = discrete_log_table(q, generator)
    t = logs[b % q]
    seen = bytearray(q - 1)
    for x in range(1, q):
        exponent = (a * logs[x] + t * x) % (q - 1)
        if seen[exponent]:
            return False
        seen[exponent] = 1
    return True


def predicted_family(q: int, a: int, b: int) -> bool:
    """Test membership in either family of the classification conjecture."""
    n = q - 1
    b %= q
    return (b == 1 and math.gcd(a, n) == 1) or (
        b == q - 1 and a % 2 == 0 and math.gcd(a, n // 2) == 1
    )


def product_obstruction_passes(q: int, a: int, b: int) -> bool:
    """Return the necessary Wilson-product/quadratic-character condition."""
    character = pow(b % q, (q - 1) // 2, q)
    expected = 1 if a % 2 else q - 1
    return character == expected


def reflection_identity(q: int, a: int, b: int, x: int) -> bool:
    """Check ``L(q-x)/L(x)=(-1)^a b^(1-2x)`` without division."""
    if not 1 <= x <= q - 1:
        raise ValueError("x must lie in 1,...,q-1")
    left = canonical_value(q, a, b, q - x)
    right = canonical_value(q, a, b, x)
    factor = pow(-1, a, q) * pow(b, 1 - 2 * x, q) % q
    return left == right * factor % q


def reflection_collision_certificate(q: int, a: int, b: int) -> tuple[int, int] | None:
    """Return a reflected collision when one exists."""
    for x in range(1, q):
        y = q - x
        if x < y and canonical_value(q, a, b, x) == canonical_value(q, a, b, y):
            return x, y
    return None


def collision_certificate(q: int, a: int, b: int) -> tuple[int, int] | None:
    """Return the first collision, or ``None`` for a permutation."""
    first: dict[int, int] = {}
    for x in range(1, q):
        value = canonical_value(q, a, b, x)
        if value in first:
            return first[value], x
        first[value] = x
    return None


def has_order_based_reflection_obstruction(q: int, a: int, b: int) -> bool:
    """Apply the two proved order-based collision corollaries."""
    order = multiplicative_order(b, q)
    return (a % 2 == 0 and order % 2 == 1) or (a % 2 == 1 and order % 4 == 2)

