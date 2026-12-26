"""Run all curated offline standard-library repository checks in isolated Python (-I).

Standard library only (Python 3.11+). Needs no network access or external datasets.

Usage:
    python3 -I tools/run_checks.py [--list] [--only PATTERN]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

CURATED_CHECKS = (
    "tools/check_whale_guides.py",
    "tools/check_skill_sources.py",
    "tools/test_affected.py",
    "tools/test_cards.py",
    "tools/test_corpus_hygiene.py",
    "tools/test_cutoff_check.py",
    "tools/test_known_faults.py",
    "tools/test_ledger_pilot.py",
    "tools/test_listener_family.py",
    "tools/test_pr_hygiene.py",
    "tools/test_prior_work_scan.py",
    "tools/test_recheck.py",
    "tools/test_replays.py",
    "tools/test_who_was_asked.py",
    "experiments/test_inputs.py",
    "experiments/test_dive_equal_date.py",
)


def run_suite(root: Path, checks: list[str]) -> int:
    passed = 0
    failed = 0
    for rel in checks:
        script = root / rel
        if not script.exists():
            print(f"MISSING  {rel}", file=sys.stderr)
            failed += 1
            continue
        t0 = time.monotonic()
        res = subprocess.run(
            [sys.executable, "-I", str(script)],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        dt = time.monotonic() - t0
        if res.returncode == 0:
            print(f"PASS  {dt:5.2f}s  {rel}")
            passed += 1
        else:
            print(f"FAIL  {dt:5.2f}s  {rel} (exit {res.returncode})", file=sys.stderr)
            if res.stdout.strip():
                print(res.stdout.strip(), file=sys.stderr)
            if res.stderr.strip():
                print(res.stderr.strip(), file=sys.stderr)
            failed += 1

    print(f"\nSummary: {passed}/{passed + failed} curated offline checks passed (partial list).")
    return 0 if failed == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Run curated offline repository checks in isolated Python (-I).")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--list", action="store_true", help="List curated offline checks without running them.")
    parser.add_argument("--only", default=None, help="Run only checks whose path contains this substring.")
    args = parser.parse_args()

    selected = [c for c in CURATED_CHECKS if not args.only or args.only in c]
    if not selected:
        print(f"No curated checks match --only {args.only!r}", file=sys.stderr)
        return 2
    if args.list:
        for c in selected:
            print(c)
        return 0
    return run_suite(args.root.resolve(), selected)


if __name__ == "__main__":
    raise SystemExit(main())
