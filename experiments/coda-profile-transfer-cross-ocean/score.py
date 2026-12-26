"""Pre-registered cross-ocean replication and permutation-null audit of T-2018.

Standard library only (Python 3.11+).
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
import json
from math import isfinite, log
from pathlib import Path
from random import Random
from statistics import mean, median
from typing import Any

SHA_S782M = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
SHA_S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
MISSING = frozenset({"", "NA", "#N/A", "NaN"})
BOOTSTRAP_DRAWS = 10_000
BOOTSTRAP_SEED = 52052
PERM_DRAWS = 199
PERM_SEED = 52053
MIN_DONOR_DATES = 2
MIN_CELLS = 50
MIN_DATES = 10
MIN_REL_REDUCTION_PCT = 5.0
MAX_P_NULL = 0.05

# Post-hoc control suite constants (added after scoring)
POSTHOC_CIRC_TRIALS = 20
POSTHOC_CIRC_REAL_SEED = 52060
POSTHOC_CIRC_TYPELESS_SEED = 52062
POSTHOC_DAY_SHUFFLE_DRAWS = 200
POSTHOC_DAY_SHUFFLE_SEED = 52061
POSTHOC_EC1_SUBSAMPLE_DRAWS = 300
POSTHOC_EC1_SUBSAMPLE_SEED = 52063


def verify_sha256(path: Path, expected: str, label: str) -> None:
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise SystemExit(f"Unexpected {label} SHA-256: got {digest}, expected {expected}")


def log_ici_slope(gaps: tuple[float, ...]) -> float:
    x = [log(v) for v in gaps]
    m = len(x)
    xm = (m + 1) / 2.0
    ym = sum(x) / m
    num = sum((j - xm) * (v - ym) for j, v in enumerate(x, 1))
    den = sum((j - xm) ** 2 for j in range(1, m + 1))
    return num / den


def parse_s782m_date(row: dict[str, str]) -> str | None:
    try:
        y = int(row["year"])
        m = int(row["month"])
        d = int(row["day"])
        dt = date(y, m, d)
        parts = row["date"].strip().split("/")
        if len(parts) != 3:
            return None
        dt2 = date(int(parts[2]), int(parts[0]), int(parts[1]))
        if dt2 != dt:
            return None
        return dt.isoformat()
    except (ValueError, TypeError, KeyError):
        return None


def parse_s01_date(raw: str) -> str | None:
    s = raw.strip()
    sep = "/" if "/" in s else ("-" if "-" in s else None)
    if not sep:
        return None
    parts = s.split(sep)
    if len(parts) != 3:
        return None
    try:
        d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
        return date(y, m, d).isoformat()
    except ValueError:
        return None


def load_s782m(path: Path, conf80: bool) -> tuple[list[tuple[str, str, str, int, float]], dict[str, int]]:
    verify_sha256(path, SHA_S782M, "S782M")
    counts: Counter[str] = Counter()
    seen: set[tuple[str, str, str, int, tuple[float, ...]]] = set()
    records: list[tuple[str, str, str, int, float]] = []

    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            counts["rows"] += 1
            if row.get("codacontam", "").strip() != "clean":
                counts["excluded_contam"] += 1
                continue
            try:
                codamax = float(row["codamax"])
            except (ValueError, TypeError, KeyError):
                counts["bad_codamax"] += 1
                continue
            if conf80 and (not isfinite(codamax) or codamax < 0.80):
                counts["excluded_conf80"] += 1
                continue
            iso_date = parse_s782m_date(row)
            if iso_date is None:
                counts["bad_date"] += 1
                continue
            loc = row.get("loc", "").strip()
            form = row.get("codatype", "").strip()
            if loc not in {"BAL", "HEL"} or form in MISSING:
                counts["missing_context"] += 1
                continue
            try:
                n = int(row["nclicks"])
            except (ValueError, TypeError, KeyError):
                counts["bad_count"] += 1
                continue
            if not 3 <= n <= 10:
                counts["out_of_range_count"] += 1
                continue
            try:
                gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, n))
            except (ValueError, KeyError):
                counts["bad_intervals"] += 1
                continue
            if len(gaps) != n - 1 or any((not isfinite(v)) or v <= 0.0 for v in gaps):
                counts["bad_intervals"] += 1
                continue
            dedup_key = (iso_date, loc, form, n, gaps)
            if dedup_key in seen:
                counts["collapsed_repeat"] += 1
                continue
            seen.add(dedup_key)
            records.append((iso_date, loc, form, n, log_ici_slope(gaps)))
            counts["valid_vectors"] += 1

    records.sort()
    return records, dict(counts)


def load_s01(path: Path) -> tuple[list[tuple[str, str, str, int, float]], dict[str, int]]:
    verify_sha256(path, SHA_S01, "S01")
    counts: Counter[str] = Counter()
    seen: set[tuple[str, str, str, int, tuple[float, ...]]] = set()
    records: list[tuple[str, str, str, int, float]] = []

    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            counts["rows"] += 1
            iso_date = parse_s01_date(row.get("Date", ""))
            if iso_date is None:
                counts["bad_date"] += 1
                continue
            clan = row.get("Clan", "").strip()
            form = row.get("CodaType", "").strip()
            if clan not in {"EC1", "EC2"} or form in MISSING:
                counts["missing_context"] += 1
                continue
            if form.upper().endswith("-NOISE"):
                counts["excluded_noise"] += 1
                continue
            try:
                n = int(row["nClicks"])
            except (ValueError, TypeError, KeyError):
                counts["bad_count"] += 1
                continue
            if not 3 <= n <= 10:
                counts["out_of_range_count"] += 1
                continue
            try:
                gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, n))
            except (ValueError, KeyError):
                counts["bad_intervals"] += 1
                continue
            if len(gaps) != n - 1 or any((not isfinite(v)) or v <= 0.0 for v in gaps):
                counts["bad_intervals"] += 1
                continue
            dedup_key = (iso_date, clan, form, n, gaps)
            if dedup_key in seen:
                counts["collapsed_repeat"] += 1
                continue
            seen.add(dedup_key)
            records.append((iso_date, clan, form, n, log_ici_slope(gaps)))
            counts["valid_vectors"] += 1

    records.sort()
    return records, dict(counts)


def aggregate_cells(
    records: list[tuple[str, str, str, int, float]],
) -> dict[tuple[str, str, str, int], float]:
    grouped: dict[tuple[str, str, str, int], list[float]] = defaultdict(list)
    for d, g, form, n, b in records:
        grouped[(d, g, form, n)].append(b)
    return {k: median(v) for k, v in grouped.items()}


def score_cells_fast(
    cells: dict[tuple[str, str, str, int], float],
    cross_group: bool,
) -> list[tuple[tuple[str, str, str, int], float, float, float]]:
    """Return list of (cell_key, y, p_exact, p_count) for all eligible target cells."""
    all_groups = sorted({g for (_, g, _, _) in cells})

    # Precompute exact_form and count_only date-level donor summaries.
    # For cross_group=False, donor pool is all groups (keyed by None).
    # For cross_group=True, donor pool for target_group excludes target_group.
    pool_keys: list[str | None] = all_groups if cross_group else [None]

    exact_date_vals: dict[str | None, dict[tuple[str, int], dict[str, float]]] = {}
    exact_totals: dict[str | None, dict[tuple[str, int], tuple[float, int]]] = {}
    count_date_vals: dict[str | None, dict[int, dict[str, float]]] = {}
    count_totals: dict[str | None, dict[int, tuple[float, int]]] = {}

    for pk in pool_keys:
        # Exact form: per (form, n) -> date -> list of group cell medians
        ef_by_fn_date: dict[tuple[str, int], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
        # Count only: per (n, date, group) -> list of form cell medians
        co_by_ndg: dict[tuple[int, str, str], list[float]] = defaultdict(list)

        for (d, g, form, n), val in cells.items():
            if pk is not None and g == pk:
                continue
            ef_by_fn_date[(form, n)][d].append(val)
            co_by_ndg[(n, d, g)].append(val)

        ef_dv: dict[tuple[str, int], dict[str, float]] = {}
        ef_tot: dict[tuple[str, int], tuple[float, int]] = {}
        for fn, dmap in ef_by_fn_date.items():
            dmeans = {d: sum(vs) / len(vs) for d, vs in dmap.items()}
            ef_dv[fn] = dmeans
            ef_tot[fn] = (sum(dmeans.values()), len(dmeans))
        exact_date_vals[pk] = ef_dv
        exact_totals[pk] = ef_tot

        co_by_nd: dict[int, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
        for (n, d, g), vs in co_by_ndg.items():
            co_by_nd[n][d].append(median(vs))

        co_dv: dict[int, dict[str, float]] = {}
        co_tot: dict[int, tuple[float, int]] = {}
        for n, dmap in co_by_nd.items():
            dmeans = {d: sum(vs) / len(vs) for d, vs in dmap.items()}
            co_dv[n] = dmeans
            co_tot[n] = (sum(dmeans.values()), len(dmeans))
        count_date_vals[pk] = co_dv
        count_totals[pk] = co_tot

    scored: list[tuple[tuple[str, str, str, int], float, float, float]] = []
    for key in sorted(cells):
        d, g, form, n = key
        y = cells[key]
        pk = g if cross_group else None

        ef_tot = exact_totals[pk].get((form, n))
        if ef_tot is None:
            continue
        tot_s, tot_c = ef_tot
        ef_dv = exact_date_vals[pk][(form, n)]
        if d in ef_dv:
            donor_c = tot_c - 1
            donor_s = tot_s - ef_dv[d]
        else:
            donor_c = tot_c
            donor_s = tot_s
        if donor_c < MIN_DONOR_DATES:
            continue
        p_exact = donor_s / donor_c

        co_tot = count_totals[pk].get(n)
        if co_tot is None:
            continue
        c_tot_s, c_tot_c = co_tot
        co_dv = count_date_vals[pk][n]
        if d in co_dv:
            c_donor_c = c_tot_c - 1
            c_donor_s = c_tot_s - co_dv[d]
        else:
            c_donor_c = c_tot_c
            c_donor_s = c_tot_s
        if c_donor_c < 1:
            continue
        p_count = c_donor_s / c_donor_c

        scored.append((key, y, p_exact, p_count))

    return scored


def equal_date_losses(
    scored: list[tuple[tuple[str, str, str, int], float, float, float]],
) -> tuple[dict[str, tuple[float, float, float]], list[float | None]]:
    by_date: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    for (d, _, _, _), y, pe, pc in scored:
        by_date[d].append((abs(y - pe), abs(y - pc), abs(y)))
    date_loss: dict[str, tuple[float, float, float]] = {}
    for d in sorted(by_date):
        vals = by_date[d]
        k = len(vals)
        date_loss[d] = (
            sum(v[0] for v in vals) / k,
            sum(v[1] for v in vals) / k,
            sum(v[2] for v in vals) / k,
        )
    if not date_loss:
        return date_loss, [None, None, None]
    nd = len(date_loss)
    overall = [
        sum(v[i] for v in date_loss.values()) / nd for i in range(3)
    ]
    return date_loss, overall


def run_subset(
    name: str,
    records: list[tuple[str, str, str, int, float]],
    load_counts: dict[str, int],
    cross_group: bool,
) -> dict[str, Any]:
    cells = aggregate_cells(records)
    scored = score_cells_fast(cells, cross_group=cross_group)
    date_loss, overall = equal_date_losses(scored)
    dates_sorted = sorted(date_loss)
    years_sorted = sorted({d[:4] for d in dates_sorted})
    groups_sorted = sorted({k[1] for k, *_ in scored})

    mae_exact, mae_count, mae_zero = overall
    gain_vs_count = (mae_count - mae_exact) if (mae_exact is not None and mae_count is not None) else None
    gain_vs_zero = (mae_zero - mae_exact) if (mae_exact is not None and mae_zero is not None) else None
    pct_vs_count = (100.0 * gain_vs_count / mae_count) if (gain_vs_count is not None and mae_count) else None
    pct_vs_zero = (100.0 * gain_vs_zero / mae_zero) if (gain_vs_zero is not None and mae_zero) else None

    # 95% date-bootstrap CI (10,000 draws, seed 52052)
    ci_count: list[float | None] = [None, None]
    ci_zero: list[float | None] = [None, None]
    if dates_sorted:
        rng = Random(BOOTSTRAP_SEED)
        d_gains_count = [date_loss[d][1] - date_loss[d][0] for d in dates_sorted]
        d_gains_zero = [date_loss[d][2] - date_loss[d][0] for d in dates_sorted]
        nd = len(dates_sorted)
        boots_c: list[float] = []
        boots_z: list[float] = []
        for _ in range(BOOTSTRAP_DRAWS):
            idxs = [rng.randrange(nd) for _ in range(nd)]
            boots_c.append(sum(d_gains_count[i] for i in idxs) / nd)
            boots_z.append(sum(d_gains_zero[i] for i in idxs) / nd)
        boots_c.sort()
        boots_z.sort()
        ci_count = [boots_c[249], boots_c[9749]]
        ci_zero = [boots_z[249], boots_z[9749]]

    # Cell-level sign agreement and paired wins
    def sgn(v: float) -> int:
        return (v > 0) - (v < 0)

    sign_exact = mean(sgn(y) == sgn(pe) for _, y, pe, _ in scored) if scored else None
    sign_count = mean(sgn(y) == sgn(pc) for _, y, _, pc in scored) if scored else None
    wins_vs_count = {
        "exact_wins": sum(abs(y - pe) < abs(y - pc) for _, y, pe, pc in scored),
        "ties": sum(abs(y - pe) == abs(y - pc) for _, y, pe, pc in scored),
        "exact_losses": sum(abs(y - pe) > abs(y - pc) for _, y, pe, pc in scored),
    }
    wins_vs_zero = {
        "exact_wins": sum(abs(y - pe) < abs(y) for _, y, pe, _ in scored),
        "ties": sum(abs(y - pe) == abs(y) for _, y, pe, _ in scored),
        "exact_losses": sum(abs(y - pe) > abs(y) for _, y, pe, _ in scored),
    }

    # Per-group breakdown (useful for cross-dialect and cross-clan)
    group_breakdown: dict[str, Any] = {}
    for grp in groups_sorted:
        sub = [r for r in scored if r[0][1] == grp]
        g_dl, g_ov = equal_date_losses(sub)
        g_mc = g_ov[1] - g_ov[0] if (g_ov[0] is not None and g_ov[1] is not None) else None
        g_mz = g_ov[2] - g_ov[0] if (g_ov[0] is not None and g_ov[2] is not None) else None
        group_breakdown[grp] = {
            "eligible_cells": len(sub),
            "eligible_dates": len(g_dl),
            "mae_exact": g_ov[0],
            "mae_count_only": g_ov[1],
            "mae_zero": g_ov[2],
            "gain_vs_count": g_mc,
            "gain_vs_zero": g_mz,
        }

    # Omission checks: leave-one-year-out and leave-one-date-out
    omissions: dict[str, Any] = {}
    for om_name, om_groups in (("year", years_sorted), ("date", dates_sorted)):
        gains_c_om: list[float] = []
        gains_z_om: list[float] = []
        for gval in om_groups:
            kept_dates = [d for d in dates_sorted if (d[:4] if om_name == "year" else d) != gval]
            if not kept_dates:
                continue
            nd_k = len(kept_dates)
            ov_e = sum(date_loss[d][0] for d in kept_dates) / nd_k
            ov_c = sum(date_loss[d][1] for d in kept_dates) / nd_k
            ov_z = sum(date_loss[d][2] for d in kept_dates) / nd_k
            gains_c_om.append(ov_c - ov_e)
            gains_z_om.append(ov_z - ov_e)
        omissions[om_name] = {
            "n_omissions": len(gains_c_om),
            "min_gain_vs_count": min(gains_c_om) if gains_c_om else None,
            "min_gain_vs_zero": min(gains_z_om) if gains_z_om else None,
        }

    # 199-draw within-(date, nclicks) form-label permutation null
    strata: dict[tuple[str, int], list[tuple[str, str, str, int, float]]] = defaultdict(list)
    for rec in records:
        strata[(rec[0], rec[3])].append(rec)
    strata_keys = sorted(strata)

    rng_perm = Random(PERM_SEED)
    perm_gains_count: list[float] = []
    perm_gains_zero: list[float] = []
    exceed_count = 0
    valid_perm_draws = 0

    for _ in range(PERM_DRAWS):
        perm_records: list[tuple[str, str, str, int, float]] = []
        for sk in strata_keys:
            rows_s = strata[sk]
            forms = [r[2] for r in rows_s]
            rng_perm.shuffle(forms)
            for (d, g, _, n, b), new_f in zip(rows_s, forms):
                perm_records.append((d, g, new_f, n, b))
        p_cells = aggregate_cells(perm_records)
        p_scored = score_cells_fast(p_cells, cross_group=cross_group)
        _, p_ov = equal_date_losses(p_scored)
        if p_ov[0] is not None and p_ov[1] is not None and p_ov[2] is not None:
            valid_perm_draws += 1
            pg_c = p_ov[1] - p_ov[0]
            pg_z = p_ov[2] - p_ov[0]
            perm_gains_count.append(pg_c)
            perm_gains_zero.append(pg_z)
            if gain_vs_count is not None and pg_c >= gain_vs_count:
                exceed_count += 1

    p_null = (1 + exceed_count) / (PERM_DRAWS + 1) if gain_vs_count is not None else None

    # Evaluate pre-registered verdict criteria
    meets_floor = len(scored) >= MIN_CELLS and len(dates_sorted) >= MIN_DATES
    meets_effect = (
        pct_vs_count is not None
        and pct_vs_zero is not None
        and pct_vs_count >= MIN_REL_REDUCTION_PCT
        and pct_vs_zero >= MIN_REL_REDUCTION_PCT
    )
    meets_ci = (
        ci_count[0] is not None
        and ci_zero[0] is not None
        and ci_count[0] > 0.0
        and ci_zero[0] > 0.0
    )
    meets_perm = p_null is not None and p_null <= MAX_P_NULL
    meets_omission = (
        omissions["year"]["min_gain_vs_count"] is not None
        and omissions["year"]["min_gain_vs_zero"] is not None
        and omissions["date"]["min_gain_vs_count"] is not None
        and omissions["date"]["min_gain_vs_zero"] is not None
        and omissions["year"]["min_gain_vs_count"] > 0.0
        and omissions["year"]["min_gain_vs_zero"] > 0.0
        and omissions["date"]["min_gain_vs_count"] > 0.0
        and omissions["date"]["min_gain_vs_zero"] > 0.0
    )

    if not meets_floor:
        verdict = "INSUFFICIENT_SUPPORT"
    elif meets_effect and meets_ci and meets_perm and meets_omission:
        verdict = "SUPPORTED"
    else:
        verdict = "FAILED_NULL"

    return {
        "subset": name,
        "cross_group": cross_group,
        "load_counts": load_counts,
        "total_cells": len(cells),
        "eligible_cells": len(scored),
        "eligible_dates": len(dates_sorted),
        "eligible_years": len(years_sorted),
        "eligible_groups": groups_sorted,
        "loss_mae_equal_date": {
            "exact_form": mae_exact,
            "count_only": mae_count,
            "zero": mae_zero,
        },
        "paired_gain": {
            "count_only_minus_exact": gain_vs_count,
            "zero_minus_exact": gain_vs_zero,
            "pct_reduction_vs_count": pct_vs_count,
            "pct_reduction_vs_zero": pct_vs_zero,
        },
        "date_bootstrap_ci95": {
            "draws": BOOTSTRAP_DRAWS,
            "seed": BOOTSTRAP_SEED,
            "count_only_minus_exact": ci_count,
            "zero_minus_exact": ci_zero,
        },
        "permutation_null": {
            "draws": PERM_DRAWS,
            "valid_draws": valid_perm_draws,
            "seed": PERM_SEED,
            "exceed_count_vs_count": exceed_count,
            "p_null": p_null,
            "perm_gain_vs_count_mean": mean(perm_gains_count) if perm_gains_count else None,
            "perm_gain_vs_count_median": median(perm_gains_count) if perm_gains_count else None,
            "perm_gain_vs_count_max": max(perm_gains_count) if perm_gains_count else None,
            "perm_gain_vs_zero_mean": mean(perm_gains_zero) if perm_gains_zero else None,
        },
        "sign_agreement": {
            "exact_form": sign_exact,
            "count_only": sign_count,
        },
        "paired_cell_wins": {
            "vs_count_only": wins_vs_count,
            "vs_zero": wins_vs_zero,
        },
        "group_breakdown": group_breakdown,
        "omissions": omissions,
        "criteria": {
            "meets_floor": meets_floor,
            "meets_effect_5pct": meets_effect,
            "meets_ci95_gt_0": meets_ci,
            "meets_p_null_le_005": meets_perm,
            "meets_omission_gt_0": meets_omission,
        },
        "verdict": verdict,
    }


def load_s782m_with_gaps(
    path: Path, conf80: bool
) -> list[tuple[str, str, str, int, float, tuple[float, ...]]]:
    verify_sha256(path, SHA_S782M, "S782M")
    seen: set[tuple[str, str, str, int, tuple[float, ...]]] = set()
    records: list[tuple[str, str, str, int, float, tuple[float, ...]]] = []

    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("codacontam", "").strip() != "clean":
                continue
            try:
                codamax = float(row["codamax"])
            except (ValueError, TypeError, KeyError):
                continue
            if conf80 and (not isfinite(codamax) or codamax < 0.80):
                continue
            iso_date = parse_s782m_date(row)
            if iso_date is None:
                continue
            loc = row.get("loc", "").strip()
            form = row.get("codatype", "").strip()
            if loc not in {"BAL", "HEL"} or form in MISSING:
                continue
            try:
                n = int(row["nclicks"])
            except (ValueError, TypeError, KeyError):
                continue
            if not 3 <= n <= 10:
                continue
            try:
                gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, n))
            except (ValueError, KeyError):
                continue
            if len(gaps) != n - 1 or any((not isfinite(v)) or v <= 0.0 for v in gaps):
                continue
            dedup_key = (iso_date, loc, form, n, gaps)
            if dedup_key in seen:
                continue
            seen.add(dedup_key)
            records.append((iso_date, loc, form, n, log_ici_slope(gaps), gaps))

    records.sort()
    return records


def load_s01_with_gaps(
    path: Path,
) -> list[tuple[str, str, str, int, float, tuple[float, ...]]]:
    verify_sha256(path, SHA_S01, "S01")
    seen: set[tuple[str, str, str, int, tuple[float, ...]]] = set()
    records: list[tuple[str, str, str, int, float, tuple[float, ...]]] = []

    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            iso_date = parse_s01_date(row.get("Date", ""))
            if iso_date is None:
                continue
            clan = row.get("Clan", "").strip()
            form = row.get("CodaType", "").strip()
            if clan not in {"EC1", "EC2"} or form in MISSING:
                continue
            if form.upper().endswith("-NOISE"):
                continue
            try:
                n = int(row["nClicks"])
            except (ValueError, TypeError, KeyError):
                continue
            if not 3 <= n <= 10:
                continue
            try:
                gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, n))
            except (ValueError, KeyError):
                continue
            if len(gaps) != n - 1 or any((not isfinite(v)) or v <= 0.0 for v in gaps):
                continue
            dedup_key = (iso_date, clan, form, n, gaps)
            if dedup_key in seen:
                continue
            seen.add(dedup_key)
            records.append((iso_date, clan, form, n, log_ici_slope(gaps), gaps))

    records.sort()
    return records


def run_perm_p_null(
    records: list[tuple[str, str, str, int, float]],
    obs_gain_vs_count: float,
    cross_group: bool = False,
) -> float:
    """Exact 199-draw within-(date, nclicks) form-label permutation p_null."""
    strata: dict[tuple[str, int], list[tuple[str, str, str, int, float]]] = defaultdict(list)
    for rec in records:
        strata[(rec[0], rec[3])].append(rec)
    strata_keys = sorted(strata)

    rng_perm = Random(PERM_SEED)
    exceed_count = 0
    for _ in range(PERM_DRAWS):
        perm_records: list[tuple[str, str, str, int, float]] = []
        for sk in strata_keys:
            rows_s = strata[sk]
            forms = [r[2] for r in rows_s]
            rng_perm.shuffle(forms)
            for (d, g, _, n, b), new_f in zip(rows_s, forms):
                perm_records.append((d, g, new_f, n, b))
        p_cells = aggregate_cells(perm_records)
        p_scored = score_cells_fast(p_cells, cross_group=cross_group)
        _, p_ov = equal_date_losses(p_scored)
        if p_ov[0] is not None and p_ov[1] is not None:
            if (p_ov[1] - p_ov[0]) >= obs_gain_vs_count:
                exceed_count += 1
    return (1 + exceed_count) / (PERM_DRAWS + 1)


def run_circularity_control(
    records_with_gaps: list[tuple[str, str, str, int, float, tuple[float, ...]]],
    mode: str,
    seed: int,
) -> dict[str, Any]:
    """Post-hoc random-centroid circularity control (real or typeless shuffled-ICI codas)."""
    by_n: dict[int, list[tuple[str, str, int, float, tuple[float, ...]]]] = defaultdict(list)
    forms_by_n: dict[int, set[str]] = defaultdict(set)
    for d, g, form, n, b, gaps in records_with_gaps:
        by_n[n].append((d, g, n, b, gaps))
        forms_by_n[n].add(form)

    rng = Random(seed)
    pct_vs_count_list: list[float] = []
    pct_vs_zero_list: list[float] = []
    mae_exact_list: list[float] = []
    mae_count_list: list[float] = []
    p_null_list: list[float] = []
    n_pass_5pct_and_p005 = 0

    for _ in range(POSTHOC_CIRC_TRIALS):
        synth_recs: list[tuple[str, str, str, int, float]] = []
        for n in sorted(by_n):
            items = by_n[n]
            k_forms = min(len(forms_by_n[n]), len(items))
            if mode == "real_codas":
                cur_gaps = [it[4] for it in items]
                cur_bs = [it[3] for it in items]
            elif mode == "typeless_shuffled_icis":
                cols = [[it[4][j] for it in items] for j in range(n - 1)]
                for col in cols:
                    rng.shuffle(col)
                cur_gaps = [tuple(cols[j][i] for j in range(n - 1)) for i in range(len(items))]
                cur_bs = [log_ici_slope(g) for g in cur_gaps]
            else:
                raise ValueError(f"Unknown circularity mode: {mode}")

            vecs = [tuple(v / sum(g) for v in g) for g in cur_gaps]
            cent_idxs = rng.sample(range(len(items)), k_forms)
            cents = [vecs[i] for i in cent_idxs]
            for (d, grp, nn, _, _), vec, bval in zip(items, vecs, cur_bs):
                best_c = min(
                    range(k_forms),
                    key=lambda ci: sum((vec[j] - cents[ci][j]) ** 2 for j in range(n - 1)),
                )
                synth_recs.append((d, grp, f"R{nn}_{best_c}", nn, bval))

        synth_recs.sort()
        cells = aggregate_cells(synth_recs)
        scored = score_cells_fast(cells, cross_group=False)
        _, ov = equal_date_losses(scored)
        mae_e, mae_c, mae_z = ov
        assert mae_e is not None and mae_c is not None and mae_z is not None
        gain_c = mae_c - mae_e
        pct_c = 100.0 * gain_c / mae_c
        pct_z = 100.0 * (mae_z - mae_e) / mae_z
        p_null = run_perm_p_null(synth_recs, gain_c, cross_group=False)

        mae_exact_list.append(mae_e)
        mae_count_list.append(mae_c)
        pct_vs_count_list.append(pct_c)
        pct_vs_zero_list.append(pct_z)
        p_null_list.append(p_null)
        if pct_c >= MIN_REL_REDUCTION_PCT and pct_z >= MIN_REL_REDUCTION_PCT and p_null <= MAX_P_NULL:
            n_pass_5pct_and_p005 += 1

    return {
        "mode": mode,
        "seed": seed,
        "trials": POSTHOC_CIRC_TRIALS,
        "perm_draws": PERM_DRAWS,
        "mae_exact_mean": mean(mae_exact_list),
        "mae_count_only_mean": mean(mae_count_list),
        "pct_reduction_vs_count_mean": mean(pct_vs_count_list),
        "pct_reduction_vs_count_min": min(pct_vs_count_list),
        "pct_reduction_vs_count_max": max(pct_vs_count_list),
        "pct_reduction_vs_zero_mean": mean(pct_vs_zero_list),
        "p_null_max": max(p_null_list),
        "n_p_null_eq_0005": sum(abs(p - 0.005) < 1e-12 for p in p_null_list),
        "n_pass_5pct_and_p005": n_pass_5pct_and_p005,
    }


def run_day_shuffle_control(
    records: list[tuple[str, str, str, int, float]],
    seed: int,
) -> dict[str, Any]:
    """Post-hoc day-shuffle exploratory control (deal codas of each form anew over its days)."""
    true_cells = aggregate_cells(records)
    _, true_ov = equal_date_losses(score_cells_fast(true_cells, cross_group=False))
    true_mae = true_ov[0]
    assert true_mae is not None

    by_fn: dict[tuple[str, int], list[tuple[str, str, float]]] = defaultdict(list)
    for d, g, form, n, b in records:
        by_fn[(form, n)].append((d, g, b))
    fn_keys = sorted(by_fn)

    rng = Random(seed)
    shuf_maes: list[float] = []
    n_ge = 0
    for _ in range(POSTHOC_DAY_SHUFFLE_DRAWS):
        shuf_recs: list[tuple[str, str, str, int, float]] = []
        for f, n in fn_keys:
            items = by_fn[(f, n)]
            bs = [x[2] for x in items]
            rng.shuffle(bs)
            for (d, g, _), nb in zip(items, bs):
                shuf_recs.append((d, g, f, n, nb))
        c = aggregate_cells(shuf_recs)
        _, ov = equal_date_losses(score_cells_fast(c, cross_group=False))
        assert ov[0] is not None
        shuf_maes.append(ov[0])
        if ov[0] >= true_mae:
            n_ge += 1

    shuf_mean = mean(shuf_maes)
    return {
        "draws": POSTHOC_DAY_SHUFFLE_DRAWS,
        "seed": seed,
        "true_days_mae_exact": true_mae,
        "shuffled_days_mae_exact_mean": shuf_mean,
        "shuffled_days_mae_exact_min": min(shuf_maes),
        "shuffled_days_mae_exact_max": max(shuf_maes),
        "diff_true_minus_shuffled_mean": true_mae - shuf_mean,
        "n_shuffled_ge_true": n_ge,
        "p_day_variation": (1 + n_ge) / (POSTHOC_DAY_SHUFFLE_DRAWS + 1),
    }


def run_ec1_donor_subsample_control(
    rec_s01: list[tuple[str, str, str, int, float]],
    seed: int,
) -> dict[str, Any]:
    """Post-hoc EC1 donor-size subsampling control matching EC2's small donor counts."""
    cells = aggregate_cells(rec_s01)
    x_scored = score_cells_fast(cells, cross_group=True)
    ec1_targets = [r[0] for r in x_scored if r[0][1] == "EC1"]
    ec1_target_set = set(ec1_targets)

    by_cell: dict[tuple[str, str, str, int], list[float]] = defaultdict(list)
    for d, g, form, n, b in rec_s01:
        by_cell[(d, g, form, n)].append(b)

    ec2_by_fn_date: dict[tuple[str, int], dict[str, int]] = defaultdict(dict)
    ec1_by_fn: dict[tuple[str, int], list[tuple[str, list[float]]]] = defaultdict(list)
    for (d, g, form, n), bs in sorted(by_cell.items()):
        if g == "EC2":
            ec2_by_fn_date[(form, n)][d] = len(bs)
        elif g == "EC1":
            ec1_by_fn[(form, n)].append((d, bs))

    small_ec2_cells = 0
    for d, _, form, n in ec1_targets:
        donors = {dd: cnt for dd, cnt in ec2_by_fn_date[(form, n)].items() if dd != d}
        if 2 <= len(donors) <= 3 and 2 <= sum(donors.values()) <= 6:
            small_ec2_cells += 1

    # Full within-EC1 LODO on the exact same 256 EC1 target cells
    ec1_only_cells = {k: v for k, v in cells.items() if k[1] == "EC1"}
    sc_full = [r for r in score_cells_fast(ec1_only_cells, cross_group=False) if r[0] in ec1_target_set]
    _, ov_full = equal_date_losses(sc_full)
    assert ov_full[0] is not None and ov_full[1] is not None and ov_full[2] is not None

    ec2_fn_sizes = {
        fn: [cnt for _, cnt in sorted(dmap.items())]
        for fn, dmap in sorted(ec2_by_fn_date.items())
    }

    rng = Random(seed)
    mae_e_list: list[float] = []
    mae_c_list: list[float] = []
    mae_z_list: list[float] = []
    pct_c_list: list[float] = []
    pct_z_list: list[float] = []
    n_pass_c = 0
    n_pass_z = 0
    n_pass_both = 0

    for _ in range(POSTHOC_EC1_SUBSAMPLE_DRAWS):
        donor_cells: dict[tuple[str, str, str, int], float] = {}
        for fn, req_sizes in sorted(ec2_fn_sizes.items()):
            avail = ec1_by_fn[fn]
            k_days = min(len(req_sizes), len(avail))
            if k_days < MIN_DONOR_DATES:
                continue
            chosen = rng.sample(avail, k_days)
            for (dd, bs), m in zip(chosen, req_sizes[:k_days]):
                samp = rng.sample(bs, min(m, len(bs)))
                donor_cells[(dd, "EC1_SUB_DONOR", fn[0], fn[1])] = median(samp)

        combined = dict(donor_cells)
        for k in ec1_targets:
            combined[k] = cells[k]
        sc = [r for r in score_cells_fast(combined, cross_group=True) if r[0][1] == "EC1"]
        _, ov = equal_date_losses(sc)
        assert ov[0] is not None and ov[1] is not None and ov[2] is not None
        pc = 100.0 * (ov[1] - ov[0]) / ov[1]
        pz = 100.0 * (ov[2] - ov[0]) / ov[2]
        mae_e_list.append(ov[0])
        mae_c_list.append(ov[1])
        mae_z_list.append(ov[2])
        pct_c_list.append(pc)
        pct_z_list.append(pz)
        if pc >= MIN_REL_REDUCTION_PCT:
            n_pass_c += 1
        if pz >= MIN_REL_REDUCTION_PCT:
            n_pass_z += 1
        if pc >= MIN_REL_REDUCTION_PCT and pz >= MIN_REL_REDUCTION_PCT:
            n_pass_both += 1

    return {
        "draws": POSTHOC_EC1_SUBSAMPLE_DRAWS,
        "seed": seed,
        "ec1_target_cells": len(ec1_targets),
        "ec1_cells_with_small_ec2_donors_2to6_codas_2to3_days": small_ec2_cells,
        "full_ec1_lodo_on_same_targets": {
            "mae_exact": ov_full[0],
            "mae_count_only": ov_full[1],
            "mae_zero": ov_full[2],
            "pct_reduction_vs_count": 100.0 * (ov_full[1] - ov_full[0]) / ov_full[1],
            "pct_reduction_vs_zero": 100.0 * (ov_full[2] - ov_full[0]) / ov_full[2],
        },
        "subsampled_ec1_matched_to_ec2": {
            "mae_exact_mean": mean(mae_e_list),
            "mae_count_only_mean": mean(mae_c_list),
            "mae_zero_mean": mean(mae_z_list),
            "pct_reduction_vs_count_mean": mean(pct_c_list),
            "pct_reduction_vs_zero_mean": mean(pct_z_list),
            "n_pass_5pct_vs_count": n_pass_c,
            "n_pass_5pct_vs_zero": n_pass_z,
            "n_pass_5pct_both": n_pass_both,
            "pass_rate_5pct_both_pct": 100.0 * n_pass_both / POSTHOC_EC1_SUBSAMPLE_DRAWS,
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Score cross-ocean T-2018 coda profile transfer.")
    ap.add_argument("--s782m", required=True, type=Path, help="Path to S782M CSV")
    ap.add_argument("--s01", required=True, type=Path, help="Path to S01 DominicaCodas.csv")
    ap.add_argument("--out", required=True, type=Path, help="Output JSON path")
    args = ap.parse_args()

    rec_s782m_conf80, cnt_s782m_conf80 = load_s782m(args.s782m, conf80=True)
    rec_s782m_clean, cnt_s782m_clean = load_s782m(args.s782m, conf80=False)
    rec_s01, cnt_s01 = load_s01(args.s01)

    subsets = {
        "S782M_CLEAN_CONF80": run_subset("S782M_CLEAN_CONF80", rec_s782m_conf80, cnt_s782m_conf80, cross_group=False),
        "S782M_ALL_CLEAN": run_subset("S782M_ALL_CLEAN", rec_s782m_clean, cnt_s782m_clean, cross_group=False),
        "S782M_CROSS_DIALECT": run_subset("S782M_CROSS_DIALECT", rec_s782m_clean, cnt_s782m_clean, cross_group=True),
        "S01_ALL": run_subset("S01_ALL", rec_s01, cnt_s01, cross_group=False),
        "S01_CROSS_CLAN": run_subset("S01_CROSS_CLAN", rec_s01, cnt_s01, cross_group=True),
    }

    primary_pass = (
        subsets["S782M_CLEAN_CONF80"]["verdict"] == "SUPPORTED"
        and subsets["S01_ALL"]["verdict"] == "SUPPORTED"
    )
    overall_verdict = "SUPPORTED" if primary_pass else "FAILED_NULL"

    # Post-hoc control suite (added after scoring; does not alter frozen primary numbers)
    gaps_s782m_conf80 = load_s782m_with_gaps(args.s782m, conf80=True)
    gaps_s01 = load_s01_with_gaps(args.s01)

    posthoc = {
        "added_after_scoring": True,
        "label": "added after scoring",
        "interpretation_verdict": "CANNOT_TELL",
        "interpretation_reason": (
            "Frozen pre-registered rule met numerically (overall_verdict=SUPPORTED), "
            "but post-hoc random-centroid and typeless-coda circularity controls also pass the rule in 20/20 trials each, so a pass does not separate whale structure from interval-derived labels."
        ),
        "circularity_random_centroids": {
            "trials": POSTHOC_CIRC_TRIALS,
            "perm_draws": PERM_DRAWS,
            "feature_space": "relative_ici_euclidean",
            "datasets": {
                "S782M_CLEAN_CONF80": {
                    "real_codas": run_circularity_control(
                        gaps_s782m_conf80, "real_codas", POSTHOC_CIRC_REAL_SEED
                    ),
                    "typeless_shuffled_icis": run_circularity_control(
                        gaps_s782m_conf80, "typeless_shuffled_icis", POSTHOC_CIRC_TYPELESS_SEED
                    ),
                },
                "S01_ALL": {
                    "real_codas": run_circularity_control(
                        gaps_s01, "real_codas", POSTHOC_CIRC_REAL_SEED
                    ),
                    "typeless_shuffled_icis": run_circularity_control(
                        gaps_s01, "typeless_shuffled_icis", POSTHOC_CIRC_TYPELESS_SEED
                    ),
                },
            },
        },
        "day_shuffle_exploratory": {
            "draws": POSTHOC_DAY_SHUFFLE_DRAWS,
            "seed": POSTHOC_DAY_SHUFFLE_SEED,
            "datasets": {
                "S782M_CLEAN_CONF80": run_day_shuffle_control(
                    rec_s782m_conf80, POSTHOC_DAY_SHUFFLE_SEED
                ),
                "S01_ALL": run_day_shuffle_control(
                    rec_s01, POSTHOC_DAY_SHUFFLE_SEED
                ),
            },
        },
        "ec1_donor_size_subsampling": run_ec1_donor_subsample_control(
            rec_s01, POSTHOC_EC1_SUBSAMPLE_SEED
        ),
    }

    payload = {
        "plan_commit": "08470d1c83a8d2dd23d261c25d8b85e95ea35b99",
        "inputs": {
            "S782M_sha256": SHA_S782M,
            "S01_sha256": SHA_S01,
        },
        "parameters": {
            "min_donor_dates": MIN_DONOR_DATES,
            "bootstrap_draws": BOOTSTRAP_DRAWS,
            "bootstrap_seed": BOOTSTRAP_SEED,
            "perm_draws": PERM_DRAWS,
            "perm_seed": PERM_SEED,
        },
        "overall_verdict": overall_verdict,
        "subsets": subsets,
        "posthoc": posthoc,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {args.out} | frozen_overall_verdict={overall_verdict} | posthoc_interpretation=CANNOT_TELL")
    for k, v in subsets.items():
        m = v["loss_mae_equal_date"]
        g = v["paired_gain"]
        p = v["permutation_null"]["p_null"]
        print(
            f"  {k}: verdict={v['verdict']} cells={v['eligible_cells']} dates={v['eligible_dates']} "
            f"MAE(exact/count/zero)={m['exact_form']:.6f}/{m['count_only']:.6f}/{m['zero']:.6f} "
            f"pct_vs_count={g['pct_reduction_vs_count']:.1f}% pct_vs_zero={g['pct_reduction_vs_zero']:.1f}% "
            f"p_null={p:.4f}"
        )
    print("  POSTHOC (added after scoring):")
    for ds, modes in posthoc["circularity_random_centroids"]["datasets"].items():
        for mname, mv in modes.items():
            print(
                f"    circularity[{ds}/{mname}]: pct_vs_count={mv['pct_reduction_vs_count_mean']:.1f}% "
                f"[{mv['pct_reduction_vs_count_min']:.1f}%, {mv['pct_reduction_vs_count_max']:.1f}%] "
                f"p_null=0.005 in {mv['n_p_null_eq_0005']}/{mv['trials']} "
                f"pass_5pct_p005={mv['n_pass_5pct_and_p005']}/{mv['trials']}"
            )
    for ds, dv in posthoc["day_shuffle_exploratory"]["datasets"].items():
        print(
            f"    day_shuffle[{ds}]: true={dv['true_days_mae_exact']:.6f} "
            f"shuf_mean={dv['shuffled_days_mae_exact_mean']:.6f} "
            f"n_ge={dv['n_shuffled_ge_true']}/{dv['draws']} p={dv['p_day_variation']:.4f}"
        )
    ec = posthoc["ec1_donor_size_subsampling"]
    sub = ec["subsampled_ec1_matched_to_ec2"]
    print(
        f"    ec1_donor_subsample: small_cells={ec['ec1_cells_with_small_ec2_donors_2to6_codas_2to3_days']}/{ec['ec1_target_cells']} "
        f"pass_5pct_both={sub['n_pass_5pct_both']}/{ec['draws']} ({sub['pass_rate_5pct_both_pct']:.1f}%)"
    )


if __name__ == "__main__":
    main()
