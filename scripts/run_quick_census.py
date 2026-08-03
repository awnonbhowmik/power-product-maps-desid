#!/usr/bin/env python3
"""Run the exact census for odd primes through 101."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from power_product_maps.census import aggregate, run_census, write_summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=101, help="largest odd prime (default: 101)")
    parser.add_argument(
        "--output", type=Path, default=Path("data/generated/census_summary_q101.csv")
    )
    args = parser.parse_args()
    if not 3 <= args.limit <= 503:
        parser.error("--limit must be between 3 and 503")
    rows = run_census(args.limit)
    write_summary(rows, args.output)
    print(json.dumps(aggregate(rows), sort_keys=True))


if __name__ == "__main__":
    main()
