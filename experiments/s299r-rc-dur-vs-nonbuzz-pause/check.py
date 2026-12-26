#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for s299r-rc-dur-vs-nonbuzz-pause."""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

SONAR_TYPES = {"CAS", "HPS", "MPS"}


def pfloat(v: str | None) -> float | None:
    if not v or v == "NA":
        return None
    try:
        x = float(v)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r != col:
                f = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def ols_slope(X: list[list[float]], y: list[float]) -> float:
    p = len(X[0])
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for row, yi in zip(X, y):
        for i in range(p):
            Xty[i] += row[i] * yi
            ri = row[i]
            for j in range(p):
                XtX[i][j] += ri * row[j]
    return solve_linear(XtX, Xty)[1]


def load_rows(path: Path) -> tuple[list[dict], dict[str, float]]:
    seen: set[tuple[str, float]] = set()
    rows: list[dict] = []
    t_sonar: dict[str, float] = {}
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        for row in csv.DictReader(f):
            ind = (row.get("ind") or "").strip()
            sf = pfloat(row.get("sfromtot"))
            if not ind or sf is None or (ind, sf) in seen:
                continue
            seen.add((ind, sf))
            row["_sfrom"] = sf
            rows.append(row)
            if (row.get("ExposureType") or "").strip() in SONAR_TYPES:
                if ind not in t_sonar or sf < t_sonar[ind]:
                    t_sonar[ind] = sf
    return rows, t_sonar


def eval_spec(rows: list[dict], t_sonar: dict[str, float], pre_only: bool, min_dl: float, use_cn: bool, min_n: int) -> dict:
    cl: dict[str, list[tuple]] = defaultdict(list)
    for r in rows:
        if (r.get("Focal") or "").strip().upper() != "TRUE":
            continue
        if (r.get("ExposureType") or "").strip() != "BP":
            continue
        if (r.get("label") or "").strip() != "RC":
            continue
        if (r.get("nextLabel") or "").strip() != "RC":
            continue
        ind = (r.get("ind") or "").strip()
        sf = r["_sfrom"]
        if pre_only and ind in t_sonar and sf >= t_sonar[ind]:
            continue
        pdur = pfloat(r.get("pausedur"))
        df = pfloat(r.get("depth_first"))
        dl = pfloat(r.get("depth_last"))
        vs = pfloat(r.get("vspeed_mean"))
        pi = pfloat(r.get("pitch_mean"))
        od = pfloat(r.get("odba_rms"))
        if None in (pdur, df, dl, vs, pi, od) or pdur <= 0.0 or pdur > 60.0:
            continue
        if dl < min_dl:
            continue
        if use_cn:
            cn = pfloat(r.get("ClickN"))
            if cn is None or cn <= 0.0:
                continue
            xm = math.log(cn)
        else:
            dur = pfloat(r.get("duration"))
            if dur is None or dur <= 0.0:
                continue
            xm = math.log(dur)
        cl[ind[:8]].append((ind, sf, math.log(pdur), xm, 0.5 * (df + dl) / 1000.0, vs, pi, od))

    slopes: list[float] = []
    tot = 0
    for cid in sorted(cl):
        recs = cl[cid]
        if len(recs) < min_n:
            continue
        recs.sort(key=lambda x: (x[0], x[1]))
        y = [x[2] for x in recs]
        X = [[1.0, x[3], x[4], x[5], x[6], x[7]] for x in recs]
        slopes.append(ols_slope(X, y))
        tot += len(recs)
    return {"n_clusters": len(slopes), "n_trains": tot, "b_cluster": sum(slopes) / len(slopes)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    rows, t_sonar = load_rows(args.data_dir / "s299r_supplement.csv")

    specs = [
        ("P1_partial_pre", True, 0.0, False, 15),
        ("G1_deep_200m", True, 200.0, False, 15),
        ("G2_clickn", True, 0.0, True, 15),
        ("G3_all_bp", False, 0.0, False, 15),
    ]
    max_diff = 0.0
    for key, pre, mdl, cn, mn in specs:
        got = eval_spec(rows, t_sonar, pre, mdl, cn, mn)
        exp = score[key]
        for ck in ("n_clusters", "n_trains"):
            if got[ck] != exp[ck]:
                raise AssertionError(f"{key}.{ck} mismatch: {got[ck]} != {exp[ck]}")
        diff = abs(got["b_cluster"] - exp["b_cluster"])
        max_diff = max(max_diff, diff)
        if diff >= 1e-9:
            raise AssertionError(f"{key}.b_cluster diff {diff} >= 1e-9")
    print(f"CHECK PASSED (pure Python stdlib, max_diff={max_diff:.3e})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
