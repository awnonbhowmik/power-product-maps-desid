# Version 1.1.0 release checklist

Version 1.1.0 is under development. Do not describe it as released until the
pull request has been merged and the release steps below are complete.

- [ ] Run `python3 scripts/verify_release.py --full` from a clean checkout.
- [ ] Confirm `git status --short` is empty after verification.
- [ ] Run `python3 scripts/verify_release.py --manifest-only` and confirm success.
- [ ] Confirm version `1.1.0` agrees in `pyproject.toml`, `CITATION.cff`,
  `src/power_product_maps/__init__.py`, and `supplementary/reference_run.json`.
- [ ] Add the final release date to `CITATION.cff` only when the release is made.
- [ ] Create a signed or annotated `v1.1.0` tag from the reviewed release commit.
- [ ] Create the GitHub Release and record its immutable commit identifier.
- [ ] Attach the census, deterministic case file, verification log, structured
  summary, and checksum manifest as release assets.
- [ ] Deposit the release in Zenodo or an equivalent archival repository.
- [ ] Insert an archival DOI only after the archive has issued it.
- [ ] If authoritative manuscript metadata later becomes available, review it
  independently and add it without guessing a citation or DOI.

Do not rewrite or move the existing `v1.0.0` tag.
