#!/usr/bin/env python3
"""Scaling of relative coda duration variability with click count across 3 oceans.

Implements experiments/cross-ocean-coda-duration-cv/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA256 = {
    "S02": ("pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("med.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S19A": ("S19A.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}
NOISE_TYPES = {"", "NOISE", "*NOISE*", "#N/A", "NA", "NAN"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_date(raw: str, fmt: str) -> str | None:
    s = (raw or "").strip()
    if not s:
        return None
    if fmt == "ymd":
        p = s.split("-")
        if len(p) == 3 and all(x.isdigit() for x in p):
            y, m, d = map(int, p)
            if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{m:02d}-{d:02d}"
        return None
    if fmt == "mdy":
        p = s.split("/")
        if len(p) == 3 and all(x.isdigit() for x in p):
            m, d, y = map(int, p)
            if y < 100:
                y += 2000 if y < 70 else 1900
            if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{m:02d}-{d:02d}"
        return None
    if fmt == "dmy":
        sep = "-" if "-" in s else "/"
        p = s.split(sep)
        if len(p) == 3 and all(x.isdigit() for x in p):
            if len(p[0]) == 4:
                y, m, d = map(int, p)
            else:
                a, b, y = map(int, p)
                if y < 100:
                    y += 2000 if y < 70 else 1900
                m, d = (a, b) if (b > 12 and a <= 12) else (b, a)
            if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{m:02d}-{d:02d}"
        return None
    return None


def valid_ctype(raw: str) -> str | None:
    s = (raw or "").strip()
    if not s or s.upper() in NOISE_TYPES or "NOISE" in s.upper():
        return None
    return s


def parse_icis(row: dict[str, str], m: int) -> list[float] | None:
    vals = []
    for k in range(1, m + 1):
        sv = (row.get(f"ICI{k}", "") or "").strip()
        if not sv:
            return None
        try:
            v = float(sv)
        except ValueError:
            return None
        if not math.isfinite(v) or v <= 0.0:
            return None
        vals.append(v)
    return vals


def load_catalogues(data_dir: Path) -> dict[str, list[dict]]:
    paths = {}
    for k, (fn, sha) in EXPECTED_SHA256.items():
        p = data_dir / fn
        if sha256_file(p) != sha:
            raise ValueError(f"SHA mismatch for {k}")
        paths[k] = p

    out: dict[str, list[dict]] = {k: [] for k in EXPECTED_SHA256}

    with paths["S02"].open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = norm_date(r.get("date", ""), "ymd")
            ct = valid_ctype(r.get("coda_type", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(r.get("nclicks", "")))
            except ValueError:
                continue
            if nc < 3:
                continue
            icis = parse_icis(r, nc - 1)
            if icis is None:
                continue
            grp = (r.get("clan_name", "") or "").strip() or dt
            out["S02"].append({"date": dt, "group": grp, "ctype": ct, "icis": icis})

    with paths["S782M"].open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam", "") or "").strip().lower() != "clean":
                continue
            dt = norm_date(r.get("date", ""), "mdy")
            ct = valid_ctype(r.get("codatype", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(r.get("nclicks", "")))
            except ValueError:
                continue
            if nc < 3:
                continue
            icis = parse_icis(r, nc - 1)
            if icis is None:
                continue
            out["S782M"].append({"date": dt, "group": dt, "ctype": ct, "icis": icis})

    cnum_date = {}
    with paths["S01"].open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = norm_date(r.get("Date", ""), "dmy")
            cn = (r.get("codaNUM2018", "") or "").strip()
            if dt and cn:
                cnum_date[cn] = dt
            ct = valid_ctype(r.get("CodaType", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(r.get("nClicks", "")))
            except ValueError:
                continue
            if nc < 3:
                continue
            icis = parse_icis(r, nc - 1)
            if icis is None:
                continue
            grp = (r.get("Unit", "") or "").strip() or dt
            out["S01"].append({"date": dt, "group": grp, "ctype": ct, "icis": icis})

    s19_raw = []
    td: dict[str, Counter] = defaultdict(Counter)
    with paths["S19A"].open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal", "") or "").strip() not in ("1", "1.0"):
                continue
            tg = (r.get("Tag", "") or "").strip()
            cn = (r.get("codaNUM2018", "") or "").strip()
            if tg and cn in cnum_date:
                td[tg][cnum_date[cn]] += 1
            ct = valid_ctype(r.get("guy_coda_type", ""))
            if not tg or not ct:
                continue
            icis = []
            for k in range(1, 41):
                sv = (r.get(f"ICI{k}", "") or "").strip()
                if not sv:
                    break
                try:
                    v = float(sv)
                except ValueError:
                    break
                if not math.isfinite(v) or v <= 0.0:
                    break
                icis.append(v)
            if len(icis) >= 2:
                s19_raw.append({"tag": tg, "ctype": ct, "icis": icis})

    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    dated = [{"date": modal[r["tag"]], "group": r["tag"], "ctype": r["ctype"], "icis": r["icis"], "m": len(r["icis"])} for r in s19_raw if r["tag"] in modal]
    # Exclude BOTH copies of cross-tag duplicates within (date, m) at <= 0.002 s
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, rec in enumerate(dated):
        by_dm[(rec["date"], rec["m"])].append(idx)
    contested = [False] * len(dated)
    for idxs in by_dm.values():
        k = len(idxs)
        for ai in range(k):
            ia = idxs[ai]
            for bi in range(ai + 1, k):
                ib = idxs[bi]
                if dated[ia]["group"] != dated[ib]["group"] and max(abs(a - b) for a, b in zip(dated[ia]["icis"], dated[ib]["icis"])) <= 0.002:
                    contested[ia] = True
                    contested[ib] = True
    for idx, rec in enumerate(dated):
        if not contested[idx]:
            out["S19A"].append(rec)
    return out


def ols_slope(x: np.ndarray, y: np.ndarray) -> float:
    dx = x - x.mean()
    dy = y - y.mean()
    return float(np.dot(dx, dy) / np.dot(dx, dx))


def sign_flip_p(vals: np.ndarray, target: float, rng: np.random.Generator, n_flips: int = 10000) -> float:
    d = len(vals)
    if d == 0:
        return 1.0
    shifted = vals - target
    obs = abs(float(shifted.mean()))
    if d <= 16:
        tot = 1 << d
        cnt = 0
        for mask in range(tot):
            s = 0.0
            for i in range(d):
                s += shifted[i] if ((mask >> i) & 1) else -shifted[i]
            if abs(s / d) >= obs - 1e-15:
                cnt += 1
        return cnt / tot
    signs = rng.choice([-1.0, 1.0], size=(n_flips, d))
    return float((1 + np.sum(np.abs(signs @ shifted) / d >= obs - 1e-15)) / (n_flips + 1))


def eval_catalogue(
    records: list[dict],
    metric: str = "sd",
    min_ici: float | None = None,
    seed: int = 20261224,
) -> dict:
    buckets: dict[tuple[str, str, str, int], list[float]] = defaultdict(list)
    for r in records:
        icis = r["icis"]
        if min_ici is not None and min(icis) <= min_ici:
            continue
        buckets[(r["date"], r["group"], r["ctype"], len(icis))].append(math.log(sum(icis)))

    by_date: dict[str, list[tuple[int, float, int]]] = defaultdict(list)
    for (dt, grp, ct, m), ldurs in sorted(buckets.items()):
        if len(ldurs) < 10:
            continue
        arr = np.asarray(ldurs, dtype=np.float64)
        if metric == "sd":
            v = float(arr.std(ddof=1))
        else:
            q25, q75 = np.quantile(arr, [0.25, 0.75], method="linear")
            v = float(q75 - q25)
        if v <= 0.0:
            continue
        by_date[dt].append((m, math.log(v), len(ldurs)))

    date_slopes = []
    n_cells = 0
    n_codas = 0
    for dt in sorted(by_date):
        items = by_date[dt]
        ms = [x[0] for x in items]
        if max(ms) - min(ms) < 2:
            continue
        x = np.log(np.asarray(ms, dtype=np.float64))
        y = np.asarray([x[1] for x in items], dtype=np.float64)
        date_slopes.append(ols_slope(x, y))
        n_cells += len(items)
        n_codas += sum(x[2] for x in items)

    if not date_slopes:
        return {"n_codas": 0, "n_cells": 0, "n_dates": 0, "b_date": math.nan, "p_zero": 1.0, "p_half": 1.0, "ci_lo": math.nan, "ci_hi": math.nan}

    arr = np.asarray(date_slopes, dtype=np.float64)
    b_date = float(arr.mean())
    rng = np.random.default_rng(seed)
    p_zero = sign_flip_p(arr, 0.0, rng)
    p_half = sign_flip_p(arr, -0.5, rng)
    idx = rng.integers(0, len(arr), size=(2000, len(arr)))
    lo, hi = np.quantile(arr[idx].mean(axis=1), [0.025, 0.975], method="linear")
    return {
        "n_codas": int(n_codas),
        "n_cells": int(n_cells),
        "n_dates": int(len(arr)),
        "b_date": b_date,
        "p_zero": p_zero,
        "p_half": p_half,
        "ci_lo": float(lo),
        "ci_hi": float(hi),
    }


def decide_verdict(prim: dict[str, dict], guard: dict[str, dict]) -> str:
    oceans = ("S02", "S782M", "S01")
    n_indep = 0
    n_coh = 0
    for k in oceans:
        p, g = prim[k], guard[k]
        if p["n_dates"] == 0 or g["n_dates"] == 0:
            continue
        if p["b_date"] <= -0.25 and p["p_zero"] <= 0.0125 and (p["ci_lo"] <= -0.50 <= p["ci_hi"]) and g["b_date"] <= -0.25 and g["p_zero"] <= 0.025:
            n_indep += 1
        if p["b_date"] > -0.25 and p["p_half"] <= 0.0125 and not (p["ci_lo"] <= -0.50 <= p["ci_hi"]) and g["b_date"] > -0.25 and g["p_half"] <= 0.025:
            n_coh += 1
    if n_indep >= 2:
        return "INDEPENDENT_GAP_AVERAGING"
    if n_coh >= 2:
        return "COHERENT_TEMPO_SCALING"
    return "MIXED_OR_INCONCLUSIVE"


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(20261224)
    recs_ind, recs_coh = [], []
    for d in range(25):
        dt = f"2020-01-{d+1:02d}"
        for m in (2, 4, 6, 8):
            for _ in range(40):
                # Independent gaps: SD(ln Dur) ~ m^{-1/2}
                gi = np.exp(rng.normal(-1.5, 0.25, size=m)).tolist()
                recs_ind.append({"date": dt, "group": "G", "ctype": f"T{m}", "icis": gi})
                # Coherent tempo: shared tempo shift across all gaps
                t_shift = float(rng.normal(-1.5, 0.25))
                gc = np.exp(t_shift + rng.normal(0.0, 0.02, size=m)).tolist()
                recs_coh.append({"date": dt, "group": "G", "ctype": f"T{m}", "icis": gc})
    ri = eval_catalogue(recs_ind, seed=101)
    rc = eval_catalogue(recs_coh, seed=102)
    print(f"  [Independent gaps] b={ri['b_date']:+.4f}, p_zero={ri['p_zero']:.4f}, p_half={ri['p_half']:.4f}")
    print(f"  [Coherent tempo]   b={rc['b_date']:+.4f}, p_zero={rc['p_zero']:.4f}, p_half={rc['p_half']:.4f}")
    assert abs(ri["b_date"] + 0.50) < 0.10 and ri["p_zero"] < 0.01 and ri["p_half"] > 0.10
    assert abs(rc["b_date"]) < 0.10 and rc["p_half"] < 0.01 and rc["p_zero"] > 0.10
    print("Self-test PASSED.")


def fmt(label: str, r: dict) -> str:
    return (
        f"{label:24s} | n={r['n_codas']:5d} cells={r['n_cells']:3d} d={r['n_dates']:3d} | "
        f"b={r['b_date']:+.4f} | p(0)={r['p_zero']:.4f} p(-0.5)={r['p_half']:.4f} "
        f"CI=[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]"
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json-out", type=str, default="")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    cats = load_catalogues(Path(args.data_dir))
    prim = {k: eval_catalogue(cats[k], "sd", None) for k in ("S02", "S782M", "S01", "S19A")}
    g1 = {k: eval_catalogue(cats[k], "sd", 0.050) for k in ("S02", "S782M", "S01", "S19A")}
    g2 = {k: eval_catalogue(cats[k], "iqr", None) for k in ("S02", "S782M", "S01", "S19A")}
    verdict = decide_verdict(prim, g1)

    print("=== PRIMARY: slope(ln SD(ln Duration) ~ ln m) ===")
    for k in ("S02", "S782M", "S01", "S19A"):
        print(fmt(f"{k} primary", prim[k]))
    print("\n=== GUARD G1: min_ICI > 0.050 s ===")
    for k in ("S02", "S782M", "S01", "S19A"):
        print(fmt(f"{k} >50ms", g1[k]))
    print("\n=== GUARD G2: IQR(ln Duration) ===")
    for k in ("S02", "S782M", "S01", "S19A"):
        print(fmt(f"{k} IQR", g2[k]))
    print(f"\nVERDICT: {verdict}")

    out = {"primary": prim, "g1_minici": g1, "g2_iqr": g2, "verdict": verdict}
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
