#!/usr/bin/env python3
"""Post-hoc permuted-gap comparison and full-gate check for T-2931.

Adapted from @solucas1's script in PR #2931. Shuffles each gap position
independently across codas within each (date, group, type, m) cell (>= 10
codas), compares observed vs. shuffled date-level slopes (1,000 shuffles),
and counts how many of 300 shuffled S02 tables pass the full frozen gate
(including the 95% CI and 50 ms guard).
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SEED = 20261225
SHUFFLES = 1000
GATE = 300


def is_bad(s: str) -> bool:
    u = (s or "").strip().upper()
    return u in ("", "NA", "#N/A", "NAN") or "NOISE" in u


def norm_day(s: str) -> str:
    p = re.split(r"[-/]", (s or "").strip())
    if len(p) != 3:
        return ""
    return "-".join(p if len(p[0]) == 4 else p[::-1])


def load_cells(data_dir: Path, fname: str, date_col: str, group_col: str, ctype_col: str, clicks_col: str) -> dict[tuple, np.ndarray]:
    cells: dict[tuple, list[list[float]]] = defaultdict(list)
    with (data_dir / fname).open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            n = int(float(r[clicks_col]))
            d = norm_day(r[date_col])
            if not d or is_bad(r[ctype_col]) or n < 3:
                continue
            try:
                g = [float(r[f"ICI{k}"]) for k in range(1, n)]
            except (KeyError, ValueError):
                continue
            if min(g) > 0.0:
                cells[(d, r[group_col].strip() or d, r[ctype_col].strip(), n - 1)].append(g)
    return {k: np.asarray(v, dtype=np.float64) for k, v in sorted(cells.items()) if len(v) >= 10}


def date_slopes(cells: dict[tuple, np.ndarray], floor: float = 0.0) -> dict[str, float]:
    by_date: dict[str, list[tuple[int, float]]] = defaultdict(list)
    for k, x in cells.items():
        xf = x[x.min(axis=1) > floor]
        if len(xf) >= 10:
            sd = float(np.log(xf.sum(axis=1)).std(ddof=1))
            if sd > 0.0:
                by_date[k[0]].append((k[3], float(np.log(sd))))
    out: dict[str, float] = {}
    for d, v in by_date.items():
        m, y = np.asarray(v, dtype=np.float64).T
        if m.max() - m.min() >= 2.0:
            out[d] = float(np.polyfit(np.log(m), y, 1)[0])
    return out


def shuffle_cells(cells: dict[tuple, np.ndarray], rng: np.random.Generator) -> dict[tuple, np.ndarray]:
    return {k: rng.permuted(x, axis=0) for k, x in cells.items()}


def boot_ci(vals: list[float], rng: np.random.Generator) -> tuple[float, float]:
    v = np.asarray(vals, dtype=np.float64)
    lo, hi = np.quantile(v[rng.integers(0, len(v), (2000, len(v)))].mean(axis=1), [0.025, 0.975])
    return float(lo), float(hi)


def p_half(vals: list[float], rng: np.random.Generator) -> float:
    v = np.asarray(vals, dtype=np.float64) + 0.5
    flips = rng.choice(np.array([-1.0, 1.0]), (10000, len(v))) @ v
    return float((1 + (np.abs(flips) >= abs(float(v.sum())) - 1e-12).sum()) / 10001)


def passes_full_gate(cells: dict[tuple, np.ndarray], rng: np.random.Generator) -> bool:
    a = list(date_slopes(cells).values())
    b = list(date_slopes(cells, 0.05).values())
    lo, hi = boot_ci(a, rng)
    return (
        float(np.mean(a)) > -0.25
        and p_half(a, rng) <= 0.0125
        and not (lo <= -0.5 <= hi)
        and float(np.mean(b)) > -0.25
        and p_half(b, rng) <= 0.025
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()

    for name, spec in (
        ("S02", ("pacific_coda_data.csv", "date", "clan_name", "coda_type", "nclicks")),
        ("S01", ("DominicaCodas.csv", "Date", "Unit", "CodaType", "nClicks")),
    ):
        rng = np.random.default_rng(SEED)
        cells = load_cells(args.data_dir, *spec)
        real = date_slopes(cells)
        null = [date_slopes(shuffle_cells(cells, rng)) for _ in range(SHUFFLES)]
        null_means = np.asarray([np.mean(list(s.values())) for s in null], dtype=np.float64)
        diffs = [real[d] - float(np.mean([s[d] for s in null])) for d in real]
        obs = float(np.mean(list(real.values())))
        lo, hi = boot_ci(diffs, rng)
        ge = int((null_means >= obs).sum())
        print(
            f"{name}: {len(real)} dates, slope {obs:+.4f}, shuffled {float(null_means.mean()):+.4f}, "
            f"difference {float(np.mean(diffs)):+.3f} ({lo:+.3f} to {hi:+.3f}), "
            f"{ge} of {SHUFFLES} shuffles reach the slope"
        )
        if name == "S02":
            n_pass = sum(passes_full_gate(shuffle_cells(cells, rng), rng) for _ in range(GATE))
            print(f"S02: {n_pass} of {GATE} shuffled tables pass the full gate")
    return 0


if __name__ == "__main__":
    sys.exit(main())
