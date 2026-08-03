SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
PYTHON ?= python3
VENV_PYTHON := .venv/bin/python
VENV_PYTEST := .venv/bin/pytest
VENV_RUFF := .venv/bin/ruff

.PHONY: test test-slow reproduce-quick reproduce-full manifest all clean

test:
	PYTHONPATH=src $(VENV_PYTEST) -q -m 'not slow'
	PYTHONPATH=src $(VENV_RUFF) check src scripts tests

test-slow:
	PYTHONPATH=src $(VENV_PYTEST) -q -m slow

reproduce-quick:
	PYTHONPATH=src $(VENV_PYTHON) scripts/run_quick_census.py
	PYTHONPATH=src $(VENV_PYTHON) scripts/verify_prime_power_counts.py --trials 40 --seed 20260801

reproduce-full:
	PYTHONPATH=src $(VENV_PYTHON) scripts/run_full_census.py
	PYTHONPATH=src $(VENV_PYTHON) scripts/verify_prime_power_counts.py --trials 600 --seed 20260801

manifest:
	$(PYTHON) scripts/generate_manifest.py --output supplementary/SHA256SUMS.txt supplementary/README_CODE_DATA.md supplementary/census_summary_q503.csv supplementary/standalone_reproduction.py supplementary/verification_run.log

all: test reproduce-quick

clean:
	find . -type d \( -name '__pycache__' -o -name '.pytest_cache' -o -name '.ruff_cache' \) -prune -exec rm -r {} +
