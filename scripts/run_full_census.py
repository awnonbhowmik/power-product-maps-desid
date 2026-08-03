#!/usr/bin/env python3
"""Run the exact full census for all odd primes through 503."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from power_product_maps.census import aggregate, run_census, write_summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=Path("data/generated/census_summary_q503.csv")
    )
    args = parser.parse_args()
    rows = run_census(503)
    write_summary(rows, args.output)
    print(json.dumps(aggregate(rows), sort_keys=True))


if __name__ == "__main__":
    main()
