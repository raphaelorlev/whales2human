#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for s299r-sea-state-click-pace.

Zero shared code with score.py; uses only Python stdlib (no numpy/scipy).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

SHA_EXP = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"


def sha_ok(p: Path) -> None:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != SHA_EXP:
        raise SystemExit("SHA mismatch")


def fval(s: str | None) -> float | None:
    if s is None:
        return None
    t = s.strip()
    if not t or t.upper() in ("NA", "NAN", "NULL"):
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def gauss(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def ridge(Xtr: list[list[float]], ytr: list[float], Xte: list[list[float]], lam: float = 1.0) -> list[float]:
    n = len(Xtr)
    p = len(Xtr[0])
    mu = [sum(Xtr[i][j] for i in range(n)) / n for j in range(p)]
    sd = [math.sqrt(sum((Xtr[i][j] - mu[j]) ** 2 for i in range(n)) / (n - 1)) for j in range(p)]
    sd = [s if s > 0.0 else 1.0 for s in sd]
    Ztr = [[(Xtr[i][j] - mu[j]) / sd[j] for j in range(p)] for i in range(n)]
    Zte = [[(Xte[i][j] - mu[j]) / sd[j] for j in range(p)] for i in range(len(Xte))]
    ym = sum(ytr) / n
    yc = [v - ym for v in ytr]
    A = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
    b = [0.0] * p
    for i in range(n):
        zi, yi = Ztr[i], yc[i]
        for r in range(p):
            zr = zi[r]
            b[r] += zr * yi
            for c in range(p):
                A[r][c] += zr * zi[c]
    beta = gauss(A, b)
    return [ym + sum(z[j] * beta[j] for j in range(p)) for z in Zte]


def flt10(rows):
    cnt = defaultdict(int)
    for r in rows:
        cnt[r["cl"]] += 1
    return [r for r in rows if cnt[r["cl"]] >= 10]


def lodco_py(rows, xk, yk, ck):
    cls = sorted({r["cl"] for r in rows})
    m0s, m1s, rels = [], [], []
    for cl in cls:
        tr = [r for r in rows if r["cl"] != cl]
        te = [r for r in rows if r["cl"] == cl]
        p0 = ridge([r[xk] for r in tr], [r[yk] for r in tr], [r[xk] for r in te])
        p1 = ridge([r[xk] + [r[ck]] for r in tr], [r[yk] for r in tr], [r[xk] + [r[ck]] for r in te])
        yt = [r[yk] for r in te]
        m0 = sum((a - b) ** 2 for a, b in zip(yt, p0)) / len(yt)
        m1 = sum((a - b) ** 2 for a, b in zip(yt, p1)) / len(yt)
        m0s.append(m0)
        m1s.append(m1)
        rels.append(100.0 * (m0 - m1) / m0)
    return len(rows), len(cls), sum(m0s) / len(cls), sum(m1s) / len(cls), sum(rels) / len(cls)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    p = Path(args.data_dir) / "s299r_supplement.csv"
    if not p.exists():
        p = Path(args.data_dir) / "Supplement_data.csv"
    sha_ok(p)

    fs = {}
    bt = defaultdict(list)
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind", "") or "").strip()
            t0 = fval(r.get("sfromtot"))
            et = (r.get("ExposureType", "") or "").strip()
            if not ind or t0 is None:
                continue
            if et in ("CAS", "HPS", "MPS"):
                if ind not in fs or t0 < fs[ind]:
                    fs[ind] = t0
                continue
            if et != "BP" or (r.get("label", "") or "").strip() != "RC":
                continue
            vals = [fval(r.get(k)) for k in ("SeaState", "Swell", "depth_first", "vspeed_mean", "pitch_mean", "odba_rms", "fluken", "duration", "ICI_med")]
            if any(v is None for v in vals):
                continue
            ss, sw, df, vs, pm, od, fl, dur, im = vals
            if dur <= 0.0 or not (0.20 <= im <= 2.50):
                continue
            bt[ind].append({
                "cl": ind[:8], "t0": t0, "ss": ss, "sw": sw, "df": df,
                "xp": [df, vs, pm, od, fl, math.log(dur)],
                "xd": [df, vs, pm, od, fl, math.log(im)],
                "yp": math.log(im), "yd": math.log(dur),
            })

    rows = []
    for ind in sorted(bt):
        cut = fs.get(ind, math.inf)
        seen, kept = set(), []
        for x in bt[ind]:
            if x["t0"] >= cut or x["t0"] in seen:
                continue
            seen.add(x["t0"])
            kept.append(x)
        kept.sort(key=lambda x: x["t0"])
        rows.extend(kept)
    rows = flt10(rows)
    rows_g1 = flt10([r for r in rows if r["df"] >= 200.0])

    tasks = [
        ("p1", rows, "xp", "yp", "ss"),
        ("s1", rows, "xp", "yp", "sw"),
        ("s2", rows, "xd", "yd", "ss"),
        ("g1", rows_g1, "xp", "yp", "ss"),
    ]
    md = 0.0
    for k, sub, xk, yk, ck in tasks:
        nt, nc, m0, m1, rel = lodco_py(sub, xk, yk, ck)
        exp = ref[k]
        assert nt == exp["n_trains"] and nc == exp["n_clusters"]
        for a, b in ((m0, exp["eq_mse0"]), (m1, exp["eq_mse1"]), (rel, exp["eq_rel_gain"])):
            d = abs(a - b)
            md = max(md, d)
            assert d < 1e-9, f"{k} diff {d}"
    print(f"check.py PASSED ({len(tasks)} evaluations verified, max abs diff = {md:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
