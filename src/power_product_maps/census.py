"""Exact exhaustive census in discrete-log coordinates."""

from __future__ import annotations

import csv
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from pathlib import Path

from .arithmetic import discrete_log_table, is_prime, odd_primes_up_to, primitive_root_prime
from .permutation import predicted_family


@dataclass(frozen=True)
class CensusRow:
    q: int
    parameter_pairs: int
    predicted_count: int
    observed_count: int
    exceptions: int
    prime_diagonal_parameter_values: str
    prime_diagonal_permutation_count: int


def census_prime(q: int) -> CensusRow:
    """Enumerate all ``1 <= a <= q-2`` and nonzero bases for one prime."""
    if not is_prime(q) or q == 2:
        raise ValueError("q must be an odd prime")
    n = q - 1
    generator = primitive_root_prime(q)
    logs = discrete_log_table(q, generator)
    seen = [0] * n
    stamp = 0

    def is_perm_at(a: int, t: int) -> bool:
        nonlocal stamp
        stamp += 1
        for x in range(1, q):
            output_log = (a * logs[x] + t * x) % n
            if seen[output_log] == stamp:
                return False
            seen[output_log] = stamp
        return True

    predicted_count = observed_count = exceptions = 0
    for a in range(1, q - 1):
        for t in range(n):
            b = pow(generator, t, q)
            predicted = predicted_family(q, a, b)
            predicted_count += predicted
            observed = False if (a + t) % 2 == 0 else is_perm_at(a, t)
            observed_count += observed
            exceptions += predicted != observed

    diagonal: list[str] = []
    for p in range(2, q):
        if is_prime(p) and is_perm_at(p % n, logs[p]):
            diagonal.append(str(p))

    return CensusRow(
        q=q,
        parameter_pairs=(q - 2) * (q - 1),
        predicted_count=predicted_count,
        observed_count=observed_count,
        exceptions=exceptions,
        prime_diagonal_parameter_values=";".join(diagonal),
        prime_diagonal_permutation_count=len(diagonal),
    )


def run_census(limit: int) -> list[CensusRow]:
    """Run the exhaustive census for all odd primes up to *limit*."""
    if limit < 3:
        raise ValueError("limit must be at least 3")
    return [census_prime(q) for q in odd_primes_up_to(limit)]


def aggregate(rows: Iterable[CensusRow]) -> dict[str, int]:
    """Aggregate a sequence of per-prime summary rows."""
    rows = list(rows)
    return {
        "prime_count": len(rows),
        "parameter_pairs": sum(row.parameter_pairs for row in rows),
        "predicted_count": sum(row.predicted_count for row in rows),
        "observed_count": sum(row.observed_count for row in rows),
        "exceptions": sum(row.exceptions for row in rows),
        "prime_diagonal_permutation_count": sum(
            row.prime_diagonal_permutation_count for row in rows
        ),
    }


def write_summary(rows: Iterable[CensusRow], path: Path) -> None:
    """Write a per-prime summary CSV with an explicit aggregate schema."""
    rows = list(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(asdict(rows[0]).keys()), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(asdict(row) for row in rows)
