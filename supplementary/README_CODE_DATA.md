# Reproduction Code and Census Data

Repository: <https://github.com/awnonbhowmik/power-product-maps-desid>

Author: Awnon Bhowmik
ORCID: 0000-0001-5858-5417

Version 1.1.0 is under development and has not yet been released.

## Contents

- `standalone_reproduction.py` is the standard-library-only exhaustive census,
  direct cross-check, and deterministic prime-power verification program.
- `census_summary_q503.csv` contains 95 per-prime aggregate rows through
  `q = 503`; it is not a pair-level dataset.
- `verification_cases_seed20260801.csv` records all 600 fixed-seed cases.
- `verification_run.log` is the deterministic full-run log.
- `reference_run.json` records versioned provenance, aggregate results,
  deterministic case counts, cross-check results, and output hashes.
- `SHA256SUMS.txt` records integrity hashes for all files above and this README.

## Reproduce from the repository root

Python 3.10 or newer is required. The standalone program has no dependencies
beyond the Python standard library.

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

The ignored output directory is created automatically. Tracked reference files
are not overwritten. Runtime is approximate and environment-dependent; no
specific benchmark is asserted.

Run the fail-closed release verifier:

```bash
python3 scripts/verify_release.py --quick
python3 scripts/verify_release.py --full
python3 scripts/verify_release.py --manifest-only
```

The full verifier validates every manifest entry, reproduces all artifacts in a
temporary directory, compares both census implementations byte-for-byte,
checks documented aggregates and family-count formulas independently, and
requires zero direct-evaluation and prime-power mismatches. It prints a compact
JSON result and exits nonzero on failure.

On Windows, use `python` or `py -3` in place of `python3`. The Python commands
are the portable interface; the repository Makefile is a POSIX convenience.

## Expected results

- 95 odd primes through `q = 503`;
- 7,222,070 parameter pairs;
- 12,931 predicted and observed permutations;
- zero conjecture exceptions;
- 600 prime-power trials using seed `20260801`;
- 583 unique cases and 17 repeated selections;
- zero prime-power mismatches; and
- zero direct/optimized/shortcut mismatches over all 72,566 pairs through
  `q = 101`.

The census is finite evidence for a conjecture, not a proof. Deterministic
checks diagnose implementations and do not replace mathematical arguments.

## CSV data dictionary

| Column | Meaning |
|---|---|
| `q` | Odd prime modulus. |
| `parameter_pairs` | `(q - 2)(q - 1)` for the stated parameter domains. |
| `predicted_count` | Number of pairs in the two conjectured families. |
| `observed_count` | Number of pairs classified as permutations by exact computation. |
| `exceptions` | Number of predicted/observed disagreements. |
| `prime_diagonal_parameter_values` | Semicolon-separated prime values `p < q` for which `(a,b) = (p,p)` is a permutation. |
| `prime_diagonal_permutation_count` | Integer number of listed diagonal values. |

The domains are `1 <= a <= q - 2` and `b in F_q^*`. Family I is `b = 1`
with `gcd(a, q - 1) = 1`. Family II is `b = -1` with even `a` and
`gcd(a, (q - 1)/2) = 1`. Observed status is determined by a complete
collision check in discrete-log coordinates for every pair that passes the
necessary product obstruction `(-1)^a chi(b) = -1`.

The algorithm enumerates every parameter pair but classifies
product-obstruction failures without evaluating every map output. The
independent direct cross-check disables that shortcut and also evaluates maps
directly through `q = 101`.

The diagonal specialization uses the same prime parameter as exponent and
base. For `q = 3`, parameter value `2` is represented by the string `2` and the
count `1`. The aggregate format has 95 rows rather than 7,222,070 pair-level
rows because each row summarizes all pairs for one prime.

## Integrity, citation, and license

Prefer the cross-platform manifest check:

```bash
python3 scripts/verify_release.py --manifest-only
```

Citation metadata is in `CITATION.cff` at the repository root. It cites only
the software and data and does not assert a manuscript DOI.

Copyright (c) 2026 Awnon Bhowmik. The standalone source code is licensed under
the MIT License. This README, census data, deterministic logs, case data,
structured provenance, and checksum manifest are licensed under CC BY 4.0.
See the repository `LICENSE` and `LICENSES/` directory for full terms.
