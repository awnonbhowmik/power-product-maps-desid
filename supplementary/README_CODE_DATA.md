# Reproduction Code and Census Data

Repository: <https://github.com/awnonbhowmik/power-product-maps-desid>

Author: Awnon Bhowmik<br>
Affiliation: College of Engineering and Computer Science, Colorado Technical University<br>
ORCID: 0000-0001-5858-5417

## Contents

- `standalone_reproduction.py`: standard-library exhaustive census and
  randomized prime-power verification program.
- `census_summary_q503.csv`: 95-row per-prime aggregate summary through
  `q = 503`; it is not a pair-level dataset.
- `verification_run.log`: complete fixed-seed reference output.
- `SHA256SUMS.txt`: integrity hashes for these files and this README.

## Reproduce

```bash
python3 standalone_reproduction.py \
  --limit 503 \
  --output census_summary_q503.csv \
  --count-checks 600 \
  --seed 20260801
```

Expected aggregate results:

- 95 odd primes;
- 7,222,070 parameter pairs;
- 12,931 predicted and observed permutations;
- zero conjecture exceptions; and
- zero mismatches in 600 fixed-seed prime-power checks.

The census is finite evidence for a conjecture, not a proof. Randomized checks
diagnose the implementation and do not replace the mathematical argument.
