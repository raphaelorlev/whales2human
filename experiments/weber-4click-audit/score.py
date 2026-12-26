#!/usr/bin/env python3
"""Score 4-click vs 5-10-click Weber-scaling audit on S02 and S19A.

Standard-library only (Python 3.11+). Implements the frozen plan in
experiments/weber-4click-audit/plan.md (commit a2870ba40).
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import re
import statistics
from collections import defaultdict
from pathlib import Path

PLAN_COMMIT = "a2870ba40"
S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
BAD_TOKENS = frozenset({"", "NA", "#N/A", "N/A", "UNK", "UNKNOWN"})
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
MIN_GROUP_CALLS = 5
EVEN_RATIO = 1.3
BOOT_B = 1000
SEED = 20261225
LOG_2PI = math.log(2.0 * math.pi)
T1843_NON_REG_BETA = 0.489

# Timing-grid sensitivity, added after scoring in review of #3184. Coarse-row rule from draft #3399:
# dated June 1992 to April 1993 and every positive gap a multiple of 5 ms (12.5 ms steps rounded to 5 ms).
COARSE_FIRST, COARSE_LAST = "1992-06-01", "1993-04-30"
COARSE_SLACK_MS = 0.051

CLANS = ("REG", "FP", "PALI", "PO", "RI", "SH", "SI")
DATE_BY_PREFIX = {
    "106": "2014-04-16",
    "114": "2014-04-24",
    "119": "2014-04-29",
    "061": "2015-03-02",
    "078": "2015-03-19",
    "085": "2015-03-26",
    "090": "2015-03-31",
    "091": "2015-04-01",
    "097": "2015-04-07",
    "100": "2015-04-10",
    "103": "2016-04-12",
    "115": "2016-04-24",
    "133": "2016-05-12",
    "134": "2016-05-13",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def parse_iso_date(s: str | None) -> str | None:
    s = (s or "").strip()
    if not DATE_RE.match(s):
        return None
    try:
        return datetime.date.fromisoformat(s).isoformat()
    except ValueError:
        return None


def finalize_groups(
    raw_groups: dict[tuple[str, str, str, int], list[list[float]]],
    stats: dict[str, int],
    unit_key: str,
) -> list[dict]:
    groups: list[dict] = []
    for (iso, unit, ctype, nc), calls in sorted(raw_groups.items()):
        n = len(calls)
        if n < MIN_GROUP_CALLS:
            stats["small_group_calls"] += n
            continue
        m = nc - 1
        df_scale = m / (m - 1)
        col_sums = [sum(c[k] for c in calls) for k in range(m)]
        mean_gaps = [s / n for s in col_sums]
        ratio = max(mean_gaps) / min(mean_gaps)
        is_even = ratio < EVEN_RATIO

        preds: list[float] = []
        r2s: list[float] = []
        abs_rs: list[float] = []
        pos_sq = [0.0] * m
        for c in calls:
            loo = [(col_sums[k] - c[k]) / (n - 1) for k in range(m)]
            scale = sum(c) / sum(loo)
            for k in range(m):
                p = scale * loo[k]
                res = c[k] - p
                preds.append(p)
                r2 = df_scale * res * res
                r2s.append(r2)
                abs_rs.append(abs(res))
                pos_sq[k] += r2

        rms_ms = math.sqrt(sum(r2s) / len(r2s))
        mad_ms = 1.4826 * statistics.median(abs_rs)
        pos_rms_ms = [math.sqrt(pos_sq[k] / n) for k in range(m)]

        groups.append({
            "date": iso,
            unit_key: unit,
            "ctype": ctype,
            "nc": nc,
            "n": n,
            "m": m,
            "mean_gap": sum(mean_gaps) / m,
            "mean_gaps": mean_gaps,
            "ratio": ratio,
            "is_even": is_even,
            "rms_ms": rms_ms,
            "mad_ms": mad_ms,
            "pos_rms_ms": pos_rms_ms,
            "preds": preds,
            "r2s": r2s,
        })
        stats["kept_groups"] += 1
        stats["kept_calls"] += n
    return groups


def in_coarse_months(row: dict[str, str]) -> bool:
    iso = parse_iso_date(row.get("date"))
    return iso is not None and COARSE_FIRST <= iso <= COARSE_LAST


def is_coarse_row(row: dict[str, str]) -> bool:
    if not in_coarse_months(row):
        return False
    gaps = [parse_float(v) for k, v in row.items() if re.fullmatch(r"ICI\d+", k or "")]
    ms = [1000.0 * g for g in gaps if g is not None and g > 0]
    return bool(ms) and all(abs(x - 5.0 * round(x / 5.0)) < COARSE_SLACK_MS for x in ms)


def load_s02_nc4(path: Path, exclude=None) -> tuple[list[dict], dict[str, int]]:
    if sha256_file(path) != S02_SHA:
        raise ValueError("S02 SHA-256 mismatch")
    stats: dict[str, int] = defaultdict(int)
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    raw_groups: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            stats["total_rows"] += 1
            if exclude is not None and exclude(r):
                stats["drop_timing_grid"] += 1
                stats["drop_timing_grid_nc4"] += parse_float(r.get("nclicks")) == 4
                continue
            clan = (r.get("clan_name") or "").strip()
            if clan.upper() in BAD_TOKENS:
                stats["drop_bad_clan"] += 1
                continue
            iso = parse_iso_date(r.get("date"))
            if iso is None:
                stats["drop_bad_date"] += 1
                continue
            ctype = (r.get("coda_type") or "").strip()
            if ctype.upper() in BAD_TOKENS:
                stats["drop_bad_type"] += 1
                continue
            nc_f = parse_float(r.get("nclicks"))
            if nc_f is None or int(nc_f) != nc_f:
                stats["drop_bad_nclicks"] += 1
                continue
            nc = int(nc_f)
            if nc != 4:
                stats["drop_not_nc4"] += 1
                continue
            m = nc - 1
            gaps_s: list[float] = []
            ok = True
            for k in range(1, m + 1):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps_s.append(v)
            if not ok:
                stats["drop_bad_gap"] += 1
                continue
            dkey = (iso, clan, nc)
            if any(max(abs(a - b) for a, b in zip(gaps_s, prev)) <= DUP_TOL_S for prev in seen[dkey]):
                stats["drop_dup"] += 1
                continue
            seen[dkey].append(gaps_s)
            raw_groups[(iso, clan, ctype, nc)].append([g * 1000.0 for g in gaps_s])
            stats["eligible_calls"] += 1

    groups = finalize_groups(raw_groups, stats, unit_key="clan")
    return groups, dict(stats)


def load_s19a_focal(path: Path, drop_both_cross_tag: bool = False) -> tuple[list[dict], dict[str, int]]:
    if sha256_file(path) != S19A_SHA:
        raise ValueError("S19A SHA-256 mismatch")
    stats: dict[str, int] = defaultdict(int)
    candidates: list[tuple[int, str, str, str, int, list[float]]] = []

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for idx, r in enumerate(csv.DictReader(f)):
            stats["total_rows"] += 1
            foc = (r.get("Focal") or "").strip()
            if foc not in ("1", "1.0"):
                stats["drop_non_focal"] += 1
                continue
            tag = (r.get("Tag") or "").strip()
            if tag.upper() in BAD_TOKENS or len(tag) < 5 or tag[2:5] not in DATE_BY_PREFIX:
                stats["drop_bad_tag"] += 1
                continue
            iso = DATE_BY_PREFIX[tag[2:5]]
            ctype = (r.get("guy_coda_type") or "").strip()
            if ctype.upper() in BAD_TOKENS:
                stats["drop_bad_type"] += 1
                continue
            nc_f = parse_float(r.get("nClicks"))
            if nc_f is None or int(nc_f) != nc_f:
                stats["drop_bad_nclicks"] += 1
                continue
            nc = int(nc_f)
            if nc < 4 or nc > 10:
                stats["drop_nc_range"] += 1
                continue
            m = nc - 1
            gaps_s: list[float] = []
            ok = True
            for k in range(1, m + 1):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps_s.append(v)
            if not ok:
                stats["drop_bad_gap"] += 1
                continue
            candidates.append((idx, iso, tag, ctype, nc, gaps_s))

    raw_groups: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)

    if not drop_both_cross_tag:
        seen_day: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
        for _idx, iso, tag, ctype, nc, gaps_s in candidates:
            dkey = (iso, nc)
            if any(max(abs(a - b) for a, b in zip(gaps_s, prev)) <= DUP_TOL_S for prev in seen_day[dkey]):
                stats["drop_dup"] += 1
                continue
            seen_day[dkey].append(gaps_s)
            raw_groups[(iso, tag, ctype, nc)].append([g * 1000.0 for g in gaps_s])
            stats["eligible_calls"] += 1
    else:
        by_day_nc: dict[tuple[str, int], list[tuple[int, str, list[float]]]] = defaultdict(list)
        for idx, iso, tag, _ctype, nc, gaps_s in candidates:
            by_day_nc[(iso, nc)].append((idx, tag, gaps_s))
        disputed: set[int] = set()
        for bucket in by_day_nc.values():
            nb = len(bucket)
            for i in range(nb):
                idx_i, tag_i, g_i = bucket[i]
                for j in range(i + 1, nb):
                    idx_j, tag_j, g_j = bucket[j]
                    if tag_i == tag_j:
                        continue
                    if max(abs(a - b) for a, b in zip(g_i, g_j)) <= DUP_TOL_S:
                        disputed.add(idx_i)
                        disputed.add(idx_j)
        seen_tag: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
        for idx, iso, tag, ctype, nc, gaps_s in candidates:
            if idx in disputed:
                stats["drop_cross_tag_both"] += 1
                continue
            tkey = (iso, tag, nc)
            if any(max(abs(a - b) for a, b in zip(gaps_s, prev)) <= DUP_TOL_S for prev in seen_tag[tkey]):
                stats["drop_within_tag_dup"] += 1
                continue
            seen_tag[tkey].append(gaps_s)
            raw_groups[(iso, tag, ctype, nc)].append([g * 1000.0 for g in gaps_s])
            stats["eligible_calls"] += 1

    groups = finalize_groups(raw_groups, stats, unit_key="tag")
    return groups, dict(stats)


def fit_power_law(preds: list[float], r2s: list[float]) -> tuple[float, float]:
    n = len(preds)
    log_u = [math.log(p / 200.0) for p in preds]
    mean_lu = sum(log_u) / n

    def nll_for_beta(beta: float) -> tuple[float, float]:
        two_b = 2.0 * beta
        s = sum(r2 * math.exp(-two_b * lu) for lu, r2 in zip(log_u, r2s))
        a2 = max(s / n, 1e-12)
        return 0.5 * (LOG_2PI + math.log(a2) + two_b * mean_lu + 1.0), math.sqrt(a2)

    best_b = 0.0
    best_v = float("inf")
    for i in range(-10, 41):
        b = i * 0.05
        v, _ = nll_for_beta(b)
        if v < best_v:
            best_v, best_b = v, b

    lo, hi = best_b - 0.05, best_b + 0.05
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = hi - gr * (hi - lo)
    d = lo + gr * (hi - lo)
    fc, _ = nll_for_beta(c)
    fd, _ = nll_for_beta(d)
    for _ in range(35):
        if fc < fd:
            hi, d, fd = d, c, fc
            c = hi - gr * (hi - lo)
            fc, _ = nll_for_beta(c)
        else:
            lo, c, fc = c, d, fd
            d = lo + gr * (hi - lo)
            fd, _ = nll_for_beta(d)
    beta = 0.5 * (lo + hi)
    _, a = nll_for_beta(beta)
    return a, beta


def pos_slope_uneven(groups: list[dict]) -> float | None:
    slopes: list[float] = []
    for g in groups:
        if g["is_even"]:
            continue
        xs = [math.log(v) for v in g["mean_gaps"]]
        ys = [math.log(max(v, 1e-6)) for v in g["pos_rms_ms"]]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        if sxx <= 1e-12:
            continue
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        slopes.append(sxy / sxx)
    return sum(slopes) / len(slopes) if slopes else None


def eval_subset(groups: list[dict]) -> dict | None:
    by_date: dict[str, list[dict]] = defaultdict(list)
    for g in groups:
        by_date[g["date"]].append(g)
    dates = sorted(by_date)
    nd = len(dates)
    if nd < 2:
        return None

    date_nlls: dict[str, tuple[float, float, float, int]] = {}
    betas: list[float] = []
    tot_ms = tot_pct = tot_fit = 0.0
    tot_gaps = 0

    for d_hold in dates:
        tr_p: list[float] = []
        tr_r2: list[float] = []
        for d, gs in by_date.items():
            if d == d_hold:
                continue
            for g in gs:
                tr_p.extend(g["preds"])
                tr_r2.extend(g["r2s"])
        n_tr = len(tr_p)
        sig_ms2 = max(sum(tr_r2) / n_tr, 1e-12)
        c_pct2 = max(sum(r2 / (p * p) for p, r2 in zip(tr_p, tr_r2)) / n_tr, 1e-12)
        a_fit, b_fit = fit_power_law(tr_p, tr_r2)
        betas.append(b_fit)

        d_ms = d_pct = d_fit = 0.0
        d_gaps = 0
        for g in by_date[d_hold]:
            for p, r2 in zip(g["preds"], g["r2s"]):
                d_ms += 0.5 * (LOG_2PI + math.log(sig_ms2) + r2 / sig_ms2)
                vp = c_pct2 * p * p
                d_pct += 0.5 * (LOG_2PI + math.log(vp) + r2 / vp)
                sf = a_fit * ((p / 200.0) ** b_fit)
                vf = max(sf * sf, 1e-12)
                d_fit += 0.5 * (LOG_2PI + math.log(vf) + r2 / vf)
                d_gaps += 1
        date_nlls[d_hold] = (d_ms, d_pct, d_fit, d_gaps)
        tot_ms += d_ms
        tot_pct += d_pct
        tot_fit += d_fit
        tot_gaps += d_gaps

    nll_ms = tot_ms / tot_gaps
    nll_pct = tot_pct / tot_gaps
    nll_fit = tot_fit / tot_gaps
    delta_nll = nll_pct - nll_ms

    eq_date_deltas = [(date_nlls[d][1] - date_nlls[d][0]) / date_nlls[d][3] for d in dates]
    eq_date_delta = sum(eq_date_deltas) / nd
    dates_fav_ms = sum(1 for x in eq_date_deltas if x > 0)

    ci95: list[float] | None
    underpowered = nd < 5
    if not underpowered:
        rng = random.Random(SEED)
        boot_d: list[float] = []
        for _ in range(BOOT_B):
            s_ms = s_pct = 0.0
            s_g = 0
            for _i in range(nd):
                dm, dp, _df, dg = date_nlls[dates[rng.randrange(nd)]]
                s_ms += dm
                s_pct += dp
                s_g += dg
            boot_d.append((s_pct - s_ms) / s_g)
        boot_d.sort()
        ci95 = [round(boot_d[int(0.025 * BOOT_B)], 5), round(boot_d[int(0.975 * BOOT_B)], 5)]
    else:
        ci95 = None

    pb = pos_slope_uneven(groups)
    return {
        "n_dates": nd,
        "n_groups": len(groups),
        "n_calls": sum(g["n"] for g in groups),
        "n_gaps": tot_gaps,
        "underpowered": underpowered,
        "nll_ms": round(nll_ms, 5),
        "nll_pct": round(nll_pct, 5),
        "nll_fit": round(nll_fit, 5),
        "delta_nll": round(delta_nll, 5),
        "ci95": ci95,
        "eq_date_delta_nll": round(eq_date_delta, 5),
        "dates_fav_ms": dates_fav_ms,
        "median_beta_fit": round(statistics.median(betas), 4),
        "median_rms_ms": round(statistics.median(g["rms_ms"] for g in groups), 2),
        "median_mad_ms": round(statistics.median(g["mad_ms"] for g in groups), 2),
        "pos_beta_uneven": round(pb, 4) if pb is not None else None,
    }


def decide_verdict(subsets: dict[str, dict | None]) -> str:
    s02_all = subsets.get("S02_NC4_ALL")
    s02_nonreg = subsets.get("S02_NC4_NON_REG")
    s19a_nc4 = subsets.get("S19A_FOCAL_NC4")
    if not s02_all or not s02_nonreg or s02_all["ci95"] is None or s02_nonreg["ci95"] is None:
        return "MIXED_OR_NULL"

    s19a_contradicts = (
        s19a_nc4 is not None
        and not s19a_nc4["underpowered"]
        and s19a_nc4["ci95"] is not None
        and s19a_nc4["delta_nll"] < -0.02
        and s19a_nc4["ci95"][1] < 0.0
    )

    if (
        s02_all["delta_nll"] > 0.02
        and s02_all["ci95"][0] > 0.0
        and s02_nonreg["delta_nll"] > 0.02
        and s02_nonreg["ci95"][0] > 0.0
        and s02_nonreg["median_beta_fit"] < T1843_NON_REG_BETA
        and not s19a_contradicts
    ):
        return "REPLICATES_FIXED_MS_4CLICK"

    if (
        s02_all["delta_nll"] < -0.02
        and s02_all["ci95"][1] < 0.0
        and s02_nonreg["delta_nll"] < -0.02
        and s02_nonreg["ci95"][1] < 0.0
    ):
        return "FIXED_PCT_4CLICK"

    return "MIXED_OR_NULL"


def main() -> int:
    ap = argparse.ArgumentParser(description="Score 4-click vs 5-10-click Weber-scaling audit on S02 and S19A.")
    ap.add_argument("--s02", type=Path, required=True)
    ap.add_argument("--s19a", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    s02_groups, s02_stats = load_s02_nc4(args.s02)
    s19a_groups, s19a_stats = load_s19a_focal(args.s19a, drop_both_cross_tag=False)
    s19a_db_groups, s19a_db_stats = load_s19a_focal(args.s19a, drop_both_cross_tag=True)

    subsets: dict[str, dict | None] = {
        "S02_NC4_ALL": eval_subset(s02_groups),
        "S02_NC4_NON_REG": eval_subset([g for g in s02_groups if g["clan"] != "REG"]),
    }
    for clan in CLANS:
        subsets[f"S02_NC4_{clan}"] = eval_subset([g for g in s02_groups if g["clan"] == clan])
    subsets["S02_NC4_EVEN"] = eval_subset([g for g in s02_groups if g["is_even"]])
    subsets["S02_NC4_UNEVEN"] = eval_subset([g for g in s02_groups if not g["is_even"]])
    subsets["S02_NC4_MIN8"] = eval_subset([g for g in s02_groups if g["n"] >= 8])

    subsets["S19A_FOCAL_NC4"] = eval_subset([g for g in s19a_groups if g["nc"] == 4])
    subsets["S19A_FOCAL_NC5_10"] = eval_subset([g for g in s19a_groups if g["nc"] >= 5])
    subsets["S19A_FOCAL_ALL_4_10"] = eval_subset(s19a_groups)

    subsets["S19A_FOCAL_NC4_DROPBOTH"] = eval_subset([g for g in s19a_db_groups if g["nc"] == 4])
    subsets["S19A_FOCAL_NC5_10_DROPBOTH"] = eval_subset([g for g in s19a_db_groups if g["nc"] >= 5])
    subsets["S19A_FOCAL_ALL_4_10_DROPBOTH"] = eval_subset(s19a_db_groups)

    verdict = decide_verdict(subsets)

    grid: dict[str, dict] = {}
    for name, rule in (("WITHOUT_COARSE_ROWS", is_coarse_row), ("WITHOUT_JUN1992_APR1993", in_coarse_months)):
        gs, st = load_s02_nc4(args.s02, exclude=rule)
        grid[name] = {
            "load_stats": st,
            "subsets": {
                "ALL": eval_subset(gs),
                "NON_REG": eval_subset([g for g in gs if g["clan"] != "REG"]),
                "UNEVEN": eval_subset([g for g in gs if not g["is_even"]]),
                "EVEN": eval_subset([g for g in gs if g["is_even"]]),
            },
        }

    out = {
        "plan_commit": PLAN_COMMIT,
        "verdict": verdict,
        "inputs": {
            "S02": {"sha256": S02_SHA},
            "S19A": {"sha256": S19A_SHA},
        },
        "load_stats": {
            "S02_NC4": s02_stats,
            "S19A_FOCAL": s19a_stats,
            "S19A_FOCAL_DROPBOTH": s19a_db_stats,
        },
        "subsets": subsets,
        "timing_grid_sensitivity": {"label": "added after scoring", **grid},
    }
    if args.out is not None:
        args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    print("load_stats S02_NC4:", s02_stats)
    print("load_stats S19A_FOCAL:", s19a_stats)
    print("load_stats S19A_FOCAL_DROPBOTH:", s19a_db_stats)
    for name, g in grid.items():
        print(f"timing grid (added after scoring) {name}:", g["load_stats"])
    shown = {**subsets, **{f"{n}/{k}": v for n, g in grid.items() for k, v in g["subsets"].items()}}
    for k, v in shown.items():
        if v is None:
            print(f"  {k:28s}: < 2 dates")
            continue
        ci_str = (
            f"[{v['ci95'][0]:+.5f}, {v['ci95'][1]:+.5f}]"
            if v["ci95"] is not None
            else "[underpowered <5 dates]"
        )
        print(
            f"  {k:28s} | dates={v['n_dates']:2d} grps={v['n_groups']:3d} calls={v['n_calls']:4d} | "
            f"delta_nll={v['delta_nll']:+.5f} CI95={ci_str} "
            f"eq_d={v['eq_date_delta_nll']:+.5f} ({v['dates_fav_ms']}/{v['n_dates']}) | "
            f"beta={v['median_beta_fit']:+.4f} rms={v['median_rms_ms']:.2f}ms mad={v['median_mad_ms']:.2f}ms "
            f"pos_beta={v['pos_beta_uneven']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
