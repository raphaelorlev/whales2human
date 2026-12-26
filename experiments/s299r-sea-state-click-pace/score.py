#!/usr/bin/env python3
"""Does sea state alter regular search-click pace or train duration? (S299R pre-exposure)

Implements experiments/s299r-sea-state-click-pace/plan.md verbatim.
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

import numpy as np

EXPECTED_SHA256 = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SONAR_TYPES = {"CAS", "HPS", "MPS"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = raw.strip()
    if not s or s.upper() in {"NA", "NAN", "NULL"}:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def filter_cl10(rows: list[dict]) -> list[dict]:
    cnt: dict[str, int] = defaultdict(int)
    for r in rows:
        cnt[r["cluster"]] += 1
    return [r for r in rows if cnt[r["cluster"]] >= 10]


def load_s299r(data_dir: Path) -> list[dict]:
    p = data_dir / "s299r_supplement.csv"
    if not p.exists():
        p = data_dir / "Supplement_data.csv"
    if sha256_file(p) != EXPECTED_SHA256:
        raise ValueError("SHA-256 mismatch")

    first_sonar: dict[str, float] = {}
    raw: dict[str, list[dict]] = defaultdict(list)
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ind = (row.get("ind", "") or "").strip()
            t0 = parse_float(row.get("sfromtot"))
            et = (row.get("ExposureType", "") or "").strip()
            if not ind or t0 is None:
                continue
            if et in SONAR_TYPES:
                if ind not in first_sonar or t0 < first_sonar[ind]:
                    first_sonar[ind] = t0
                continue
            if et != "BP" or (row.get("label", "") or "").strip() != "RC":
                continue
            vals = [parse_float(row.get(k)) for k in ("SeaState", "Swell", "depth_first", "vspeed_mean", "pitch_mean", "odba_rms", "fluken", "duration", "ICI_med")]
            if any(v is None for v in vals):
                continue
            ss, sw, df, vs, pm, od, fl, dur, im = vals
            if dur <= 0.0 or not (0.20 <= im <= 2.50):
                continue
            raw[ind].append({
                "ind": ind,
                "cluster": ind[:8],
                "t0": t0,
                "SeaState": ss,
                "Swell": sw,
                "depth_first": df,
                "x_pace": [df, vs, pm, od, fl, math.log(dur)],
                "x_dur": [df, vs, pm, od, fl, math.log(im)],
                "y_pace": math.log(im),
                "y_dur": math.log(dur),
            })

    out = []
    for ind in sorted(raw):
        cut = first_sonar.get(ind, math.inf)
        seen = set()
        kept = []
        for r in raw[ind]:
            if r["t0"] >= cut or r["t0"] in seen:
                continue
            seen.add(r["t0"])
            kept.append(r)
        kept.sort(key=lambda x: x["t0"])
        out.extend(kept)
    return filter_cl10(out)


def fit_ridge(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = 1.0):
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0, ddof=1)
    sd_s = np.where(sd > 0.0, sd, 1.0)
    Z_tr = (X_tr - mu) / sd_s
    Z_te = (X_te - mu) / sd_s
    ym = float(y_tr.mean())
    yc = y_tr - ym
    p = Z_tr.shape[1]
    beta = np.linalg.solve(Z_tr.T @ Z_tr + lam * np.eye(p, dtype=np.float64), Z_tr.T @ yc)
    return ym + Z_te @ beta, beta, sd_s


def lodco_eval(rows: list[dict], xkey: str, ykey: str, cue: np.ndarray, lam: float = 1.0) -> dict:
    cls = sorted({r["cluster"] for r in rows})
    X0 = np.asarray([r[xkey] for r in rows], dtype=np.float64)
    X1 = np.column_stack([X0, cue])
    y = np.asarray([r[ykey] for r in rows], dtype=np.float64)
    cl_arr = np.asarray([r["cluster"] for r in rows])

    m0s, m1s, dms, rels, betas = [], [], [], [], []
    se0_all, se1_all = [], []
    for cl in cls:
        te = cl_arr == cl
        tr = ~te
        p0, _, _ = fit_ridge(X0[tr], y[tr], X0[te], lam=lam)
        p1, b1, sd1 = fit_ridge(X1[tr], y[tr], X1[te], lam=lam)
        se0 = (y[te] - p0) ** 2
        se1 = (y[te] - p1) ** 2
        m0 = float(se0.mean())
        m1 = float(se1.mean())
        dm = m0 - m1
        rg = 100.0 * dm / m0 if m0 > 0.0 else 0.0
        m0s.append(m0)
        m1s.append(m1)
        dms.append(dm)
        rels.append(rg)
        betas.append(float(b1[-1] / sd1[-1]))
        se0_all.append(se0)
        se1_all.append(se1)

    pm0 = float(np.concatenate(se0_all).mean())
    pm1 = float(np.concatenate(se1_all).mean())
    prel = 100.0 * (pm0 - pm1) / pm0 if pm0 > 0.0 else 0.0
    return {
        "n_trains": len(rows),
        "n_clusters": len(cls),
        "eq_mse0": float(np.mean(m0s)),
        "eq_mse1": float(np.mean(m1s)),
        "eq_dmse": float(np.mean(dms)),
        "eq_rel_gain": float(np.mean(rels)),
        "pooled_rel_gain": prel,
        "pos_clusters": sum(1 for d in dms if d > 0.0),
        "mean_beta_raw": float(np.mean(betas)),
        "cluster_dmse": dms,
        "cluster_rel": rels,
    }


def exact_sign_flip(vals: list[float]) -> float:
    c = len(vals)
    obs = abs(sum(vals) / c)
    tot = 1 << c
    cnt = 0
    for mask in range(tot):
        s = 0.0
        for i in range(c):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / c) >= obs - 1e-15:
            cnt += 1
    return cnt / tot


def full_eval(rows: list[dict], xkey: str, ykey: str, ckey: str, n_perm: int = 500, seed: int = 20261224) -> dict:
    cue = np.asarray([r[ckey] for r in rows], dtype=np.float64)
    res = lodco_eval(rows, xkey, ykey, cue, lam=1.0)
    res["p_cluster"] = exact_sign_flip(res["cluster_dmse"])
    rng = np.random.default_rng(seed)
    arr = np.asarray(res["cluster_rel"], dtype=np.float64)
    idx = rng.integers(0, len(arr), size=(2000, len(arr)))
    lo, hi = np.quantile(arr[idx].mean(axis=1), [0.025, 0.975], method="linear")
    res["ci_lo"], res["ci_hi"] = float(lo), float(hi)

    # 500-permutation cluster-mean shuffle null
    cls = sorted({r["cluster"] for r in rows})
    cl_idxs = [np.asarray([i for i, r in enumerate(rows) if r["cluster"] == cl], dtype=np.int64) for cl in cls]
    cl_means = np.asarray([float(cue[ix].mean()) for ix in cl_idxs], dtype=np.float64)
    rng_p = np.random.default_rng(seed)
    null_g = np.empty(n_perm, dtype=np.float64)
    for k in range(n_perm):
        perm_m = rng_p.permutation(cl_means)
        sh = cue.copy()
        for ci, ix in enumerate(cl_idxs):
            sh[ix] = cue[ix] + (perm_m[ci] - cl_means[ci])
        null_g[k] = lodco_eval(rows, xkey, ykey, sh, lam=1.0)["eq_rel_gain"]
    res["p_perm"] = float((1 + np.sum(null_g >= res["eq_rel_gain"] - 1e-15)) / (n_perm + 1))
    return res


def decide_verdict(p1: dict, g1: dict) -> str:
    if (
        p1["eq_rel_gain"] >= 1.0
        and p1["p_cluster"] <= 0.01
        and p1["p_perm"] <= 0.01
        and (p1["pos_clusters"] / p1["n_clusters"]) >= 0.75
        and g1["eq_rel_gain"] > 0.0
    ):
        return "SUPPORTED_SEA_STATE_PACE"
    if p1["eq_rel_gain"] <= 0.0 or p1["p_cluster"] > 0.05 or p1["p_perm"] > 0.05:
        return "NOT_SUPPORTED"
    return "INCONCLUSIVE"


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(20261224)
    rn, rp = [], []
    for c in range(12):
        cl = f"sw20_{100+c:03d}"
        ss = float(rng.uniform(1.0, 5.0))
        for _ in range(60):
            x0 = rng.normal(0.0, 1.0, size=6).tolist()
            yb = 0.1 * x0[0] + float(rng.normal(0.0, 0.25))
            rn.append({"cluster": cl, "x_pace": x0, "y_pace": yb, "SeaState": ss + float(rng.normal(0.0, 0.05))})
            rp.append({"cluster": cl, "x_pace": x0, "y_pace": yb + 0.15 * ss, "SeaState": ss + float(rng.normal(0.0, 0.05))})
    en = full_eval(rn, "x_pace", "y_pace", "SeaState", n_perm=100, seed=101)
    ep = full_eval(rp, "x_pace", "y_pace", "SeaState", n_perm=100, seed=102)
    print(f"  [Noise SeaState]   rel={en['eq_rel_gain']:+.3f}% p_cl={en['p_cluster']:.4f} p_perm={en['p_perm']:.4f}")
    print(f"  [Planted SeaState] rel={ep['eq_rel_gain']:+.3f}% p_cl={ep['p_cluster']:.4f} p_perm={ep['p_perm']:.4f}")
    assert en["eq_rel_gain"] <= 0.5 and ep["eq_rel_gain"] > 5.0 and ep["p_perm"] < 0.02
    print("Self-test PASSED.")


def fmt(label: str, r: dict) -> str:
    return (
        f"{label:26s} | n={r['n_trains']:4d} cl={r['n_clusters']:2d} | "
        f"M0={r['eq_mse0']:.6f} M1={r['eq_mse1']:.6f} | "
        f"rel={r['eq_rel_gain']:+.3f}% (pool {r['pooled_rel_gain']:+.3f}%) "
        f"pos={r['pos_clusters']}/{r['n_clusters']} | beta={r['mean_beta_raw']:+.4f} | "
        f"p_cl={r['p_cluster']:.4f} p_pm={r['p_perm']:.4f} CI=[{r['ci_lo']:+.3f}%, {r['ci_hi']:+.3f}%]"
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

    rows = load_s299r(Path(args.data_dir))
    rows_g1 = filter_cl10([r for r in rows if r["depth_first"] >= 200.0])

    p1 = full_eval(rows, "x_pace", "y_pace", "SeaState")
    s1 = full_eval(rows, "x_pace", "y_pace", "Swell")
    s2 = full_eval(rows, "x_dur", "y_dur", "SeaState")
    g1 = full_eval(rows_g1, "x_pace", "y_pace", "SeaState")

    verdict = decide_verdict(p1, g1)
    print(f"Loaded S299R strictly pre-exposure dedup RC trains: {len(rows)} ({p1['n_clusters']} day-clusters)")
    print("\n=== PRIMARY, SECONDARY & GUARD (LODCO Ridge, lambda=1.0) ===")
    print(fmt("P1: ln(ICI_med) ~ SeaState", p1))
    print(fmt("S1: ln(ICI_med) ~ Swell", s1))
    print(fmt("S2: ln(dur) ~ SeaState", s2))
    print(fmt("G1: depth>=200m (P1)", g1))
    print(f"\nVERDICT: {verdict}")

    out = {"p1": p1, "s1": s1, "s2": s2, "g1": g1, "verdict": verdict}
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
