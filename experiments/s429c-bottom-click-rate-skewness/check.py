#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for s429c-bottom-click-rate-skewness."""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def linear_quantile(sorted_vals: list[float], p: float) -> float:
    n = len(sorted_vals)
    pos = p * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def bowley_skew(xs: list[float]) -> float | None:
    s = sorted(xs)
    q25 = linear_quantile(s, 0.25)
    q50 = linear_quantile(s, 0.50)
    q75 = linear_quantile(s, 0.75)
    iqr = q75 - q25
    if iqr <= 0.0:
        return None
    return (q75 + q25 - 2.0 * q50) / iqr


def moment_skew(xs: list[float]) -> float | None:
    n = len(xs)
    mu = sum(xs) / n
    var = sum((v - mu) ** 2 for v in xs) / n
    sd = math.sqrt(var)
    if sd <= 0.0:
        return None
    return sum(((v - mu) / sd) ** 3 for v in xs) / n


def load_listed(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    with path.open("r", encoding="utf-8", errors="replace") as f:
        r = csv.reader(f, delimiter=" ")
        next(r, None)
        for row in r:
            row = [c for c in row if c != ""]
            if len(row) >= 3:
                out[row[1].strip('"')] = row[2].strip('"')
    return out


def load_clicks(path: Path, listed: dict[str, str]) -> dict[str, list[tuple[float, float]]]:
    data: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with path.open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag not in listed:
                continue
            try:
                t = float(parts[1].strip('"'))
                z = float(parts[3].strip('"'))
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                data[tag].append((t, z))
    for tag in data:
        data[tag].sort(key=lambda pair: pair[0])
    return data


def eval_spec(
    data: dict[str, list[tuple[float, float]]],
    listed: dict[str, str],
    depth_frac: float,
    ici_lo: float,
    ici_hi: float,
    lo_inc: bool,
    mode: str,
) -> dict:
    tag_means: list[float] = []
    reg_vals: dict[str, list[float]] = defaultdict(list)
    total_dives = 0

    for tag in sorted(data):
        pts = data[tag]
        n = len(pts)
        if n < 2:
            continue
        usual = [False] * n
        for i in range(n):
            gp = 9.0 if i == 0 else (pts[i][0] - pts[i - 1][0])
            gn = 9.0 if i == n - 1 else (pts[i + 1][0] - pts[i][0])
            usual[i] = (gp > 0.2) and (gn > 0.2)

        starts = [0]
        for i in range(n - 1):
            if pts[i + 1][0] - pts[i][0] > 600.0:
                starts.append(i + 1)
        ends = starts[1:] + [n]

        dive_vals: list[float] = []
        for s, e in zip(starts, ends):
            if e - s < 2:
                continue
            max_z = max(pts[i][1] for i in range(s, e))
            if max_z < 200.0:
                continue
            thresh = depth_frac * max_z
            xs: list[float] = []
            for i in range(s, e - 1):
                if not (usual[i] and usual[i + 1]):
                    continue
                if pts[i][1] < thresh or pts[i + 1][1] < thresh:
                    continue
                dt = pts[i + 1][0] - pts[i][0]
                if lo_inc:
                    if dt < ici_lo or dt > ici_hi:
                        continue
                else:
                    if dt <= ici_lo or dt > ici_hi:
                        continue
                xs.append(math.log(dt))
            if len(xs) < 40:
                continue
            val = bowley_skew(xs) if mode == "bowley" else moment_skew(xs)
            if val is not None and math.isfinite(val):
                dive_vals.append(val)

        if dive_vals:
            m = sum(dive_vals) / len(dive_vals)
            tag_means.append(m)
            reg_vals[listed[tag]].append(m)
            total_dives += len(dive_vals)

    s_tag = sum(tag_means) / len(tag_means)
    r_means = [sum(reg_vals[r]) / len(reg_vals[r]) for r in sorted(reg_vals)]
    s_region = sum(r_means) / len(r_means)
    return {
        "n_tags": len(tag_means),
        "n_dives": total_dives,
        "n_regions": len(r_means),
        "s_tag": s_tag,
        "s_region": s_region,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    listed = load_listed(args.data_dir / "ListOfTagsUsed.txt")
    data = load_clicks(args.data_dir / "clall.txt", listed)

    specs = [
        ("P1_bowley_075", 0.75, 0.20, 2.50, False, "bowley"),
        ("G1_moment_075", 0.75, 0.20, 2.50, False, "moment"),
        ("G2_bowley_085", 0.85, 0.20, 2.50, False, "bowley"),
        ("G3_bowley_interior_030_150", 0.75, 0.30, 1.50, True, "bowley"),
    ]
    max_diff = 0.0
    for key, df, lo, hi, inc, mode in specs:
        got = eval_spec(data, listed, df, lo, hi, inc, mode)
        exp = score[key]
        for ck in ("n_tags", "n_dives", "n_regions"):
            if got[ck] != exp[ck]:
                raise AssertionError(f"{key}.{ck} mismatch: {got[ck]} != {exp[ck]}")
        for fk in ("s_tag", "s_region"):
            diff = abs(got[fk] - exp[fk])
            max_diff = max(max_diff, diff)
            if diff >= 1e-9:
                raise AssertionError(f"{key}.{fk} diff {diff} >= 1e-9")
    print(f"CHECK PASSED (pure Python stdlib, max_diff={max_diff:.3e})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
