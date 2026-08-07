SHELL := /bin/sh
.SHELLFLAGS := -eu -c
PYTHON ?= python3
VENV_PYTHON := .venv/bin/python
VENV_PYTEST := .venv/bin/pytest
VENV_RUFF := .venv/bin/ruff
QUALITY_PATHS := src scripts tests supplementary/standalone_reproduction.py
MANIFEST_FILES := supplementary/README_CODE_DATA.md \
	supplementary/census_summary_q503.csv \
	supplementary/reference_run.json \
	supplementary/standalone_reproduction.py \
	supplementary/verification_cases_seed20260801.csv \
	supplementary/verification_run.log

.PHONY: setup test test-slow reproduce-quick reproduce-full verify-release \
	manifest-check manifest-refresh manifest all clean

setup:
	$(PYTHON) -m venv .venv
	$(VENV_PYTHON) -m pip install -e . -r requirements-dev.txt

test:
	PYTHONPATH=src $(VENV_PYTEST) -q -m 'not slow'
	PYTHONPATH=src $(VENV_RUFF) check $(QUALITY_PATHS)

test-slow:
	PYTHONPATH=src $(VENV_PYTEST) -q -m slow

reproduce-quick:
	$(VENV_PYTHON) supplementary/standalone_reproduction.py \
		--limit 101 \
		--output data/generated/reproduced_census_q101.csv \
		--cases-output data/generated/reproduced_verification_cases_q101.csv \
		--log-output data/generated/reproduced_verification_run_q101.log \
		--count-checks 40 --seed 20260801 --direct-cross-check-limit 101

reproduce-full: verify-release

verify-release:
	$(VENV_PYTHON) scripts/verify_release.py --full

manifest-check:
	$(VENV_PYTHON) scripts/verify_release.py --manifest-only

manifest-refresh:
	$(VENV_PYTHON) scripts/generate_manifest.py \
		--output supplementary/SHA256SUMS.txt $(MANIFEST_FILES)

# Compatibility alias retained from v1.0.0. This deliberately refreshes hashes.
manifest: manifest-refresh

all: test reproduce-quick

clean:
	find src scripts tests supplementary -type d \
		\( -name '__pycache__' -o -name '.pytest_cache' -o -name '.ruff_cache' \) \
		-prune -exec rm -r {} +
	for cache in .pytest_cache .ruff_cache; do \
		if [ -d "$$cache" ]; then rm -r "$$cache"; fi; \
	done
	if [ -d build ]; then rm -r build; fi
	find src -maxdepth 1 -type d -name '*.egg-info' -exec rm -r {} +
	if [ -d data/generated ]; then \
		find data/generated -type f ! -name '.gitkeep' -delete; \
	fi
