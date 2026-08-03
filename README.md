# Power--Product Maps

[![CI](https://github.com/awnonbhowmik/power-product-maps-desid/actions/workflows/ci.yml/badge.svg)](https://github.com/awnonbhowmik/power-product-maps-desid/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

Python implementation, exact census data, tests, and standalone reproduction
code for canonical power--product maps

\[
L_{a,b;q}(x)=x^a b^x \pmod q,
\qquad x\in\{1,\ldots,q-1\},
\]

over odd prime fields and for related solution counts over prime-power rings.

## Scope

The package provides:

- elementary prime-field arithmetic, primitive roots, and discrete-log tables;
- canonical and scaled power--product map evaluation;
- exact naive and discrete-log-coordinate permutation tests;
- product and reflection obstructions with collision certificates;
- exact exhaustive census routines;
- theorem-based and brute-force prime-power solution counts;
- deterministic verification utilities; and
- an explicitly labeled RSA triangular-shear demonstration.

The general two-family classification remains a conjecture. Finite computation
is reported as evidence only. The RSA demonstration inherits its one-wayness
from RSA and introduces no independent hardness assumption.

## Reproduced results

| Run | Odd primes | Parameter pairs | Predicted | Observed | Exceptions |
|---|---:|---:|---:|---:|---:|
| Quick, `q <= 101` | 25 | 72,566 | 631 | 631 | 0 |
| Full, `q <= 503` | 95 | 7,222,070 | 12,931 | 12,931 | 0 |

The fixed-seed verification completed 600 randomized prime-power checks with
zero mismatches. Expected aggregates are stored in
[`data/expected/census_aggregates.json`](data/expected/census_aggregates.json).

## Installation

```bash
git clone https://github.com/awnonbhowmik/power-product-maps-desid.git
cd power-product-maps-desid
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
```

Python 3.10 or newer is required. Runtime dependencies are limited to the
standard library; `pytest` and `ruff` are development dependencies.

## Usage

```python
from power_product_maps import canonical_value, census_prime

print(canonical_value(q=11, a=1, b=1, x=7))
print(census_prime(11))
```

When running directly from a checkout, either install the package in editable
mode or set `PYTHONPATH=src`:

```bash
.venv/bin/python -m pip install -e .
```

## Verification commands

```bash
make test             # 20 normal tests plus Ruff
make test-slow        # full q <= 503 integration census
make reproduce-quick  # q <= 101 and 40 fixed-seed lifting checks
make reproduce-full   # q <= 503 and 600 fixed-seed lifting checks
make manifest         # refresh supplementary SHA-256 checksums
```

The standalone standard-library reproduction can be run without installing
the package:

```bash
python3 supplementary/standalone_reproduction.py \
  --limit 503 \
  --output census_summary_q503.csv \
  --count-checks 600 \
  --seed 20260801
```

The recorded reference run completed the full census and 600 prime-power
checks in approximately 14.8 seconds; runtime is environment dependent.

## Repository layout

```text
data/expected/              Machine-readable expected aggregates
scripts/                    Census and verification entry points
src/power_product_maps/     Reusable Python package
supplementary/              Standalone program, data, log, and hashes
tests/                      Arithmetic, census, lifting, and RSA tests
```

## Reproducibility and integrity

The tracked full census CSV under `supplementary/` has 95 per-prime rows; it is
not a 7,222,070-row pair-level dataset. The code exhaustively evaluates all
parameter pairs and writes aggregate scratch output under the ignored
`data/generated/` directory. Supplementary file hashes are recorded in
[`supplementary/SHA256SUMS.txt`](supplementary/SHA256SUMS.txt).

## Citation

Citation metadata for the research software is provided in
[`CITATION.cff`](CITATION.cff). Until a persistent software identifier is
available, cite the associated research and include the repository URL:

> Awnon Bhowmik. *Power--Product Maps over Prime Fields and Prime-Power Rings:
> Reproduction Code and Data*.
> <https://github.com/awnonbhowmik/power-product-maps-desid>.

## Author

**Awnon Bhowmik**<br>
College of Engineering and Computer Science<br>
Colorado Technical University<br>
ORCID: [0000-0001-5858-5417](https://orcid.org/0000-0001-5858-5417)<br>
Email: [awnonbhowmik@outlook.com](mailto:awnonbhowmik@outlook.com)

The affiliation does not state or imply institutional approval, funding,
sponsorship, or endorsement.

## License

No software or data license has been selected. Public availability does not by
itself grant permission to reuse, modify, or redistribute the contents.
