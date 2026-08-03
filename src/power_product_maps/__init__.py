"""Verified computations for canonical power--product maps."""

from .canonical_maps import canonical_value, scaled_value
from .census import CensusRow, census_prime
from .lifting import brute_solution_count, theorem_solution_count

__all__ = [
    "CensusRow",
    "brute_solution_count",
    "canonical_value",
    "census_prime",
    "scaled_value",
    "theorem_solution_count",
]

__version__ = "1.0.0"
