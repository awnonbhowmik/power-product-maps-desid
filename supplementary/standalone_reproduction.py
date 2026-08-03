#!/usr/bin/env python3
"""Reproducible computations for canonical power-product maps.

For an odd prime q, a in {1,...,q-2}, and b in F_q^*, this program
checks whether

    L_{a,b;q}(x) = x^a b^x (mod q),  x in {1,...,q-1},

is a permutation.  It compares the observed maps with the two conjectured
families in the accompanying manuscript and can also run randomized checks
of the prime-power solution-count theorem.

Only the Python standard library is used.
"""
from __future__ import annotations

import argparse
import csv
import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def primes_up_to(limit: int) -> list[int]:
    return [n for n in range(3, limit + 1, 2) if is_prime(n)]


def prime_factors(n: int) -> list[int]:
    factors: list[int] = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            factors.append(d)
            while n % d == 0:
                n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        factors.append(n)
    return factors


def primitive_root_prime(q: int) -> int:
    if not is_prime(q):
        raise ValueError(f"q={q} is not prime")
    phi = q - 1
    factors = prime_factors(phi)
    for g in range(2, q):
        if all(pow(g, phi // p, q) != 1 for p in factors):
            return g
    raise RuntimeError(f"No primitive root found modulo {q}")


def discrete_log_table(q: int, g: int) -> list[int]:
    logs = [-1] * q
    value = 1
    for exponent in range(q - 1):
        logs[value] = exponent
        value = (value * g) % q
    return logs


def is_power_product_permutation(q: int, a: int, b: int) -> bool:
    seen = bytearray(q)
    for x in range(1, q):
        y = (pow(x, a, q) * pow(b, x, q)) % q
        if seen[y]:
            return False
        seen[y] = 1
    return True


def predicted_permutation(q: int, a: int, b: int) -> bool:
    n = q - 1
    family_i = b == 1 and math.gcd(a, n) == 1
    family_ii = b == q - 1 and a % 2 == 0 and math.gcd(a, n // 2) == 1
    return family_i or family_ii


def collision_certificate(q: int, a: int, b: int) -> tuple[int, int] | None:
    values: dict[int, int] = {}
    for x in range(1, q):
        y = (pow(x, a, q) * pow(b, x, q)) % q
        if y in values:
            return values[y], x
        values[y] = x
    return None


@dataclass(frozen=True)
class CensusRow:
    q: int
    parameter_pairs: int
    predicted_count: int
    observed_count: int
    exceptions: int
    original_specialization_permutations: str


def census_prime(q: int) -> CensusRow:
    """Exhaustively enumerate all (a,b) using discrete-log coordinates.

    Writing b=g^t and x=g^{ell_x}, a collision-free map has output
    exponents a*ell_x+t*x modulo q-1.  A timestamp array avoids clearing
    the ``seen`` table for every parameter pair.  The product obstruction
    skips exactly half of all pairs before the full test.
    """
    n = q - 1
    g = primitive_root_prime(q)
    logs = discrete_log_table(q, g)
    seen = [0] * n
    stamp = 0

    def is_perm_at(a: int, t: int) -> bool:
        nonlocal stamp
        stamp += 1
        current = stamp
        for x in range(1, q):
            ylog = (a * logs[x] + t * x) % n
            if seen[ylog] == current:
                return False
            seen[ylog] = current
        return True

    predicted_count = 0
    observed_count = 0
    exceptions = 0

    for a in range(1, q - 1):
        for t in range(n):
            b = pow(g, t, q)
            predicted = predicted_permutation(q, a, b)
            predicted_count += int(predicted)

            # Product obstruction: (-1)^a * chi(b) = -1, and
            # chi(g^t)=(-1)^t.  Hence a+t must be odd.
            observed = False if (a + t) % 2 == 0 else is_perm_at(a, t)
            observed_count += int(observed)
            if predicted != observed:
                exceptions += 1

    original_pairs: list[str] = []
    for p in range(2, q):
        if is_prime(p):
            t = logs[p]
            if is_perm_at(p % n, t):
                original_pairs.append(str(p))

    phi_n = sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)
    predicted_formula = phi_n
    if q % 4 == 3 and q > 3:
        half = n // 2
        predicted_formula += sum(1 for k in range(1, half + 1) if math.gcd(k, half) == 1)
    if predicted_count != predicted_formula:
        raise AssertionError(
            f"Internal predicted-count mismatch for q={q}: "
            f"loop={predicted_count}, formula={predicted_formula}"
        )

    return CensusRow(
        q=q,
        parameter_pairs=(q - 2) * (q - 1),
        predicted_count=predicted_count,
        observed_count=observed_count,
        exceptions=exceptions,
        original_specialization_permutations=";".join(original_pairs),
    )


def write_census(rows: Sequence[CensusRow], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "q",
                "parameter_pairs",
                "predicted_count",
                "observed_count",
                "exceptions",
                "prime_diagonal_permutations",
            ]
        )
        for row in rows:
            writer.writerow(
                [
                    row.q,
                    row.parameter_pairs,
                    row.predicted_count,
                    row.observed_count,
                    row.exceptions,
                    row.original_specialization_permutations,
                ]
            )


def multiplicative_order_mod_prime(b: int, q: int) -> int:
    n = q - 1
    order = n
    for p in prime_factors(n):
        while order % p == 0 and pow(b, order // p, q) == 1:
            order //= p
    return order


def subgroup_members(q: int, generator: int, order: int) -> set[int]:
    return {pow(generator, k, q) for k in range(order)}


def theorem_solution_count(q: int, e: int, alpha: int, a: int, b: int, c: int) -> int:
    """Count predicted by the nonsingular prime-power theorem."""
    if a % q == 0:
        raise ValueError("The theorem assumes q does not divide a")
    n = q - 1
    d = math.gcd(a, n)
    m = multiplicative_order_mod_prime(b % q, q)
    t = (c * pow(alpha, -1, q)) % q
    h_order = n // d
    hk_order = math.lcm(h_order, m)
    if pow(t, hk_order, q) != 1:
        return 0
    return d * math.gcd(m, h_order)


def brute_solution_count(q: int, e: int, alpha: int, a: int, b: int, c: int) -> int:
    modulus = q**e
    m = multiplicative_order_mod_prime(b % q, q)
    period = m * modulus
    return sum(
        1
        for x in range(period)
        if x % q != 0 and (alpha * pow(x, a, modulus) * pow(b, x, modulus) - c) % modulus == 0
    )


def randomized_solution_count_checks(trials: int, seed: int) -> None:
    rng = random.Random(seed)
    small_primes = [3, 5, 7, 11, 13]
    for trial in range(1, trials + 1):
        q = rng.choice(small_primes)
        e = rng.choice([1, 2, 3])
        modulus = q**e
        alpha = rng.randrange(1, modulus)
        while alpha % q == 0:
            alpha = rng.randrange(1, modulus)
        b = rng.randrange(1, modulus)
        while b % q == 0:
            b = rng.randrange(1, modulus)
        c = rng.randrange(1, modulus)
        while c % q == 0:
            c = rng.randrange(1, modulus)
        a = rng.randrange(1, 3 * q + 1)
        while a % q == 0:
            a = rng.randrange(1, 3 * q + 1)

        predicted = theorem_solution_count(q, e, alpha, a, b, c)
        observed = brute_solution_count(q, e, alpha, a, b, c)
        if predicted != observed:
            raise AssertionError(
                "Prime-power count mismatch: "
                f"trial={trial}, q={q}, e={e}, alpha={alpha}, a={a}, "
                f"b={b}, c={c}, predicted={predicted}, observed={observed}"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=503, help="largest odd prime q to test")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("census_summary_q503.csv"),
        help="per-prime summary CSV output path",
    )
    parser.add_argument(
        "--count-checks",
        type=int,
        default=600,
        help="number of randomized prime-power theorem checks",
    )
    parser.add_argument("--seed", type=int, default=20260801)
    args = parser.parse_args()

    primes = primes_up_to(args.limit)
    rows: list[CensusRow] = []
    for q in primes:
        row = census_prime(q)
        rows.append(row)
        print(
            f"q={q:3d}: observed={row.observed_count:4d}, "
            f"predicted={row.predicted_count:4d}, exceptions={row.exceptions}"
        )
    write_census(rows, args.output)

    randomized_solution_count_checks(args.count_checks, args.seed)
    exception_total = sum(row.exceptions for row in rows)
    print(
        f"Completed {len(rows)} odd primes through {args.limit}; "
        f"total conjecture exceptions={exception_total}."
    )
    print(
        f"Completed {args.count_checks} randomized prime-power solution-count checks "
        f"with seed {args.seed}."
    )


if __name__ == "__main__":
    main()
