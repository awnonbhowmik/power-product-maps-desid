"""Deterministic cross-check workflows."""

from __future__ import annotations

import random
from dataclasses import dataclass

from .lifting import brute_solution_count, theorem_solution_count


@dataclass(frozen=True)
class VerificationResult:
    trials: int
    seed: int
    mismatches: int


def randomized_prime_power_checks(trials: int = 600, seed: int = 20260801) -> VerificationResult:
    """Compare theorem and brute-force counts on fixed-seed small cases."""
    if trials < 0:
        raise ValueError("trials must be nonnegative")
    rng = random.Random(seed)
    mismatches = 0
    for _ in range(trials):
        q = rng.choice([3, 5, 7, 11, 13])
        e = rng.choice([1, 2, 3])
        modulus = q**e

        def unit() -> int:
            value = rng.randrange(1, modulus)
            while value % q == 0:
                value = rng.randrange(1, modulus)
            return value

        alpha, b, c = unit(), unit(), unit()
        a = rng.randrange(1, 3 * q + 1)
        while a % q == 0:
            a = rng.randrange(1, 3 * q + 1)
        predicted = theorem_solution_count(q, e, alpha, a, b, c)
        observed = brute_solution_count(q, e, alpha, a, b, c)
        mismatches += predicted != observed
    return VerificationResult(trials=trials, seed=seed, mismatches=mismatches)


def exhaustive_small_prime_power_checks() -> int:
    """Return mismatch count over a bounded exhaustive domain."""
    mismatches = 0
    for q in (3, 5):
        for e in (1, 2):
            modulus = q**e
            units = [value for value in range(1, modulus) if value % q]
            for alpha in units[: min(4, len(units))]:
                for a in range(1, 2 * q):
                    if a % q == 0:
                        continue
                    for b in units[: min(4, len(units))]:
                        for c in units:
                            predicted = theorem_solution_count(q, e, alpha, a, b, c)
                            observed = brute_solution_count(q, e, alpha, a, b, c)
                            mismatches += predicted != observed
    return mismatches
