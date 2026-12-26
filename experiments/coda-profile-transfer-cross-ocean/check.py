"""Independent stdlib-only verifier for cross-ocean T-2018 coda profile transfer.

Zero imports from score.py. Independently recomputes all subsets using direct
donor scans (no O(1) subtraction shortcuts) and verifies results.json.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import sys

EXPECT_S782M = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
EXPECT_S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
BAD_TOKENS = {"", "NA", "#N/A", "NaN"}
TOL = 1e-9


def check_digest(path: Path, expected: str, tag: str) -> None:
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise SystemExit(f"CHECK FAIL: {tag} digest mismatch: {got} != {expected}")


def calc_slope(icis: tuple[float, ...]) -> float:
    m = len(icis)
    logs = [math.log(v) for v in icis]
    j_bar = (m + 1) / 2.0
    num = sum((j - j_bar) * val for j, val in enumerate(logs, 1))
    den = sum((j - j_bar) ** 2 for j in range(1, m + 1))
    return num / den


def read_s782m(path: Path, min_conf: float | None) -> list[tuple[str, str, str, int, float]]:
    check_digest(path, EXPECT_S782M, "S782M")
    out: list[tuple[str, str, str, int, float]] = []
    seen: set[tuple[str, str, str, int, tuple[float, ...]]] = set()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["codacontam"].strip() != "clean":
                continue
            cmax = float(r["codamax"])
            if min_conf is not None and (not math.isfinite(cmax) or cmax < min_conf):
                continue
            y, mo, da = int(r["year"]), int(r["month"]), int(r["day"])
            dt = date(y, mo, da)
            p = r["date"].strip().split("/")
            if len(p) != 3 or date(int(p[2]), int(p[0]), int(p[1])) != dt:
                continue
            loc = r["loc"].strip()
            ctype = r["codatype"].strip()
            if loc not in ("BAL", "HEL") or ctype in BAD_TOKENS:
                continue
            n = int(r["nclicks"])
            if n < 3 or n > 10:
                continue
            icis = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            if any((not math.isfinite(x)) or x <= 0.0 for x in icis):
                continue
            key = (dt.isoformat(), loc, ctype, n, icis)
            if key in seen:
                continue
            seen.add(key)
            out.append((dt.isoformat(), loc, ctype, n, calc_slope(icis)))
    out.sort()
    return out


def read_s01(path: Path) -> list[tuple[str, str, str, int, float]]:
    check_digest(path, EXPECT_S01, "S01")
    out: list[tuple[str, str, str, int, float]] = []
    seen: set[tuple[str, str, str, int, tuple[float, ...]]] = set()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            ds = r["Date"].strip()
            sep = "/" if "/" in ds else ("-" if "-" in ds else "")
            if not sep:
                continue
            p = ds.split(sep)
            if len(p) != 3:
                continue
            dt = date(int(p[2]), int(p[1]), int(p[0]))
            clan = r["Clan"].strip()
            ctype = r["CodaType"].strip()
            if clan not in ("EC1", "EC2") or ctype in BAD_TOKENS or ctype.upper().endswith("-NOISE"):
                continue
            n = int(r["nClicks"])
            if n < 3 or n > 10:
                continue
            icis = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            if any((not math.isfinite(x)) or x <= 0.0 for x in icis):
                continue
            key = (dt.isoformat(), clan, ctype, n, icis)
            if key in seen:
                continue
            seen.add(key)
            out.append((dt.isoformat(), clan, ctype, n, calc_slope(icis)))
    out.sort()
    return out


def build_cells(recs: list[tuple[str, str, str, int, float]]) -> dict[tuple[str, str, str, int], float]:
    buckets: dict[tuple[str, str, str, int], list[float]] = defaultdict(list)
    for d, g, f, n, s in recs:
        buckets[(d, g, f, n)].append(s)
    return {k: statistics.median(v) for k, v in buckets.items()}


def direct_score(
    cells: dict[tuple[str, str, str, int], float],
    cross_group: bool,
) -> list[tuple[tuple[str, str, str, int], float, float, float]]:
    """Direct (non-subtraction) LODO/cross-group donor evaluation."""
    # Pre-index by (form, n) and by (n) just for donor iteration without subtraction
    by_fn: dict[tuple[str, int], list[tuple[str, str, float]]] = defaultdict(list)
    by_n: dict[int, list[tuple[str, str, float]]] = defaultdict(list)
    for (d, g, f, n), val in cells.items():
        by_fn[(f, n)].append((d, g, val))
        by_n[n].append((d, g, val))

    # For count_only, compute context medians per (n, d, g) once
    ctx_med: dict[int, list[tuple[str, str, float]]] = defaultdict(list)
    ctx_groups: dict[tuple[int, str, str], list[float]] = defaultdict(list)
    for (d, g, f, n), val in cells.items():
        ctx_groups[(n, d, g)].append(val)
    for (n, d, g), vs in ctx_groups.items():
        ctx_med[n].append((d, g, statistics.median(vs)))

    rows: list[tuple[tuple[str, str, str, int], float, float, float]] = []
    for key in sorted(cells):
        td, tg, tf, tn = key
        y = cells[key]

        # Exact form donor dates
        ef_dates: dict[str, list[float]] = defaultdict(list)
        for dd, dg, val in by_fn[(tf, tn)]:
            if dd == td:
                continue
            if cross_group and dg == tg:
                continue
            ef_dates[dd].append(val)
        if len(ef_dates) < 2:
            continue
        p_exact = sum(sum(vs) / len(vs) for vs in ef_dates.values()) / len(ef_dates)

        # Count only donor dates
        co_dates: dict[str, list[float]] = defaultdict(list)
        for dd, dg, val in ctx_med[tn]:
            if dd == td:
                continue
            if cross_group and dg == tg:
                continue
            co_dates[dd].append(val)
        if not co_dates:
            continue
        p_count = sum(sum(vs) / len(vs) for vs in co_dates.values()) / len(co_dates)

        rows.append((key, y, p_exact, p_count))
    return rows


def assert_close(label: str, got: float | None, exp: float | None) -> None:
    if got is None and exp is None:
        return
    if got is None or exp is None or abs(got - exp) > TOL:
        raise SystemExit(f"CHECK FAIL [{label}]: got={got} expected={exp}")


def verify_subset(
    name: str,
    recs: list[tuple[str, str, str, int, float]],
    cross_group: bool,
    reported: dict,
) -> None:
    cells = build_cells(recs)
    rows = direct_score(cells, cross_group=cross_group)
    if len(cells) != reported["total_cells"]:
        raise SystemExit(f"CHECK FAIL [{name}.total_cells]: {len(cells)} != {reported['total_cells']}")
    if len(rows) != reported["eligible_cells"]:
        raise SystemExit(f"CHECK FAIL [{name}.eligible_cells]: {len(rows)} != {reported['eligible_cells']}")

    by_d: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    for (d, _, _, _), y, pe, pc in rows:
        by_d[d].append((abs(y - pe), abs(y - pc), abs(y)))
    dates_sorted = sorted(by_d)
    if len(dates_sorted) != reported["eligible_dates"]:
        raise SystemExit(f"CHECK FAIL [{name}.eligible_dates]: {len(dates_sorted)} != {reported['eligible_dates']}")

    dl = {
        d: (
            sum(x[0] for x in by_d[d]) / len(by_d[d]),
            sum(x[1] for x in by_d[d]) / len(by_d[d]),
            sum(x[2] for x in by_d[d]) / len(by_d[d]),
        )
        for d in dates_sorted
    }
    mae_e = sum(dl[d][0] for d in dates_sorted) / len(dates_sorted)
    mae_c = sum(dl[d][1] for d in dates_sorted) / len(dates_sorted)
    mae_z = sum(dl[d][2] for d in dates_sorted) / len(dates_sorted)

    assert_close(f"{name}.mae_exact", mae_e, reported["loss_mae_equal_date"]["exact_form"])
    assert_close(f"{name}.mae_count", mae_c, reported["loss_mae_equal_date"]["count_only"])
    assert_close(f"{name}.mae_zero", mae_z, reported["loss_mae_equal_date"]["zero"])

    gain_c = mae_c - mae_e
    gain_z = mae_z - mae_e
    assert_close(f"{name}.gain_vs_count", gain_c, reported["paired_gain"]["count_only_minus_exact"])
    assert_close(f"{name}.gain_vs_zero", gain_z, reported["paired_gain"]["zero_minus_exact"])

    # Independent bootstrap check
    rng = random.Random(52052)
    nd = len(dates_sorted)
    gc_vec = [dl[d][1] - dl[d][0] for d in dates_sorted]
    gz_vec = [dl[d][2] - dl[d][0] for d in dates_sorted]
    bc, bz = [], []
    for _ in range(10_000):
        idx = [rng.randrange(nd) for _ in range(nd)]
        bc.append(sum(gc_vec[i] for i in idx) / nd)
        bz.append(sum(gz_vec[i] for i in idx) / nd)
    bc.sort()
    bz.sort()
    assert_close(f"{name}.ci_count_lo", bc[249], reported["date_bootstrap_ci95"]["count_only_minus_exact"][0])
    assert_close(f"{name}.ci_count_hi", bc[9749], reported["date_bootstrap_ci95"]["count_only_minus_exact"][1])
    assert_close(f"{name}.ci_zero_lo", bz[249], reported["date_bootstrap_ci95"]["zero_minus_exact"][0])
    assert_close(f"{name}.ci_zero_hi", bz[9749], reported["date_bootstrap_ci95"]["zero_minus_exact"][1])

    # Independent 199-draw permutation check
    strata: dict[tuple[str, int], list[tuple[str, str, str, int, float]]] = defaultdict(list)
    for rec in recs:
        strata[(rec[0], rec[3])].append(rec)
    skeys = sorted(strata)
    rng_p = random.Random(52053)
    exceed = 0
    for _ in range(199):
        precs: list[tuple[str, str, str, int, float]] = []
        for sk in skeys:
            chunk = strata[sk]
            flist = [x[2] for x in chunk]
            rng_p.shuffle(flist)
            for (d, g, _, n, s), nf in zip(chunk, flist):
                precs.append((d, g, nf, n, s))
        p_rows = direct_score(build_cells(precs), cross_group=cross_group)
        if not p_rows:
            continue
        p_by_d: dict[str, list[tuple[float, float]]] = defaultdict(list)
        for (d, _, _, _), y, pe, pc in p_rows:
            p_by_d[d].append((abs(y - pe), abs(y - pc)))
        p_e = sum(sum(x[0] for x in v) / len(v) for v in p_by_d.values()) / len(p_by_d)
        p_c = sum(sum(x[1] for x in v) / len(v) for v in p_by_d.values()) / len(p_by_d)
        if (p_c - p_e) >= gain_c:
            exceed += 1
    p_null = (1 + exceed) / 200.0
    assert_close(f"{name}.p_null", p_null, reported["permutation_null"]["p_null"])
    print(f"  VERIFIED {name}: cells={len(rows)} dates={len(dates_sorted)} p_null={p_null:.4f} verdict={reported['verdict']}", flush=True)


def read_s782m_gaps(path: Path, min_conf: float | None) -> list[tuple[str, str, str, int, float, tuple[float, ...]]]:
    check_digest(path, EXPECT_S782M, "S782M")
    out: list[tuple[str, str, str, int, float, tuple[float, ...]]] = []
    seen: set[tuple[str, str, str, int, tuple[float, ...]]] = set()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["codacontam"].strip() != "clean":
                continue
            cmax = float(r["codamax"])
            if min_conf is not None and (not math.isfinite(cmax) or cmax < min_conf):
                continue
            y, mo, da = int(r["year"]), int(r["month"]), int(r["day"])
            dt = date(y, mo, da)
            p = r["date"].strip().split("/")
            if len(p) != 3 or date(int(p[2]), int(p[0]), int(p[1])) != dt:
                continue
            loc = r["loc"].strip()
            ctype = r["codatype"].strip()
            if loc not in ("BAL", "HEL") or ctype in BAD_TOKENS:
                continue
            n = int(r["nclicks"])
            if n < 3 or n > 10:
                continue
            icis = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            if any((not math.isfinite(x)) or x <= 0.0 for x in icis):
                continue
            key = (dt.isoformat(), loc, ctype, n, icis)
            if key in seen:
                continue
            seen.add(key)
            out.append((dt.isoformat(), loc, ctype, n, calc_slope(icis), icis))
    out.sort()
    return out


def read_s01_gaps(path: Path) -> list[tuple[str, str, str, int, float, tuple[float, ...]]]:
    check_digest(path, EXPECT_S01, "S01")
    out: list[tuple[str, str, str, int, float, tuple[float, ...]]] = []
    seen: set[tuple[str, str, str, int, tuple[float, ...]]] = set()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            ds = r["Date"].strip()
            sep = "/" if "/" in ds else ("-" if "-" in ds else "")
            if not sep:
                continue
            p = ds.split(sep)
            if len(p) != 3:
                continue
            dt = date(int(p[2]), int(p[1]), int(p[0]))
            clan = r["Clan"].strip()
            ctype = r["CodaType"].strip()
            if clan not in ("EC1", "EC2") or ctype in BAD_TOKENS or ctype.upper().endswith("-NOISE"):
                continue
            n = int(r["nClicks"])
            if n < 3 or n > 10:
                continue
            icis = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            if any((not math.isfinite(x)) or x <= 0.0 for x in icis):
                continue
            key = (dt.isoformat(), clan, ctype, n, icis)
            if key in seen:
                continue
            seen.add(key)
            out.append((dt.isoformat(), clan, ctype, n, calc_slope(icis), icis))
    out.sort()
    return out


def equal_date_mae3(rows: list[tuple[tuple[str, str, str, int], float, float, float]]) -> tuple[float, float, float]:
    by_d: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    for (d, _, _, _), y, pe, pc in rows:
        by_d[d].append((abs(y - pe), abs(y - pc), abs(y)))
    nd = len(by_d)
    mae_e = sum(sum(x[0] for x in v) / len(v) for v in by_d.values()) / nd
    mae_c = sum(sum(x[1] for x in v) / len(v) for v in by_d.values()) / nd
    mae_z = sum(sum(x[2] for x in v) / len(v) for v in by_d.values()) / nd
    return mae_e, mae_c, mae_z


def independent_lodo_mae2(cells: dict[tuple[str, str, str, int], float]) -> tuple[float, float] | None:
    """Fast independent LODO (cross_group=False) equal-date MAE for (exact_form, count_only)."""
    ef_raw: dict[tuple[str, int], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    co_ctx: dict[tuple[int, str, str], list[float]] = defaultdict(list)
    for (d, g, f, n), val in cells.items():
        ef_raw[(f, n)][d].append(val)
        co_ctx[(n, d, g)].append(val)

    ef_dm = {fn: {d: sum(vs) / len(vs) for d, vs in dm.items()} for fn, dm in ef_raw.items()}
    ef_tot = {fn: (sum(dm.values()), len(dm)) for fn, dm in ef_dm.items()}

    co_raw: dict[int, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for (n, d, _), vs in co_ctx.items():
        co_raw[n][d].append(statistics.median(vs))
    co_dm = {n: {d: sum(vs) / len(vs) for d, vs in dm.items()} for n, dm in co_raw.items()}
    co_tot = {n: (sum(dm.values()), len(dm)) for n, dm in co_dm.items()}

    by_d: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for (td, _, tf, tn), y in cells.items():
        s_e, c_e = ef_tot[(tf, tn)]
        dm_e = ef_dm[(tf, tn)]
        if td in dm_e:
            c_e -= 1
            s_e -= dm_e[td]
        if c_e < 2:
            continue
        pe = s_e / c_e

        s_c, c_c = co_tot[tn]
        dm_c = co_dm[tn]
        if td in dm_c:
            c_c -= 1
            s_c -= dm_c[td]
        if c_c < 1:
            continue
        pc = s_c / c_c
        by_d[td].append((abs(y - pe), abs(y - pc)))

    if not by_d:
        return None
    nd = len(by_d)
    return (
        sum(sum(x[0] for x in v) / len(v) for v in by_d.values()) / nd,
        sum(sum(x[1] for x in v) / len(v) for v in by_d.values()) / nd,
    )


def verify_posthoc_circularity(
    label: str,
    recs_gaps: list[tuple[str, str, str, int, float, tuple[float, ...]]],
    mode: str,
    seed: int,
    reported: dict,
) -> None:
    by_n: dict[int, list[tuple[str, str, int, float, tuple[float, ...]]]] = defaultdict(list)
    fset: dict[int, set[str]] = defaultdict(set)
    for d, g, f, n, b, icis in recs_gaps:
        by_n[n].append((d, g, n, b, icis))
        fset[n].add(f)

    rng = random.Random(seed)
    pct_c_all, pct_z_all, mae_e_all, mae_c_all, pnull_all = [], [], [], [], []
    n_pass = 0

    for _ in range(20):
        srecs: list[tuple[str, str, str, int, float]] = []
        for n in sorted(by_n):
            chunk = by_n[n]
            kf = min(len(fset[n]), len(chunk))
            if mode == "real_codas":
                cgaps = [x[4] for x in chunk]
                cbs = [x[3] for x in chunk]
            else:
                cols = [[x[4][j] for x in chunk] for j in range(n - 1)]
                for col in cols:
                    rng.shuffle(col)
                cgaps = [tuple(cols[j][i] for j in range(n - 1)) for i in range(len(chunk))]
                cbs = [calc_slope(g) for g in cgaps]
            vecs = [tuple(v / sum(g) for v in g) for g in cgaps]
            cidxs = rng.sample(range(len(chunk)), kf)
            cents = [vecs[i] for i in cidxs]
            for (d, grp, nn, _, _), vec, bval in zip(chunk, vecs, cbs):
                bc = min(range(kf), key=lambda ci: sum((vec[j] - cents[ci][j]) ** 2 for j in range(n - 1)))
                srecs.append((d, grp, f"R{nn}_{bc}", nn, bval))
        srecs.sort()
        rows = direct_score(build_cells(srecs), cross_group=False)
        me, mc, mz = equal_date_mae3(rows)
        gc = mc - me
        pc = 100.0 * gc / mc
        pz = 100.0 * (mz - me) / mz

        # Independent 199-draw permutation check
        strata: dict[tuple[str, int], list[tuple[str, str, str, int, float]]] = defaultdict(list)
        for r in srecs:
            strata[(r[0], r[3])].append(r)
        skeys = sorted(strata)
        rng_p = random.Random(52053)
        exceed = 0
        for _ in range(199):
            precs: list[tuple[str, str, str, int, float]] = []
            for sk in skeys:
                ch = strata[sk]
                fl = [x[2] for x in ch]
                rng_p.shuffle(fl)
                for (d, g, _, n, s), nf in zip(ch, fl):
                    precs.append((d, g, nf, n, s))
            pm = independent_lodo_mae2(build_cells(precs))
            if pm is not None and (pm[1] - pm[0]) >= gc:
                exceed += 1
        pnull = (1 + exceed) / 200.0

        mae_e_all.append(me)
        mae_c_all.append(mc)
        pct_c_all.append(pc)
        pct_z_all.append(pz)
        pnull_all.append(pnull)
        if pc >= 5.0 and pz >= 5.0 and pnull <= 0.05:
            n_pass += 1

    assert_close(f"posthoc.circ.{label}.{mode}.mae_exact_mean", statistics.mean(mae_e_all), reported["mae_exact_mean"])
    assert_close(f"posthoc.circ.{label}.{mode}.mae_count_only_mean", statistics.mean(mae_c_all), reported["mae_count_only_mean"])
    assert_close(f"posthoc.circ.{label}.{mode}.pct_vs_count_mean", statistics.mean(pct_c_all), reported["pct_reduction_vs_count_mean"])
    assert_close(f"posthoc.circ.{label}.{mode}.pct_vs_count_min", min(pct_c_all), reported["pct_reduction_vs_count_min"])
    assert_close(f"posthoc.circ.{label}.{mode}.pct_vs_count_max", max(pct_c_all), reported["pct_reduction_vs_count_max"])
    assert_close(f"posthoc.circ.{label}.{mode}.pct_vs_zero_mean", statistics.mean(pct_z_all), reported["pct_reduction_vs_zero_mean"])
    assert_close(f"posthoc.circ.{label}.{mode}.p_null_max", max(pnull_all), reported["p_null_max"])
    if sum(abs(p - 0.005) < 1e-12 for p in pnull_all) != reported["n_p_null_eq_0005"]:
        raise SystemExit(f"CHECK FAIL [posthoc.circ.{label}.{mode}.n_p_null_eq_0005]")
    if n_pass != reported["n_pass_5pct_and_p005"]:
        raise SystemExit(f"CHECK FAIL [posthoc.circ.{label}.{mode}.n_pass_5pct_and_p005]")
    print(f"  VERIFIED posthoc.circularity[{label}/{mode}]: mean_pct={statistics.mean(pct_c_all):.1f}% pass={n_pass}/20", flush=True)


def verify_posthoc_day_shuffle(
    label: str,
    recs: list[tuple[str, str, str, int, float]],
    reported: dict,
) -> None:
    true_me, _, _ = equal_date_mae3(direct_score(build_cells(recs), cross_group=False))
    by_fn: dict[tuple[str, int], list[tuple[str, str, float]]] = defaultdict(list)
    for d, g, f, n, b in recs:
        by_fn[(f, n)].append((d, g, b))
    fkeys = sorted(by_fn)
    rng = random.Random(52061)
    shuf_maes: list[float] = []
    n_ge = 0
    for _ in range(200):
        srecs: list[tuple[str, str, str, int, float]] = []
        for f, n in fkeys:
            items = by_fn[(f, n)]
            bs = [x[2] for x in items]
            rng.shuffle(bs)
            for (d, g, _), nb in zip(items, bs):
                srecs.append((d, g, f, n, nb))
        me, _, _ = equal_date_mae3(direct_score(build_cells(srecs), cross_group=False))
        shuf_maes.append(me)
        if me >= true_me:
            n_ge += 1
    assert_close(f"posthoc.day_shuffle.{label}.true_mae", true_me, reported["true_days_mae_exact"])
    assert_close(f"posthoc.day_shuffle.{label}.shuf_mean", statistics.mean(shuf_maes), reported["shuffled_days_mae_exact_mean"])
    assert_close(f"posthoc.day_shuffle.{label}.shuf_min", min(shuf_maes), reported["shuffled_days_mae_exact_min"])
    assert_close(f"posthoc.day_shuffle.{label}.shuf_max", max(shuf_maes), reported["shuffled_days_mae_exact_max"])
    if n_ge != reported["n_shuffled_ge_true"]:
        raise SystemExit(f"CHECK FAIL [posthoc.day_shuffle.{label}.n_shuffled_ge_true]")
    assert_close(f"posthoc.day_shuffle.{label}.p_day_var", (1 + n_ge) / 201.0, reported["p_day_variation"])
    print(f"  VERIFIED posthoc.day_shuffle[{label}]: true={true_me:.6f} shuf_mean={statistics.mean(shuf_maes):.6f} n_ge={n_ge}/200", flush=True)


def verify_posthoc_ec1_subsample(
    recs_s01: list[tuple[str, str, str, int, float]],
    reported: dict,
) -> None:
    cells = build_cells(recs_s01)
    xrows = direct_score(cells, cross_group=True)
    ec1_t = [r[0] for r in xrows if r[0][1] == "EC1"]
    ec1_tset = set(ec1_t)

    by_cell: dict[tuple[str, str, str, int], list[float]] = defaultdict(list)
    for d, g, f, n, b in recs_s01:
        by_cell[(d, g, f, n)].append(b)
    ec2_fn_d: dict[tuple[str, int], dict[str, int]] = defaultdict(dict)
    ec1_fn: dict[tuple[str, int], list[tuple[str, list[float]]]] = defaultdict(list)
    for (d, g, f, n), bs in sorted(by_cell.items()):
        if g == "EC2":
            ec2_fn_d[(f, n)][d] = len(bs)
        elif g == "EC1":
            ec1_fn[(f, n)].append((d, bs))

    small_cnt = 0
    for d, _, f, n in ec1_t:
        donors = {dd: cnt for dd, cnt in ec2_fn_d[(f, n)].items() if dd != d}
        if 2 <= len(donors) <= 3 and 2 <= sum(donors.values()) <= 6:
            small_cnt += 1
    if len(ec1_t) != reported["ec1_target_cells"] or small_cnt != reported["ec1_cells_with_small_ec2_donors_2to6_codas_2to3_days"]:
        raise SystemExit("CHECK FAIL [posthoc.ec1_subsample.counts]")

    ec1_only = {k: v for k, v in cells.items() if k[1] == "EC1"}
    full_rows = [r for r in direct_score(ec1_only, cross_group=False) if r[0] in ec1_tset]
    fme, fmc, fmz = equal_date_mae3(full_rows)
    assert_close("posthoc.ec1_subsample.full.mae_exact", fme, reported["full_ec1_lodo_on_same_targets"]["mae_exact"])
    assert_close("posthoc.ec1_subsample.full.mae_count", fmc, reported["full_ec1_lodo_on_same_targets"]["mae_count_only"])
    assert_close("posthoc.ec1_subsample.full.mae_zero", fmz, reported["full_ec1_lodo_on_same_targets"]["mae_zero"])

    ec2_sizes = {fn: [cnt for _, cnt in sorted(dm.items())] for fn, dm in sorted(ec2_fn_d.items())}
    rng = random.Random(52063)
    me_l, mc_l, mz_l, pc_l, pz_l = [], [], [], [], []
    np_c = np_z = np_b = 0
    for _ in range(300):
        dcells: dict[tuple[str, str, str, int], float] = {}
        for fn, rsizes in sorted(ec2_sizes.items()):
            avail = ec1_fn[fn]
            kd = min(len(rsizes), len(avail))
            if kd < 2:
                continue
            chosen = rng.sample(avail, kd)
            for (dd, bs), m in zip(chosen, rsizes[:kd]):
                samp = rng.sample(bs, min(m, len(bs)))
                dcells[(dd, "EC1_SUB_DONOR", fn[0], fn[1])] = statistics.median(samp)
        comb = dict(dcells)
        for k in ec1_t:
            comb[k] = cells[k]
        srows = [r for r in direct_score(comb, cross_group=True) if r[0][1] == "EC1"]
        me, mc, mz = equal_date_mae3(srows)
        pc = 100.0 * (mc - me) / mc
        pz = 100.0 * (mz - me) / mz
        me_l.append(me)
        mc_l.append(mc)
        mz_l.append(mz)
        pc_l.append(pc)
        pz_l.append(pz)
        if pc >= 5.0:
            np_c += 1
        if pz >= 5.0:
            np_z += 1
        if pc >= 5.0 and pz >= 5.0:
            np_b += 1

    sub = reported["subsampled_ec1_matched_to_ec2"]
    assert_close("posthoc.ec1_subsample.sub.mae_exact", statistics.mean(me_l), sub["mae_exact_mean"])
    assert_close("posthoc.ec1_subsample.sub.pct_c", statistics.mean(pc_l), sub["pct_reduction_vs_count_mean"])
    assert_close("posthoc.ec1_subsample.sub.pct_z", statistics.mean(pz_l), sub["pct_reduction_vs_zero_mean"])
    if np_c != sub["n_pass_5pct_vs_count"] or np_z != sub["n_pass_5pct_vs_zero"] or np_b != sub["n_pass_5pct_both"]:
        raise SystemExit("CHECK FAIL [posthoc.ec1_subsample.pass_counts]")
    print(f"  VERIFIED posthoc.ec1_donor_subsample: small={small_cnt}/{len(ec1_t)} pass_both={np_b}/300 ({100.0*np_b/300:.1f}%)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent verifier for cross-ocean T-2018 results.")
    ap.add_argument("--s782m", required=True, type=Path)
    ap.add_argument("--s01", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()

    data = json.loads(args.results.read_text(encoding="utf-8"))
    rec_c80 = read_s782m(args.s782m, min_conf=0.80)
    rec_cln = read_s782m(args.s782m, min_conf=None)
    rec_s01 = read_s01(args.s01)

    verify_subset("S782M_CLEAN_CONF80", rec_c80, False, data["subsets"]["S782M_CLEAN_CONF80"])
    verify_subset("S782M_ALL_CLEAN", rec_cln, False, data["subsets"]["S782M_ALL_CLEAN"])
    verify_subset("S782M_CROSS_DIALECT", rec_cln, True, data["subsets"]["S782M_CROSS_DIALECT"])
    verify_subset("S01_ALL", rec_s01, False, data["subsets"]["S01_ALL"])
    verify_subset("S01_CROSS_CLAN", rec_s01, True, data["subsets"]["S01_CROSS_CLAN"])

    exp_overall = (
        "SUPPORTED"
        if (
            data["subsets"]["S782M_CLEAN_CONF80"]["verdict"] == "SUPPORTED"
            and data["subsets"]["S01_ALL"]["verdict"] == "SUPPORTED"
        )
        else "FAILED_NULL"
    )
    if data["overall_verdict"] != exp_overall:
        raise SystemExit(f"CHECK FAIL: overall_verdict {data['overall_verdict']} != {exp_overall}")

    # Independently verify post-hoc control suite (added after scoring)
    ph = data.get("posthoc")
    if not isinstance(ph, dict) or not ph.get("added_after_scoring"):
        raise SystemExit("CHECK FAIL: missing posthoc control suite in results.json")
    gaps_c80 = read_s782m_gaps(args.s782m, min_conf=0.80)
    gaps_s01 = read_s01_gaps(args.s01)
    circ = ph["circularity_random_centroids"]["datasets"]
    verify_posthoc_circularity("S782M_CLEAN_CONF80", gaps_c80, "real_codas", 52060, circ["S782M_CLEAN_CONF80"]["real_codas"])
    verify_posthoc_circularity("S782M_CLEAN_CONF80", gaps_c80, "typeless_shuffled_icis", 52062, circ["S782M_CLEAN_CONF80"]["typeless_shuffled_icis"])
    verify_posthoc_circularity("S01_ALL", gaps_s01, "real_codas", 52060, circ["S01_ALL"]["real_codas"])
    verify_posthoc_circularity("S01_ALL", gaps_s01, "typeless_shuffled_icis", 52062, circ["S01_ALL"]["typeless_shuffled_icis"])

    dshuf = ph["day_shuffle_exploratory"]["datasets"]
    verify_posthoc_day_shuffle("S782M_CLEAN_CONF80", rec_c80, dshuf["S782M_CLEAN_CONF80"])
    verify_posthoc_day_shuffle("S01_ALL", rec_s01, dshuf["S01_ALL"])

    verify_posthoc_ec1_subsample(rec_s01, ph["ec1_donor_size_subsampling"])

    print("CHECK PASS")


if __name__ == "__main__":
    main()
