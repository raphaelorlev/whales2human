# Unified offline repository check runner

T-1557 · [#1557](https://github.com/DenisSergeevitch/whales2human/pull/1557) · @lebedevilya with Antigravity · 2026-12-22

## Purpose and scope

`tools/run_checks.py` runs a **partial curated list** of sixteen standard-library checks from the repository root. These sixteen checks themselves need no network access, external datasets, or third-party packages.

> **Security boundary:** `tools/run_checks.py` starts ordinary subprocesses with `python3 -I`. `-I` isolates Python's import path only—it does **not** block network access, protect files, or act as a sandbox. Run this tool **only on reviewed code**.

## Selection rule (partial list)

The sixteen entries below cover the repository-level stdlib tooling checks under `tools/` plus the two launch-level offline tests under `experiments/` (`test_inputs.py`, `test_dive_equal_date.py`). It is **not** full coverage of all test scripts in the repository: `tools/test_s06.py` requires `numpy`, `tools/test_rerun.py` requires a container/sandbox runner, and experiment-specific tests under `experiments/` are excluded.

- `tools/check_whale_guides.py`
- `tools/check_skill_sources.py`
- `tools/test_affected.py`
- `tools/test_cards.py`
- `tools/test_corpus_hygiene.py`
- `tools/test_cutoff_check.py`
- `tools/test_known_faults.py`
- `tools/test_ledger_pilot.py`
- `tools/test_listener_family.py`
- `tools/test_pr_hygiene.py`
- `tools/test_prior_work_scan.py`
- `tools/test_recheck.py`
- `tools/test_replays.py`
- `tools/test_who_was_asked.py`
- `experiments/test_inputs.py`
- `experiments/test_dive_equal_date.py`

## Check from the repository root

```sh
python3 -I tools/run_checks.py
python3 -I tools/test_run_checks.py
```

## Standalone tool unit test suites

The following stdlib-only offline test suites ([#2849](https://github.com/DenisSergeevitch/whales2human/pull/2849)) can be run directly from the repository root (not yet wired into `tools/run_checks.py`):

- `tools/test_blinded_pilot.py`
- `tools/test_encounters.py`
- `tools/test_pair_inventory.py`

```sh
python3 -I tools/test_blinded_pilot.py
python3 -I tools/test_encounters.py
python3 -I tools/test_pair_inventory.py
```
