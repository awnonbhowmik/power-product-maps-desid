"""Canonical representative-dependent power--product maps."""

from __future__ import annotations

from .arithmetic import is_prime


def _validate(q: int, a: int, b: int, x: int) -> None:
    if not is_prime(q) or q == 2:
        raise ValueError("q must be an odd prime")
    if a < 0:
        raise ValueError("a must be nonnegative")
    if not 1 <= x <= q - 1:
        raise ValueError("x must be the canonical representative in 1,...,q-1")
    if b % q == 0:
        raise ValueError("b must be nonzero modulo q")


def canonical_value(q: int, a: int, b: int, x: int) -> int:
    """Evaluate ``L_{a,b;q}(x)=x^a b^x mod q`` on canonical *x*."""
    _validate(q, a, b, x)
    return pow(x, a, q) * pow(b, x, q) % q


def scaled_value(q: int, alpha: int, a: int, b: int, x: int) -> int:
    """Evaluate the nonzero scalar multiple of the canonical map."""
    _validate(q, a, b, x)
    if alpha % q == 0:
        raise ValueError("alpha must be nonzero modulo q")
    return alpha * canonical_value(q, a, b, x) % q


def image(q: int, a: int, b: int) -> tuple[int, ...]:
    """Return map values in canonical input order."""
    return tuple(canonical_value(q, a, b, x) for x in range(1, q))

