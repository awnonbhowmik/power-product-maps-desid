"""Solution counts for nonsingular prime-power congruences."""

from __future__ import annotations

import math

from .arithmetic import is_prime, multiplicative_order


def _validate(q: int, e: int, alpha: int, a: int, b: int, c: int) -> None:
    if not is_prime(q) or q == 2:
        raise ValueError("q must be an odd prime")
    if e < 1:
        raise ValueError("e must be positive")
    if a < 1:
        raise ValueError("a must be positive")
    if any(value % q == 0 for value in (alpha, b, c)):
        raise ValueError("alpha, b, and c must be q-adic units")


def theorem_solution_count(q: int, e: int, alpha: int, a: int, b: int, c: int) -> int:
    """Return the proved count over the period ``ord_q(b) q^e``."""
    _validate(q, e, alpha, a, b, c)
    if a % q == 0:
        raise ValueError("the nonsingular theorem assumes q does not divide a")
    n = q - 1
    d = math.gcd(a, n)
    order = multiplicative_order(b, q)
    target = c * pow(alpha, -1, q) % q
    power_image_order = n // d
    product_order = math.lcm(power_image_order, order)
    if pow(target, product_order, q) != 1:
        return 0
    return d * math.gcd(order, power_image_order)


def brute_solution_count(q: int, e: int, alpha: int, a: int, b: int, c: int) -> int:
    """Exhaustively count unit solutions over the theorem's common period."""
    _validate(q, e, alpha, a, b, c)
    modulus = q**e
    period = multiplicative_order(b, q) * modulus
    return sum(
        1
        for x in range(period)
        if x % q != 0
        and (alpha * pow(x, a, modulus) * pow(b, x, modulus) - c) % modulus == 0
    )

