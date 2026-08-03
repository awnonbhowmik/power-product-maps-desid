#!/usr/bin/env python3
"""Run exhaustive-small and deterministic randomized lifting checks."""

from __future__ import annotations

import argparse
import json

from power_product_maps.verification import (
    exhaustive_small_prime_power_checks,
    randomized_prime_power_checks,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=600)
    parser.add_argument("--seed", type=int, default=20260801)
    args = parser.parse_args()
    if args.trials < 0:
        parser.error("--trials must be nonnegative")
    exhaustive_mismatches = exhaustive_small_prime_power_checks()
    randomized = randomized_prime_power_checks(args.trials, args.seed)
    report = {
        "exhaustive_small_mismatches": exhaustive_mismatches,
        "random_trials": randomized.trials,
        "seed": randomized.seed,
        "random_mismatches": randomized.mismatches,
    }
    print(json.dumps(report, sort_keys=True))
    if exhaustive_mismatches or randomized.mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
