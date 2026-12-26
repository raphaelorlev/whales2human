#!/usr/bin/env python3
"""Score S299R regular click-train duration vs non-buzz search pause duration."""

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

S299R_SHA256 = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SONAR_TYPES = {"CAS", "HPS", "MPS"}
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


def parse_float(val: str) -> float | None:
    if val is None or val == "" or val == "NA":
        return None
    try:
        x = float(val)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def load_dedup_rows(path: Path) -> tuple[list[dict], dict[str, float]]:
    seen: set[tuple[str, float]] = set()
    rows: list[dict] = []
    t_sonar: dict[str, float] = {}
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        for row in csv.DictReader(f):
            ind = (row.get("ind") or "").strip()
            sf = parse_float(row.get("sfromtot", ""))
            if not ind or sf is None or (ind, sf) in seen:
                continue
            seen.add((ind, sf))
            row["_sfrom"] = sf
            rows.append(row)
            if (row.get("ExposureType") or "").strip() in SONAR_TYPES:
                if ind not in t_sonar or sf < t_sonar[ind]:
                    t_sonar[ind] = sf
    return rows, t_sonar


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


def fit_slope(X: np.ndarray, y: np.ndarray) -> float:
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    return float(beta[1])


def run_spec(
    rows: list[dict],
    t_sonar: dict[str, float],
    pre_only: bool,
    min_depth_last: float,
    use_clickn: bool,
    min_n: int,
) -> dict:
    clusters: dict[str, list[tuple]] = defaultdict(list)
    for row in rows:
        if (row.get("Focal") or "").strip().upper() != "TRUE":
            continue
        if (row.get("ExposureType") or "").strip() != "BP":
            continue
        if (row.get("label") or "").strip() != "RC":
            continue
        if (row.get("nextLabel") or "").strip() != "RC":
            continue
        ind = (row.get("ind") or "").strip()
        sf = row["_sfrom"]
        if pre_only and ind in t_sonar and sf >= t_sonar[ind]:
            continue
        pdur = parse_float(row.get("pausedur", ""))
        df = parse_float(row.get("depth_first", ""))
        dl = parse_float(row.get("depth_last", ""))
        vs = parse_float(row.get("vspeed_mean", ""))
        pi = parse_float(row.get("pitch_mean", ""))
        od = parse_float(row.get("odba_rms", ""))
        if None in (pdur, df, dl, vs, pi, od) or pdur <= 0.0 or pdur > 60.0:
            continue
        if dl < min_depth_last:
            continue
        if use_clickn:
            cn = parse_float(row.get("ClickN", ""))
            if cn is None or cn <= 0.0:
                continue
            x_main = math.log(cn)
        else:
            dur = parse_float(row.get("duration", ""))
            if dur is None or dur <= 0.0:
                continue
            x_main = math.log(dur)
        dkm = 0.5 * (df + dl) / 1000.0
        clusters[ind[:8]].append((ind, sf, math.log(pdur), x_main, dkm, vs, pi, od))

    c_mats: list[tuple[np.ndarray, np.ndarray]] = []
    c_slopes: list[float] = []
    c_detail: dict[str, dict] = {}
    total_rows = 0

    for cid in sorted(clusters):
        recs = clusters[cid]
        if len(recs) < min_n:
            continue
        recs.sort(key=lambda r: (r[0], r[1]))
        y = np.asarray([r[2] for r in recs], dtype=np.float64)
        X = np.column_stack([
            np.ones(len(recs)),
            [r[3] for r in recs],
            [r[4] for r in recs],
            [r[5] for r in recs],
            [r[6] for r in recs],
            [r[7] for r in recs],
        ])
        b = fit_slope(X, y)
        c_mats.append((X, y))
        c_slopes.append(b)
        total_rows += len(recs)
        c_detail[cid] = {"n_trains": len(recs), "b": b}

    arr = np.asarray(c_slopes, dtype=np.float64)
    b_cluster = float(np.mean(arr))
    p_cluster = exact_sign_flip_p(arr)
    ci_lo, ci_hi = bootstrap_ci(arr, 2000, SEED)

    rng = np.random.default_rng(SEED)
    n_shifts = 500
    ge = 0
    obs_abs = abs(b_cluster)
    for _ in range(n_shifts):
        s_sum = 0.0
        for X, y in c_mats:
            shift = int(rng.integers(1, len(y)))
            s_sum += fit_slope(X, np.roll(y, shift))
        if abs(s_sum / len(c_mats)) >= obs_abs - 1e-15:
            ge += 1
    p_shift = float((ge + 1) / (n_shifts + 1))

    return {
        "n_clusters": int(len(arr)),
        "n_trains": int(total_rows),
        "b_cluster": b_cluster,
        "p_cluster": p_cluster,
        "p_shift": p_shift,
        "ci95_lo": ci_lo,
        "ci95_hi": ci_hi,
        "n_pos_clusters": int(np.sum(arr > 0.0)),
        "n_neg_clusters": int(np.sum(arr < 0.0)),
        "clusters": c_detail,
    }


def decide_verdict(p1: dict, g1: dict, g2: dict) -> str:
    b = p1["b_cluster"]
    pc = p1["p_cluster"]
    ps = p1["p_shift"]
    if pc > 0.05 or ps > 0.05 or abs(b) < 0.03:
        return "NOT_SUPPORTED"
    sign = 1 if b > 0 else -1
    g1_ok = (g1["b_cluster"] * sign > 0) and (g1["p_cluster"] <= 0.05)
    g2_ok = (g2["b_cluster"] * sign > 0) and (g2["p_cluster"] <= 0.05)
    if abs(b) >= 0.08 and pc <= 0.025 and ps <= 0.025 and g1_ok and g2_ok:
        return "RC_DUR_COUPLED_PAUSE"
    return "INCONCLUSIVE"


def self_test() -> None:
    rng = np.random.default_rng(20261225)

    def make_synth(beta_dur: float, depth_confound: float = 0.0) -> tuple[list[dict], dict[str, float]]:
        rows: list[dict] = []
        for c in range(12):
            cid = f"sw16_{100+c}a"
            for i in range(60):
                dkm = rng.uniform(0.2, 0.9)
                vs = rng.normal(0.0, 0.4)
                pi = rng.normal(0.0, 0.4)
                od = rng.uniform(0.5, 2.5)
                ln_dur = 3.5 + depth_confound * dkm + rng.normal(0.0, 0.6)
                ln_pdur = 1.8 + beta_dur * ln_dur + 0.8 * dkm + rng.normal(0.0, 0.35)
                pdur = min(55.0, max(0.5, math.exp(ln_pdur)))
                rows.append({
                    "ind": cid,
                    "_sfrom": float(i * 100.0),
                    "Focal": "TRUE",
                    "ExposureType": "BP",
                    "label": "RC",
                    "nextLabel": "RC",
                    "duration": str(math.exp(ln_dur)),
                    "ClickN": str(int(max(5, math.exp(ln_dur) * 1.2))),
                    "pausedur": str(pdur),
                    "depth_first": str(dkm * 1000.0),
                    "depth_last": str(dkm * 1000.0),
                    "vspeed_mean": str(vs),
                    "pitch_mean": str(pi),
                    "odba_rms": str(od),
                })
        return rows, {}

    r_null = run_spec(*make_synth(0.0), True, 0.0, False, 15)
    assert r_null["p_cluster"] > 0.10, f"Null failed: {r_null}"

    r_pos = run_spec(*make_synth(0.25), True, 0.0, False, 15)
    assert r_pos["b_cluster"] > 0.18 and r_pos["p_cluster"] < 0.01, f"Pos failed: {r_pos}"

    r_conf = run_spec(*make_synth(0.0, depth_confound=1.8), True, 0.0, False, 15)
    assert abs(r_conf["b_cluster"]) < 0.06 and r_conf["p_cluster"] > 0.10, f"Confound failed: {r_conf}"

    print("SELF-TEST PASSED")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return 0
    if not args.data_dir:
        ap.error("--data-dir is required unless --self-test is set")

    csv_path = args.data_dir / "s299r_supplement.csv"
    got = sha256_file(csv_path)
    if got != S299R_SHA256:
        raise ValueError(f"s299r_supplement.csv SHA-256 mismatch: {got}")

    rows, t_sonar = load_dedup_rows(csv_path)
    p1 = run_spec(rows, t_sonar, True, 0.0, False, 15)
    g1 = run_spec(rows, t_sonar, True, 200.0, False, 15)
    g2 = run_spec(rows, t_sonar, True, 0.0, True, 15)
    g3 = run_spec(rows, t_sonar, False, 0.0, False, 15)
    verdict = decide_verdict(p1, g1, g2)

    result = {
        "verdict": verdict,
        "sha256": {"s299r_supplement.csv": got},
        "P1_partial_pre": p1,
        "G1_deep_200m": g1,
        "G2_clickn": g2,
        "G3_all_bp": g3,
    }
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    for label, d in [("P1", p1), ("G1", g1), ("G2", g2), ("G3", g3)]:
        print(
            f"{label}: n_clusters={d['n_clusters']} n_trains={d['n_trains']} "
            f"b_cluster={d['b_cluster']:+.6f} p_cluster={d['p_cluster']:.6f} "
            f"p_shift={d['p_shift']:.6f} pos={d['n_pos_clusters']}/{d['n_clusters']} "
            f"CI95=[{d['ci95_lo']:+.6f}, {d['ci95_hi']:+.6f}]"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
