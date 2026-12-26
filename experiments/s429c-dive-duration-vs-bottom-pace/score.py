#!/usr/bin/env python3
"""Within-whale coupling between dive duration and bottom-phase click pace beyond max depth (S429C).

Implements experiments/s429c-dive-duration-vs-bottom-pace/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"
SEED = 20261224


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_tag_meta(path: Path) -> dict[str, dict]:
    if sha256_file(path) != SHA_TAGS:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    meta = {}
    with path.open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            p = line.strip().split()
            if len(p) >= 5:
                meta[p[1].strip('"')] = {"region": p[2].strip('"')}
    return meta


def load_clall(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw_t: dict[str, list[float]] = defaultdict(list)
    raw_z: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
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
                tag = p[2].strip('"')
                raw_t[tag].append(tv)
                raw_z[tag].append(zv)
    out = {}
    for tag in sorted(raw_t.keys()):
        t = np.asarray(raw_t[tag], dtype=np.float64)
        z = np.asarray(raw_z[tag], dtype=np.float64)
        order = np.argsort(t, kind="mergesort")
        out[tag] = (t[order], z[order])
    return out


def usual_mask(t: np.ndarray) -> np.ndarray:
    if len(t) == 0:
        return np.zeros(0, dtype=bool)
    if len(t) == 1:
        return np.ones(1, dtype=bool)
    g = np.diff(t)
    return (np.r_[9.0, g] > 0.2) & (np.r_[g, 9.0] > 0.2)


def extract_dives(tags_data: dict[str, tuple[np.ndarray, np.ndarray]]) -> dict[str, list[dict]]:
    out = {}
    for tag in sorted(tags_data.keys()):
        t, z = tags_data[tag]
        if len(t) < 2:
            continue
        um = usual_mask(t)
        gaps = np.diff(t)
        splits = np.where(gaps > 600.0)[0] + 1
        starts = np.r_[0, splits]
        ends = np.r_[splits, len(t)]
        dlist = []
        for s, e in zip(starts, ends):
            td, zd, umd = t[int(s) : int(e)], z[int(s) : int(e)], um[int(s) : int(e)]
            max_z = float(np.max(zd))
            dur = float(td[-1] - td[0])
            if max_z < 200.0 or dur < 300.0:
                continue
            dt = np.diff(td)
            thr = 0.75 * max_z
            ok = umd[:-1] & umd[1:] & (zd[:-1] >= thr) & (zd[1:] >= thr) & (dt > 0.20) & (dt <= 2.50)
            if int(np.sum(ok)) < 20:
                continue
            dlist.append(
                {
                    "ln_dur": math.log(dur),
                    "z_km": max_z / 1000.0,
                    "y": float(np.mean(np.log(dt[ok]))),
                }
            )
        if dlist:
            out[tag] = dlist
    return out


def avg_ranks(x: np.ndarray) -> np.ndarray:
    xr = np.round(x, 12)
    order = np.argsort(xr, kind="mergesort")
    ranks = np.empty(len(xr), dtype=np.float64)
    i = 0
    n = len(xr)
    while i < n:
        j = i
        while j + 1 < n and xr[order[j + 1]] == xr[order[i]]:
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman_rho(x: np.ndarray, y: np.ndarray) -> float:
    rx, ry = avg_ranks(x), avg_ranks(y)
    xc, yc = rx - np.mean(rx), ry - np.mean(ry)
    den = math.sqrt(float(np.sum(xc * xc) * np.sum(yc * yc)))
    return float(np.sum(xc * yc) / den) if den > 0.0 else 0.0


def exact_sign_flip_p(vals: np.ndarray) -> float:
    n = len(vals)
    obs = abs(float(np.mean(vals)))
    total = 1 << n
    cnt = 0
    for mask in range(total):
        s = 0.0
        for i in range(n):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / n) >= obs - 1e-15:
            cnt += 1
    return cnt / total


def mc_sign_flip_p(vals: np.ndarray, n_flips: int, rng: np.random.Generator) -> float:
    obs = abs(float(np.mean(vals)))
    signs = rng.choice([-1.0, 1.0], size=(n_flips, len(vals)))
    means = np.abs(np.mean(signs * vals[None, :], axis=1))
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_flips + 1))


def boot_ci(vals: np.ndarray, n_boot: int, rng: np.random.Generator) -> tuple[float, float]:
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(lo), float(hi)


def eval_cohort(
    dbt: dict[str, list[dict]],
    tag_meta: dict[str, dict],
    listed_only: bool,
    mode: str,
    n_shifts: int,
    seed: int,
) -> dict:
    qual = []
    n_dives = 0
    for tag in sorted(dbt.keys()):
        if listed_only and tag not in tag_meta:
            continue
        dl = dbt[tag]
        if len(dl) < 6:
            continue
        ld = np.array([d["ln_dur"] for d in dl], dtype=np.float64)
        zk = np.array([d["z_km"] for d in dl], dtype=np.float64)
        y = np.array([d["y"] for d in dl], dtype=np.float64)
        sd_d = float(np.std(ld, ddof=0))
        sd_z = float(np.std(zk, ddof=0))
        if sd_d <= 1e-6 or sd_z <= 1e-6:
            continue
        r = float(np.corrcoef(ld, zk)[0, 1])
        if r * r >= 0.95:
            continue
        if mode == "partial":
            X = np.column_stack([np.ones(len(ld)), ld, zk])
            P = np.linalg.solve(X.T @ X, X.T)[1]
            val = float(P @ y)
            qual.append((tag, P, ld, y, val))
        elif mode == "bivar":
            X = np.column_stack([np.ones(len(ld)), ld])
            P = np.linalg.solve(X.T @ X, X.T)[1]
            val = float(P @ y)
            qual.append((tag, P, ld, y, val))
        else:
            val = spearman_rho(ld, y)
            qual.append((tag, None, ld, y, val))
        n_dives += len(ld)

    vals = np.array([q[4] for q in qual], dtype=np.float64)
    b_tag = float(np.mean(vals)) if len(vals) else math.nan
    pos_tags = int(np.sum(vals > 0.0)) if len(vals) else 0
    rng = np.random.default_rng(seed)
    p_tag = mc_sign_flip_p(vals, 10000, rng) if len(vals) else 1.0
    ci = list(boot_ci(vals, 2000, rng)) if len(vals) else [math.nan, math.nan]

    ge = 0
    obs_abs = abs(b_tag)
    for _ in range(n_shifts):
        sh_v = []
        for _tg, P, ld, y, _ in qual:
            k = int(rng.integers(1, len(y)))
            y_sh = np.roll(y, k)
            sh_v.append(float(P @ y_sh) if P is not None else spearman_rho(ld, y_sh))
        if abs(float(np.mean(sh_v))) >= obs_abs - 1e-15:
            ge += 1
    p_sh = float((1 + ge) / (n_shifts + 1))

    reg_summary = {}
    b_region = math.nan
    p_region = 1.0
    same_sign_regs = 0
    if listed_only and qual:
        by_reg: dict[str, list[float]] = defaultdict(list)
        for tg, _, _, _, v in qual:
            by_reg[tag_meta[tg]["region"]].append(v)
        regs = sorted(by_reg.keys())
        rvals = np.array([float(np.mean(by_reg[r])) for r in regs], dtype=np.float64)
        b_region = float(np.mean(rvals))
        p_region = exact_sign_flip_p(rvals)
        sgn = 1.0 if b_tag >= 0 else -1.0
        same_sign_regs = int(np.sum(rvals * sgn > 0.0))
        for r, rv in zip(regs, rvals):
            reg_summary[r] = {"n_tags": len(by_reg[r]), "mean": float(rv), "pos": sum(1 for x in by_reg[r] if x > 0.0)}

    return {
        "n_tags": len(qual),
        "n_dives": n_dives,
        "b_tag": b_tag,
        "pos_tags": pos_tags,
        "p_tag": p_tag,
        "p_shift": p_sh,
        "ci95": ci,
        "b_region": b_region,
        "p_region": p_region,
        "same_sign_regs": same_sign_regs,
        "regions": reg_summary,
    }


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(SEED)
    meta = {f"T{i}": {"region": f"R{i % 7}"} for i in range(56)}
    for label, slope in [("AR(1) null", 0.0), ("Planted +0.25", 0.25)]:
        dbt = {}
        for tg in meta:
            ld, zk, e = [7.5], [0.7], [0.0]
            for _ in range(11):
                ld.append(0.4 * (ld[-1] - 7.5) + 7.5 + float(rng.normal(0.0, 0.25)))
                zk.append(0.4 * (zk[-1] - 0.7) + 0.7 + float(rng.normal(0.0, 0.15)))
                e.append(0.3 * e[-1] + float(rng.normal(0.0, 0.08)))
            dbt[tg] = [{"ln_dur": d, "z_km": z, "y": -0.3 + slope * (d - 7.5) + 0.1 * z + ei} for d, z, ei in zip(ld, zk, e)]
        res = eval_cohort(dbt, meta, True, "partial", 200, SEED + 1)
        print(f"  [{label}] b_tag={res['b_tag']:+.4f}, p_tag={res['p_tag']:.4f}, p_sh={res['p_shift']:.4f}")
        if slope == 0.0:
            assert res["p_shift"] > 0.10
        else:
            assert abs(res["b_tag"] - 0.25) < 0.08 and res["p_shift"] < 0.01
    print("Self-test PASSED.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return
    if not args.data_dir:
        raise SystemExit("--data-dir required")

    tag_meta = load_tag_meta(args.data_dir / "ListOfTagsUsed.txt")
    tags_data = load_clall(args.data_dir / "clall.txt")
    dbt = extract_dives(tags_data)

    p1 = eval_cohort(dbt, tag_meta, True, "partial", 500, SEED)
    g1 = eval_cohort(dbt, tag_meta, True, "bivar", 500, SEED + 10)
    g2 = eval_cohort(dbt, tag_meta, True, "spearman", 500, SEED + 20)
    g3 = eval_cohort(dbt, tag_meta, False, "partial", 500, SEED + 30)

    sgn = 1.0 if p1["b_tag"] >= 0 else -1.0
    if (
        abs(p1["b_tag"]) >= 0.05
        and p1["p_tag"] <= 0.01
        and p1["p_shift"] <= 0.01
        and p1["same_sign_regs"] >= 5
        and g1["b_tag"] * sgn > 0
        and g1["p_tag"] <= 0.025
    ):
        verdict = "DIVE_DUR_PACE_COUPLED"
    elif p1["p_tag"] > 0.05 or p1["p_shift"] > 0.05 or abs(p1["b_tag"]) < 0.02:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    print("=== S429C WITHIN-WHALE DIVE DURATION VS BOTTOM-PHASE CLICK PACE ===")
    for name, r in [
        ("P1 partial (given depth) ", p1),
        ("G1 bivariate (no depth)  ", g1),
        ("G2 Spearman rho          ", g2),
        ("G3 all tags partial      ", g3),
    ]:
        print(
            f"{name} | tags={r['n_tags']:3d} dives={r['n_dives']:4d} | "
            f"b_tag={r['b_tag']:+.4f} (pos={r['pos_tags']}/{r['n_tags']}) "
            f"p_tag={r['p_tag']:.4f} p_sh={r['p_shift']:.4f} CI=[{r['ci95'][0]:+.4f}, {r['ci95'][1]:+.4f}]"
        )
    print(f"  P1 Equal-region ({len(p1['regions'])} regs): b_reg={p1['b_region']:+.4f}, same_sign={p1['same_sign_regs']}/{len(p1['regions'])}, p_reg={p1['p_region']:.4f}")
    for reg, rv in sorted(p1["regions"].items()):
        print(f"    {reg:15s}: n={rv['n_tags']:2d}, mean={rv['mean']:+.4f} (pos={rv['pos']}/{rv['n_tags']})")
    print(f"\nVERDICT: {verdict}")

    out = {"verdict": verdict, "P1": p1, "G1": g1, "G2": g2, "G3": g3}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
