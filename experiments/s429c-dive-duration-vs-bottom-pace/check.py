#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for experiments/s429c-dive-duration-vs-bottom-pace.

Uses ZERO numpy/scipy. Verifies counts, b_tag, and b_region across P1, G1, G2, G3 to < 1e-9.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def ols_b1(X: list[list[float]], y: list[float]) -> float:
    p = len(X[0])
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for row, yv in zip(X, y):
        for i in range(p):
            Xty[i] += row[i] * yv
            for j in range(p):
                XtX[i][j] += row[i] * row[j]
    return solve_linear(XtX, Xty)[1]


def avg_ranks(xs: list[float]) -> list[float]:
    n = len(xs)
    order = sorted(range(n), key=lambda i: round(xs[i], 12))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and round(xs[order[j + 1]], 12) == round(xs[order[i]], 12):
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    rx, ry = avg_ranks(xs), avg_ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = sum((a - mx) ** 2 for a in rx)
    dy = sum((b - my) ** 2 for b in ry)
    den = math.sqrt(dx * dy)
    return num / den if den > 0.0 else 0.0


def pearson_r(xs: list[float], ys: list[float]) -> float:
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    dx = sum((a - mx) ** 2 for a in xs)
    dy = sum((b - my) ** 2 for b in ys)
    return num / math.sqrt(dx * dy)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    assert sha256_file(args.data_dir / "ListOfTagsUsed.txt") == SHA_TAGS
    assert sha256_file(args.data_dir / "clall.txt") == SHA_CLALL

    tag_reg = {}
    with (args.data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            p = line.strip().split()
            if len(p) >= 5:
                tag_reg[p[1].strip('"')] = p[2].strip('"')

    raw = defaultdict(list)
    with (args.data_dir / "clall.txt").open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            p = line.split()
            if len(p) < 4 or p[1] == "NA" or p[3] == "NA":
                continue
            try:
                tv, zv = float(p[1]), float(p[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw[p[2].strip('"')].append((tv, zv))

    dbt = {}
    for tag in sorted(raw.keys()):
        pts = raw[tag]
        pts.sort(key=lambda x: x[0])
        n = len(pts)
        if n < 2:
            continue
        t = [p[0] for p in pts]
        z = [p[1] for p in pts]
        u = [(9.0 if i == 0 else t[i] - t[i - 1]) > 0.2 and (9.0 if i == n - 1 else t[i + 1] - t[i]) > 0.2 for i in range(n)]
        starts = [0] + [i + 1 for i in range(n - 1) if t[i + 1] - t[i] > 600.0]
        ends = starts[1:] + [n]
        dl = []
        for s, e in zip(starts, ends):
            max_z = max(z[s:e])
            dur = t[e - 1] - t[s]
            if max_z < 200.0 or dur < 300.0:
                continue
            thr = 0.75 * max_z
            ln_icis = []
            for i in range(s, e - 1):
                if u[i] and u[i + 1] and z[i] >= thr and z[i + 1] >= thr:
                    dt = t[i + 1] - t[i]
                    if 0.20 < dt <= 2.50:
                        ln_icis.append(math.log(dt))
            if len(ln_icis) < 20:
                continue
            dl.append((math.log(dur), max_z / 1000.0, sum(ln_icis) / len(ln_icis)))
        if dl:
            dbt[tag] = dl

    specs = [("P1", True, "partial"), ("G1", True, "bivar"), ("G2", True, "spearman"), ("G3", False, "partial")]
    max_diff = 0.0
    for key, listed, mode in specs:
        tm = {}
        n_dives = 0
        for tag, dl in dbt.items():
            if listed and tag not in tag_reg:
                continue
            if len(dl) < 6:
                continue
            ld = [d[0] for d in dl]
            zk = [d[1] for d in dl]
            ys = [d[2] for d in dl]
            md, mz = sum(ld) / len(ld), sum(zk) / len(zk)
            if math.sqrt(sum((x - md) ** 2 for x in ld) / len(ld)) <= 1e-6:
                continue
            if math.sqrt(sum((x - mz) ** 2 for x in zk) / len(zk)) <= 1e-6:
                continue
            r = pearson_r(ld, zk)
            if r * r >= 0.95:
                continue
            if mode == "partial":
                tm[tag] = ols_b1([[1.0, a, b] for a, b in zip(ld, zk)], ys)
            elif mode == "bivar":
                tm[tag] = ols_b1([[1.0, a] for a in ld], ys)
            else:
                tm[tag] = spearman_rho(ld, ys)
            n_dives += len(dl)

        ref = score[key]
        assert len(tm) == ref["n_tags"], f"{key} n_tags"
        assert n_dives == ref["n_dives"], f"{key} n_dives"
        b_tag = sum(tm.values()) / len(tm)
        max_diff = max(max_diff, abs(b_tag - ref["b_tag"]))
        if listed:
            by_reg = defaultdict(list)
            for tg, val in tm.items():
                by_reg[tag_reg[tg]].append(val)
            b_reg = sum(sum(vs) / len(vs) for vs in by_reg.values()) / len(by_reg)
            max_diff = max(max_diff, abs(b_reg - ref["b_region"]))

    assert max_diff < 1e-9, f"Max diff {max_diff} >= 1e-9"
    print(f"check.py PASSED (4 cohorts + equal-region verified, max abs diff = {max_diff:.3e} < 1e-9)")


if __name__ == "__main__":
    main()
