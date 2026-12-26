#!/usr/bin/env python3
"""Post-hoc variance ratio and between-neighbors ratio script for T-2931.

Based on @solucas1's calculation in PR #2931 comments #issuecomment-8067108341,
#issuecomment-8068553852, and #issuecomment-8068582721.
Computes both geometric mean (exp(mean_date(mean_cell(ln ratio)))) and plain
arithmetic mean (mean_date(mean_cell(ratio))) across cells with >= 10 codas
and m >= 3 gaps.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


def is_bad(s: str) -> bool:
    u = (s or "").strip().upper()
    return u in ("", "NA", "#N/A", "NAN") or "NOISE" in u


def norm_day(s: str) -> str:
    p = re.split(r"[-/]", (s or "").strip())
    if len(p) != 3:
        return ""
    return "-".join(p if len(p[0]) == 4 else p[::-1])


def get_gaps(row: dict, nclicks: int) -> list[float]:
    try:
        g = [float(row[f"ICI{k}"]) for k in range(1, nclicks)]
    except (KeyError, ValueError):
        return []
    return g if (g and min(g) > 0.0) else []


def load_tables(data_dir: Path) -> dict[str, list[tuple[str, str, str, list[float]]]]:
    S: dict[str, list[tuple[str, str, str, list[float]]]] = defaultdict(list)

    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            d = norm_day(r.get("date", ""))
            if d and not is_bad(r.get("coda_type", "")):
                g = get_gaps(r, int(float(r["nclicks"])))
                if g:
                    S["S02"].append((d, r["clan_name"], r["coda_type"].strip(), g))

    num_to_date: dict[str, str] = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            d = norm_day(r.get("Date", ""))
            if d:
                num_to_date[r["codaNUM2018"]] = d
            if d and not is_bad(r.get("CodaType", "")):
                g = get_gaps(r, int(float(r["nClicks"])))
                if not g:
                    continue
                ct = r["CodaType"].strip()
                S["S01"].append((d, r["Unit"], ct, g))
                idn = (r.get("IDN") or "").strip()
                if idn not in ("", "0", "NA"):
                    S["S01 named (with 9999)"].append((d, idn, ct, g))
                    if idn != "9999":
                        S["S01 named (excl 9999)"].append((d, idn, ct, g))

    tag_dates: dict[str, Counter] = defaultdict(Counter)
    raw19: list[tuple[str, str, list[float]]] = []
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal") or "").strip() not in ("1", "1.0"):
                continue
            cn = (r.get("codaNUM2018") or "").strip()
            if cn in num_to_date:
                tag_dates[r["Tag"]][num_to_date[cn]] += 1
            if not is_bad(r.get("guy_coda_type", "")):
                g = get_gaps(r, int(float(r["nClicks"])))
                if g:
                    raw19.append((r["Tag"], r["guy_coda_type"].strip(), g))

    res19 = [(tag_dates[t].most_common(1)[0][0], t, ct, g) for t, ct, g in raw19 if t in tag_dates]

    def is_cross_dup(a: tuple) -> bool:
        return any(
            a[0] == b[0]
            and a[1] != b[1]
            and len(a[3]) == len(b[3])
            and float(np.abs(np.subtract(a[3], b[3])).max()) <= 0.002
            for b in res19
        )

    S["S19A"] = [a for a in res19 if not is_cross_dup(a)]
    return S


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    args = ap.parse_args()

    S = load_tables(args.data_dir)
    for mode in ("overall", "neighbors"):
        print(f"=== Mode: {mode} (cells >= 10 codas, m >= 3 gaps) ===")
        for name in ("S02", "S01", "S01 named (excl 9999)", "S01 named (with 9999)", "S19A"):
            codas = S[name]
            for only in ("all types", "without 1+1+3"):
                cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
                for d, g, ct, x in codas:
                    if len(x) >= 3 and (only == "all types" or ct != "1+1+3"):
                        cells[(d, g, ct, len(x))].append(x)
                by_date: dict[str, list[float]] = defaultdict(list)
                for k, rows in cells.items():
                    if len(rows) < 10:
                        continue
                    arr = np.asarray(rows, dtype=np.float64)
                    if mode == "overall":
                        ratio = float(arr.sum(axis=1).var(ddof=1) / arr.var(axis=0, ddof=1).sum())
                    else:
                        step = np.diff(arr, axis=0)
                        ratio = float((step.sum(axis=1) ** 2).sum() / (step ** 2).sum())
                    by_date[k[0]].append(ratio)
                geo = float(np.exp(np.mean([np.mean(np.log(v)) for v in by_date.values()])))
                plain = float(np.mean([np.mean(v) for v in by_date.values()]))
                print(f"  {name:22s} | {only:13s} | dates={len(by_date):3d} | geo={geo:.2f} | plain={plain:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
