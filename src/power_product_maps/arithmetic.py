"""Elementary number-theory utilities for the tested parameter range."""

from __future__ import annotations


def is_prime(n: int) -> bool:
    """Return whether *n* is prime using deterministic trial division."""
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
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


def odd_primes_up_to(limit: int) -> list[int]:
    """Return all odd primes at most *limit*."""
    if not isinstance(limit, int):
        raise TypeError("limit must be an integer")
    if limit < 3:
        return []
    return [n for n in range(3, limit + 1, 2) if is_prime(n)]


def prime_factorization(n: int) -> dict[int, int]:
    """Return the prime factorization of a positive integer."""
    if not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 1:
        raise ValueError("n must be positive")
    factors: dict[int, int] = {}
    divisor = 2
    while divisor * divisor <= n:
        while n % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            n //= divisor
        divisor += 1 if divisor == 2 else 2
    if n > 1:
        factors[n] = factors.get(n, 0) + 1
    return factors


def primitive_root_prime(q: int) -> int:
    """Return the least primitive root modulo the prime *q*."""
    if not is_prime(q):
        raise ValueError(f"q={q} must be prime")
    if q == 2:
        return 1
    phi = q - 1
    factors = prime_factorization(phi)
    for candidate in range(2, q):
        if all(pow(candidate, phi // prime, q) != 1 for prime in factors):
            return candidate
    raise RuntimeError(f"no primitive root found modulo {q}")


def discrete_log_table(q: int, generator: int) -> list[int]:
    """Return a lookup table for logs to a primitive root modulo *q*."""
    if not is_prime(q):
        raise ValueError("q must be prime")
    if q > 2 and pow(generator, q - 1, q) != 1:
        raise ValueError("generator must be a unit modulo q")
    table = [-1] * q
    value = 1
    for exponent in range(q - 1):
        if table[value] != -1:
            raise ValueError("generator is not primitive modulo q")
        table[value] = exponent
        value = value * generator % q
    if value != 1:
        raise ValueError("invalid multiplicative cycle")
    return table


def multiplicative_order(b: int, q: int) -> int:
    """Return the multiplicative order of *b* modulo the prime *q*."""
    if not is_prime(q):
        raise ValueError("q must be prime")
    b %= q
    if b == 0:
        raise ValueError("b must be a unit modulo q")
    order = q - 1
    for prime in prime_factorization(q - 1):
        while order % prime == 0 and pow(b, order // prime, q) == 1:
            order //= prime
    return order

