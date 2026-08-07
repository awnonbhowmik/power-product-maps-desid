# Power-Product Maps

[![CI](https://github.com/awnonbhowmik/power-product-maps-desid/actions/workflows/ci.yml/badge.svg)](https://github.com/awnonbhowmik/power-product-maps-desid/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

This repository contains Python implementations, exact census data, tests,
and a standalone reproduction program for the canonical maps

\[
L_{a,b;q}(x)=x^a b^x \pmod q,
\qquad x\in\{1,\ldots,q-1\},
\]

over odd prime fields and for related solution counts over prime-power rings.
Version 1.1.0 is under development and has not yet been released.

## Scope and mathematical status

The package provides elementary prime-field arithmetic, direct and optimized
permutation tests, an exact exhaustive census, product and reflection
obstructions, prime-power solution-count checks, and an explicitly labeled RSA
triangular-shear demonstration.

The general two-family classification remains a conjecture. The finite census
is evidence only and is not a proof of an infinite statement. The RSA
demonstration inherits its one-wayness from RSA and introduces no independent
hardness assumption.

## Verified results

| Run | Odd primes | Parameter pairs | Predicted | Observed | Exceptions |
|---|---:|---:|---:|---:|---:|
| Quick, `q <= 101` | 25 | 72,566 | 631 | 631 | 0 |
| Full, `q <= 503` | 95 | 7,222,070 | 12,931 | 12,931 | 0 |

The fixed-seed prime-power verification uses seed `20260801`. The full
reference contains 600 trials, 583 unique selected cases, 17 repeated
selections, and zero mismatches. The independent direct-evaluation cross-check
covers all 72,566 parameter pairs through `q = 101` and reports zero
mismatches. Expected aggregates are recorded in
[`data/expected/census_aggregates.json`](data/expected/census_aggregates.json).

## Requirements and setup

Python 3.10 or newer is required. The package and standalone reproduction have
no runtime dependencies beyond the Python standard library. Development uses
Pytest and Ruff.

From a clean repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e . -r requirements-dev.txt
```

On Windows PowerShell, replace `.venv/bin/python` with
`.venv\Scripts\python.exe`.

## Reproduce without overwriting references

The principal standalone command writes only to the ignored `data/generated/`
directory:

```bash
python3 supplementary/standalone_reproduction.py \
  --limit 503 \
  --output data/generated/reproduced_census_q503.csv \
  --cases-output data/generated/reproduced_verification_cases.csv \
  --log-output data/generated/reproduced_verification_run.log \
  --count-checks 600 \
  --seed 20260801 \
  --direct-cross-check-limit 101
```

The output parents are created automatically. The program refuses to overwrite
tracked reference artifacts unless `--regenerate-reference` is supplied.
Approximate runtime depends on the Python version, operating system, hardware,
and current system load; no reference benchmark is claimed.

Compare generated files without changing tracked artifacts:

```bash
python3 -c "from pathlib import Path; import sys; sys.exit(Path('data/generated/reproduced_census_q503.csv').read_bytes() != Path('supplementary/census_summary_q503.csv').read_bytes())"
python3 -c "from pathlib import Path; import sys; sys.exit(Path('data/generated/reproduced_verification_cases.csv').read_bytes() != Path('supplementary/verification_cases_seed20260801.csv').read_bytes())"
python3 -c "from pathlib import Path; import sys; sys.exit(Path('data/generated/reproduced_verification_run.log').read_bytes() != Path('supplementary/verification_run.log').read_bytes())"
```

## Fail-closed verification

Quick verification performs the census through 101, compares the standalone
and package CSV files, runs the complete direct-evaluation cross-check, and
checks deterministic prime-power cases:

```bash
python3 scripts/verify_release.py --quick
```

Full verification additionally reproduces and compares every tracked release
artifact byte-for-byte, validates all full aggregates and formulas, and runs
600 prime-power cases:

```bash
python3 scripts/verify_release.py --full
```

Validate the checksum manifest without modifying it:

```bash
python3 scripts/verify_release.py --manifest-only
```

Each verifier mode exits nonzero on any failure and emits a final JSON summary.
The expected full summary includes 95 primes, 7,222,070 pairs, 12,931 predicted
and observed permutations, zero exceptions, 600 prime-power trials, 583 unique
cases, and zero mismatches.

## Make targets and Windows equivalents

The Makefile is a POSIX convenience. Its principal targets are `setup`, `test`,
`test-slow`, `reproduce-quick`, `reproduce-full`, `verify-release`,
`manifest-check`, `manifest-refresh`, and `clean`. The legacy `manifest` target
is a compatibility alias for the deliberately mutating `manifest-refresh`.

Direct commands work on Windows and other systems without Make:

```text
python -m pip install -e . -r requirements-dev.txt
python -m pytest -q -m "not slow"
python -m pytest -q -m slow
python -m ruff check src scripts tests supplementary/standalone_reproduction.py
python scripts/verify_release.py --quick
python scripts/verify_release.py --full
python scripts/verify_release.py --manifest-only
```

## Census data dictionary

The tracked CSV contains one aggregate row per odd prime, not one row per
parameter pair.

| Column | Meaning |
|---|---|
| `q` | Odd prime modulus. |
| `parameter_pairs` | Number of pairs in the stated domains, `(q - 2)(q - 1)`. |
| `predicted_count` | Pairs in the union of the two conjectured permutation families. |
| `observed_count` | Pairs classified as permutations by exact computation. |
| `exceptions` | Pairs for which predicted and observed classifications differ. |
| `prime_diagonal_parameter_values` | Semicolon-separated prime values `p < q` for which the diagonal specialization `(a,b) = (p,p)` is a permutation. |
| `prime_diagonal_permutation_count` | Number of values in the preceding field. |

The census domains are `1 <= a <= q - 2` and `b` in the nonzero field elements
`F_q^*`, giving `(q - 2)(q - 1)` pairs for each prime. Family I has `b = 1`
and `gcd(a, q - 1) = 1`. Family II has `b = -1`, even `a`, and
`gcd(a, (q - 1)/2) = 1`.

For each pair, observed permutation status is determined exactly in
discrete-log coordinates. Wilson's product identity supplies the necessary
condition `(-1)^a chi(b) = -1`. The optimized census enumerates every parameter
pair but classifies product-obstruction failures without evaluating every map
output. Pairs that pass the obstruction undergo the full collision-free test.
The independent cross-check confirms through `q = 101` that direct modular
evaluation, the optimized test without the shortcut, and the shortcut-enabled
classification agree for every pair.

The diagonal specialization sets the exponent and base to the same prime
parameter `p < q`; the exponent is interpreted modulo `q - 1` by the map. For
`q = 3`, the value field is `2` and its count is `1`. Aggregate rows keep the
release artifact compact while the algorithm still enumerates all 7,222,070
full-domain pairs.

## Repository layout

```text
data/expected/              Machine-readable expected aggregates
data/generated/             Ignored scratch reproduction outputs
scripts/                    Census, manifest, and release verification tools
src/power_product_maps/     Reusable Python package
supplementary/              Standalone code and tracked reference artifacts
tests/                      Unit and integration tests
LICENSES/                   Complete MIT and CC BY 4.0 license texts
```

## Citation and licensing

Citation metadata for the software and census data is in
[`CITATION.cff`](CITATION.cff). No manuscript citation or DOI is asserted.
Until an archival identifier exists, cite the repository:

> Awnon Bhowmik. *Power-Product Maps over Prime Fields and Prime-Power Rings:
> Reproduction Code and Census Data*, version 1.1.0 (development version).
> <https://github.com/awnonbhowmik/power-product-maps-desid>.

Copyright (c) 2026 Awnon Bhowmik. Software source code is licensed under the
MIT License. Census data and documentation are licensed under Creative Commons
Attribution 4.0 International (CC BY 4.0). See [`LICENSE`](LICENSE) for the
file-level mapping and complete license references.
