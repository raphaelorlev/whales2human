#!/usr/bin/env python3
"""Score S429C bottom-phase search-click interval skewness across 7 regions."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

CLALL_SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TAGS_SHA256 = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"
SEED = 20261224


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def load_listed_tags(path: Path) -> dict[str, str]:
    tags: dict[str, str] = {}
    with path.open("r", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f, delimiter=" ")
        header = next(reader, None)
        if header is None:
            raise ValueError("Empty ListOfTagsUsed.txt")
        for row in reader:
            row = [c for c in row if c != ""]
            if len(row) < 3:
                continue
            tag = row[1].strip('"')
            region = row[2].strip('"')
            tags[tag] = region
    return tags


def load_clall_listed(path: Path, listed: dict[str, str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    t_buf: dict[str, list[float]] = defaultdict(list)
    z_buf: dict[str, list[float]] = defaultdict(list)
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
                t_buf[tag].append(t)
                z_buf[tag].append(z)
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for tag in sorted(t_buf):
        t_arr = np.asarray(t_buf[tag], dtype=np.float64)
        z_arr = np.asarray(z_buf[tag], dtype=np.float64)
        order = np.argsort(t_arr, kind="mergesort")
        out[tag] = (t_arr[order], z_arr[order])
    return out


def usual_mask(t: np.ndarray) -> np.ndarray:
    n = len(t)
    if n == 0:
        return np.zeros(0, dtype=bool)
    g_prev = np.empty(n, dtype=np.float64)
    g_next = np.empty(n, dtype=np.float64)
    g_prev[0] = 9.0
    g_next[-1] = 9.0
    if n > 1:
        dt = np.diff(t)
        g_prev[1:] = dt
        g_next[:-1] = dt
    return (g_prev > 0.2) & (g_next > 0.2)


def bowley_skewness(x: np.ndarray) -> float | None:
    q25, q50, q75 = np.quantile(x, [0.25, 0.50, 0.75], method="linear")
    iqr = float(q75 - q25)
    if iqr <= 0.0:
        return None
    return float((q75 + q25 - 2.0 * q50) / iqr)


def moment_skewness(x: np.ndarray) -> float | None:
    mu = float(np.mean(x))
    sd = float(np.std(x, ddof=0))
    if sd <= 0.0:
        return None
    return float(np.mean(((x - mu) / sd) ** 3))


def extract_dive_stats(
    t: np.ndarray,
    z: np.ndarray,
    depth_frac: float,
    ici_lo: float,
    ici_hi: float,
    lo_inclusive: bool,
    mode: str,
) -> list[float]:
    n = len(t)
    if n < 2:
        return []
    u = usual_mask(t)
    dt_all = np.diff(t)
    split_idx = np.flatnonzero(dt_all > 600.0) + 1
    starts = np.concatenate(([0], split_idx))
    ends = np.concatenate((split_idx, [n]))

    vals: list[float] = []
    for s, e in zip(starts, ends):
        if e - s < 2:
            continue
        zd = z[s:e]
        max_z = float(np.max(zd))
        if max_z < 200.0:
            continue
        td = t[s:e]
        ud = u[s:e]
        dt = np.diff(td)
        thresh = depth_frac * max_z
        both_u = ud[:-1] & ud[1:]
        both_deep = (zd[:-1] >= thresh) & (zd[1:] >= thresh)
        if lo_inclusive:
            in_band = (dt >= ici_lo) & (dt <= ici_hi)
        else:
            in_band = (dt > ici_lo) & (dt <= ici_hi)
        valid = dt[both_u & both_deep & in_band]
        if len(valid) < 40:
            continue
        x = np.log(valid)
        val = bowley_skewness(x) if mode == "bowley" else moment_skewness(x)
        if val is not None and math.isfinite(val):
            vals.append(val)
    return vals


def sign_flip_p(vals: np.ndarray, n_flips: int, seed: int) -> float:
    obs = float(np.mean(vals))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_flips, len(vals)))
    flips = np.mean(signs * vals[None, :], axis=1)
    ge = int(np.sum(np.abs(flips) >= abs(obs) - 1e-15))
    return float((ge + 1) / (n_flips + 1))


def exact_sign_flip_p(vals: np.ndarray) -> float:
    k = len(vals)
    if k == 0:
        return 1.0
    obs = abs(float(np.mean(vals)))
    total = 1 << k
    ge = 0
    for mask in range(total):
        s = 0.0
        for i in range(k):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / k) >= obs - 1e-15:
            ge += 1
    return float(ge / total)


def bootstrap_ci(vals: np.ndarray, n_boot: int, seed: int) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975], method="linear")
    return float(lo), float(hi)


def run_spec(
    tag_data: dict[str, tuple[np.ndarray, np.ndarray]],
    tag_region: dict[str, str],
    depth_frac: float,
    ici_lo: float,
    ici_hi: float,
    lo_inclusive: bool,
    mode: str,
) -> dict:
    tag_means: dict[str, float] = {}
    tag_dives: dict[str, int] = {}
    reg_tags: dict[str, list[float]] = defaultdict(list)
    reg_dives: dict[str, int] = defaultdict(int)

    for tag in sorted(tag_data):
        t, z = tag_data[tag]
        vals = extract_dive_stats(t, z, depth_frac, ici_lo, ici_hi, lo_inclusive, mode)
        if not vals:
            continue
        m = float(np.mean(vals))
        reg = tag_region[tag]
        tag_means[tag] = m
        tag_dives[tag] = len(vals)
        reg_tags[reg].append(m)
        reg_dives[reg] += len(vals)

    t_vals = np.asarray([tag_means[k] for k in sorted(tag_means)], dtype=np.float64)
    reg_names = sorted(reg_tags)
    r_vals = np.asarray([float(np.mean(reg_tags[r])) for r in reg_names], dtype=np.float64)

    s_tag = float(np.mean(t_vals))
    s_region = float(np.mean(r_vals))
    p_tag = sign_flip_p(t_vals, 10000, SEED)
    p_region = exact_sign_flip_p(r_vals)
    ci_lo, ci_hi = bootstrap_ci(t_vals, 2000, SEED)

    n_pos_tags = int(np.sum(t_vals > 0.0))
    n_neg_tags = int(np.sum(t_vals < 0.0))
    n_pos_regions = int(np.sum(r_vals > 0.0))
    n_neg_regions = int(np.sum(r_vals < 0.0))

    regions_out = {}
    for r in reg_names:
        arr = np.asarray(reg_tags[r], dtype=np.float64)
        regions_out[r] = {
            "n_tags": int(len(arr)),
            "n_dives": int(reg_dives[r]),
            "s_tag_mean": float(np.mean(arr)),
            "n_pos_tags": int(np.sum(arr > 0.0)),
        }

    return {
        "n_tags": int(len(t_vals)),
        "n_dives": int(sum(tag_dives.values())),
        "n_regions": int(len(reg_names)),
        "s_tag": s_tag,
        "s_region": s_region,
        "p_tag": p_tag,
        "p_region": p_region,
        "ci95_lo": ci_lo,
        "ci95_hi": ci_hi,
        "n_pos_tags": n_pos_tags,
        "n_neg_tags": n_neg_tags,
        "n_pos_regions": n_pos_regions,
        "n_neg_regions": n_neg_regions,
        "regions": regions_out,
    }


def decide_verdict(p1: dict, g2: dict, g3: dict) -> str:
    s = p1["s_tag"]
    p = p1["p_tag"]
    if p > 0.05 or abs(s) < 0.02:
        return "NOT_SUPPORTED"
    sign = 1 if s > 0 else -1
    same_reg = p1["n_pos_regions"] if sign > 0 else p1["n_neg_regions"]
    g2_ok = (g2["s_tag"] * sign > 0) and (g2["p_tag"] <= 0.025)
    g3_ok = (g3["s_tag"] * sign > 0) and (g3["p_tag"] <= 0.025)
    if abs(s) >= 0.05 and p <= 0.01 and same_reg >= 5 and g2_ok and g3_ok:
        return "BOTTOM_ICI_SKEWED"
    return "INCONCLUSIVE"


def self_test() -> None:
    rng = np.random.default_rng(SEED)

    def make_synth(kind: str) -> tuple[dict[str, tuple[np.ndarray, np.ndarray]], dict[str, str]]:
        td: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        tr: dict[str, str] = {}
        for i in range(40):
            tag = f"syn_{i:02d}"
            tr[tag] = f"R{i % 7}"
            if kind == "sym":
                dts = np.exp(rng.normal(math.log(0.65), 0.15, size=200))
            elif kind == "right":
                u = rng.uniform(size=200)
                dts = np.where(u < 0.70, rng.uniform(0.50, 0.65, size=200), rng.uniform(0.95, 1.45, size=200))
            else:
                u = rng.uniform(size=200)
                dts = np.where(u < 0.70, rng.uniform(0.95, 1.15, size=200), rng.uniform(0.35, 0.55, size=200))
            dts = np.clip(dts, 0.25, 2.0)
            t = np.concatenate(([0.0], np.cumsum(dts)))
            z = np.full_like(t, 500.0)
            td[tag] = (t, z)
        return td, tr

    td_sym, tr_sym = make_synth("sym")
    r_sym = run_spec(td_sym, tr_sym, 0.75, 0.20, 2.50, False, "bowley")
    assert r_sym["p_tag"] > 0.10, f"Symmetric failed: {r_sym}"

    td_r, tr_r = make_synth("right")
    r_r = run_spec(td_r, tr_r, 0.75, 0.20, 2.50, False, "bowley")
    assert r_r["s_tag"] > 0.15 and r_r["p_tag"] < 0.01, f"Right-skew failed: {r_r}"

    td_l, tr_l = make_synth("left")
    r_l = run_spec(td_l, tr_l, 0.75, 0.20, 2.50, False, "bowley")
    assert r_l["s_tag"] < -0.15 and r_l["p_tag"] < 0.01, f"Left-skew failed: {r_l}"

    # Boundary-crossing test: a shallow dip at index 25 must NOT fabricate an interval (24 -> 26)
    # Using exact binary float 0.5 s: all raw consecutive diffs are exactly 0.5 s (IQR == 0 -> []),
    # whereas filtering depth before diff would fabricate a 1.0 s gap (IQR > 0).
    t_dip2 = np.concatenate(([0.0], np.cumsum(np.full(59, 0.5))))
    z_dip2 = np.full(60, 400.0)
    z_dip2[25] = 100.0
    vals_dip = extract_dive_stats(t_dip2, z_dip2, 0.75, 0.20, 2.50, False, "bowley")
    assert vals_dip == [], f"Boundary-crossing fabricated an interval: {vals_dip}"

    print("SELF-TEST PASSED")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, help="Directory with clall.txt and ListOfTagsUsed.txt")
    ap.add_argument("--json-out", type=Path, help="Output JSON path")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return 0

    if not args.data_dir:
        ap.error("--data-dir is required unless --self-test is set")

    clall_path = args.data_dir / "clall.txt"
    tags_path = args.data_dir / "ListOfTagsUsed.txt"
    got_clall = sha256_file(clall_path)
    got_tags = sha256_file(tags_path)
    if got_clall != CLALL_SHA256:
        raise ValueError(f"clall.txt SHA-256 mismatch: {got_clall}")
    if got_tags != TAGS_SHA256:
        raise ValueError(f"ListOfTagsUsed.txt SHA-256 mismatch: {got_tags}")

    listed = load_listed_tags(tags_path)
    tag_data = load_clall_listed(clall_path, listed)

    p1 = run_spec(tag_data, listed, 0.75, 0.20, 2.50, False, "bowley")
    g1 = run_spec(tag_data, listed, 0.75, 0.20, 2.50, False, "moment")
    g2 = run_spec(tag_data, listed, 0.85, 0.20, 2.50, False, "bowley")
    g3 = run_spec(tag_data, listed, 0.75, 0.30, 1.50, True, "bowley")
    verdict = decide_verdict(p1, g2, g3)

    result = {
        "verdict": verdict,
        "sha256": {"clall.txt": got_clall, "ListOfTagsUsed.txt": got_tags},
        "P1_bowley_075": p1,
        "G1_moment_075": g1,
        "G2_bowley_085": g2,
        "G3_bowley_interior_030_150": g3,
    }

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    for label, d in [
        ("P1", p1),
        ("G1", g1),
        ("G2", g2),
        ("G3", g3),
    ]:
        print(
            f"{label}: n_tags={d['n_tags']} n_dives={d['n_dives']} "
            f"s_tag={d['s_tag']:+.6f} s_region={d['s_region']:+.6f} "
            f"p_tag={d['p_tag']:.6f} p_region={d['p_region']:.6f} "
            f"pos_tags={d['n_pos_tags']}/{d['n_tags']} pos_reg={d['n_pos_regions']}/{d['n_regions']} "
            f"CI95=[{d['ci95_lo']:+.6f}, {d['ci95_hi']:+.6f}]"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
