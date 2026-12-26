#!/usr/bin/env python3
"""Independent stdlib verifier for experiments/weber-4click-audit.

Zero imports from score.py. Independently verifies S02 and S19A SHA-256 digests,
row/group/call/gap counts, leave-one-call-out residuals, LODO Gaussian NLLs,
delta_nll, 95% date-cluster bootstrap CIs, median LODO beta_fit, median RMS/MAD
scatter, uneven pos_beta, and the pre-registered verdict across all subsets
against results.json.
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
from pathlib import Path

EXP_S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
EXP_S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
INVALID = frozenset({"", "NA", "#N/A", "N/A", "UNK", "UNKNOWN"})
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
L2PI = math.log(2.0 * math.pi)
CLAN_LIST = ("REG", "FP", "PALI", "PO", "RI", "SH", "SI")

PREFIX_DATE = {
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


def num(raw: str | None) -> float | None:
    s = (raw or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def make_groups(buckets: dict[tuple[str, str, str, int], list[list[float]]], label_key: str) -> list[dict]:
    out = []
    for dt, unit, ct, nc in sorted(buckets):
        calls = buckets[(dt, unit, ct, nc)]
        n = len(calls)
        if n < 5:
            continue
        m = nc - 1
        dfs = m / (m - 1)
        sums = [math.fsum(c[k] for c in calls) for k in range(m)]
        means = [s / n for s in sums]
        even = (max(means) / min(means)) < 1.3
        ps, r2s, abs_r = [], [], []
        pos_s = [0.0] * m
        for c in calls:
            loo = [(sums[k] - c[k]) / (n - 1) for k in range(m)]
            sc = math.fsum(c) / math.fsum(loo)
            for k in range(m):
                p = sc * loo[k]
                e = c[k] - p
                ps.append(p)
                q = dfs * e * e
                r2s.append(q)
                abs_r.append(abs(e))
                pos_s[k] += q
        out.append({
            "date": dt,
            label_key: unit,
            "nc": nc,
            "n": n,
            "even": even,
            "means": means,
            "rms": math.sqrt(math.fsum(r2s) / len(r2s)),
            "mad": 1.4826 * statistics.median(abs_r),
            "pos_rms": [math.sqrt(pos_s[k] / n) for k in range(m)],
            "ps": ps,
            "r2s": r2s,
        })
    return out


def on_grid(row: dict[str, str], months_only: bool) -> bool:
    """Timing-grid rule (added after scoring): June 1992 to April 1993, all positive gaps on 5 ms multiples."""
    dt = (row.get("date") or "").strip()
    if not ISO_RE.match(dt) or not (1992, 6) <= (int(dt[:4]), int(dt[5:7])) <= (1993, 4):
        return False
    if months_only:
        return True
    vals = [num(row[c]) for c in row if c and c.startswith("ICI") and c[3:].isdigit()]
    rest = [math.fmod(v * 1000.0, 5.0) for v in vals if v is not None and v > 0]
    return len(rest) > 0 and max(min(x, 5.0 - x) for x in rest) < 0.051


def read_s02(path: Path, grid: str | None = None, removed: list[str] | None = None) -> list[dict]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == EXP_S02_SHA, "S02 SHA-256 mismatch"
    seen: dict[tuple[str, str, int], list[list[float]]] = {}
    buckets: dict[tuple[str, str, str, int], list[list[float]]] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            if grid is not None and on_grid(row, months_only=grid == "WITHOUT_JUN1992_APR1993"):
                if removed is not None:
                    removed.append((row.get("nclicks") or "").strip())
                continue
            clan = (row.get("clan_name") or "").strip()
            dt = (row.get("date") or "").strip()
            ct = (row.get("coda_type") or "").strip()
            ncf = num(row.get("nclicks"))
            if clan.upper() in INVALID or ct.upper() in INVALID or not ISO_RE.match(dt):
                continue
            try:
                dt = datetime.date.fromisoformat(dt).isoformat()
            except ValueError:
                continue
            if ncf is None or int(ncf) != ncf or int(ncf) != 4:
                continue
            gs = [num(row.get(f"ICI{k}")) for k in range(1, 4)]
            if any(x is None or x < 0.015 for x in gs):
                continue
            gv = [float(x) for x in gs]
            key = (dt, clan, 4)
            if any(max(abs(a - b) for a, b in zip(gv, prev)) <= 0.002 for prev in seen.get(key, [])):
                continue
            seen.setdefault(key, []).append(gv)
            buckets.setdefault((dt, clan, ct, 4), []).append([x * 1000.0 for x in gv])
    return make_groups(buckets, "clan")


def read_s19a(path: Path, drop_both: bool) -> list[dict]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == EXP_S19A_SHA, "S19A SHA-256 mismatch"
    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for idx, row in enumerate(csv.DictReader(fh)):
            if (row.get("Focal") or "").strip() not in ("1", "1.0"):
                continue
            tag = (row.get("Tag") or "").strip()
            if tag.upper() in INVALID or len(tag) < 5 or tag[2:5] not in PREFIX_DATE:
                continue
            dt = PREFIX_DATE[tag[2:5]]
            ct = (row.get("guy_coda_type") or "").strip()
            if ct.upper() in INVALID:
                continue
            ncf = num(row.get("nClicks"))
            if ncf is None or int(ncf) != ncf:
                continue
            nc = int(ncf)
            if not (4 <= nc <= 10):
                continue
            gs = [num(row.get(f"ICI{k}")) for k in range(1, nc)]
            if any(x is None or x < 0.015 for x in gs):
                continue
            rows.append((idx, dt, tag, ct, nc, [float(x) for x in gs]))

    buckets: dict[tuple[str, str, str, int], list[list[float]]] = {}
    if not drop_both:
        seen_day: dict[tuple[str, int], list[list[float]]] = {}
        for _idx, dt, tag, ct, nc, gv in rows:
            key = (dt, nc)
            if any(max(abs(a - b) for a, b in zip(gv, prev)) <= 0.002 for prev in seen_day.get(key, [])):
                continue
            seen_day.setdefault(key, []).append(gv)
            buckets.setdefault((dt, tag, ct, nc), []).append([x * 1000.0 for x in gv])
    else:
        by_dn: dict[tuple[str, int], list[tuple[int, str, list[float]]]] = {}
        for idx, dt, tag, _ct, nc, gv in rows:
            by_dn.setdefault((dt, nc), []).append((idx, tag, gv))
        bad_ids: set[int] = set()
        for grp in by_dn.values():
            for i in range(len(grp)):
                id_i, t_i, g_i = grp[i]
                for j in range(i + 1, len(grp)):
                    id_j, t_j, g_j = grp[j]
                    if t_i != t_j and max(abs(a - b) for a, b in zip(g_i, g_j)) <= 0.002:
                        bad_ids.add(id_i)
                        bad_ids.add(id_j)
        seen_tag: dict[tuple[str, str, int], list[list[float]]] = {}
        for idx, dt, tag, ct, nc, gv in rows:
            if idx in bad_ids:
                continue
            tkey = (dt, tag, nc)
            if any(max(abs(a - b) for a, b in zip(gv, prev)) <= 0.002 for prev in seen_tag.get(tkey, [])):
                continue
            seen_tag.setdefault(tkey, []).append(gv)
            buckets.setdefault((dt, tag, ct, nc), []).append([x * 1000.0 for x in gv])
    return make_groups(buckets, "tag")


def mle_beta(ps: list[float], r2s: list[float]) -> tuple[float, float]:
    n = len(ps)
    lus = [math.log(p / 200.0) for p in ps]
    mlu = math.fsum(lus) / n

    def obj(b: float) -> tuple[float, float]:
        s = math.fsum(r2 * math.exp(-2.0 * b * lu) for lu, r2 in zip(lus, r2s))
        a2 = max(s / n, 1e-12)
        return 0.5 * (L2PI + math.log(a2) + 2.0 * b * mlu + 1.0), math.sqrt(a2)

    bb, bv = 0.0, float("inf")
    for idx in range(-10, 41):
        b = idx * 0.05
        v, _ = obj(b)
        if v < bv:
            bv, bb = v, b
    lo, hi = bb - 0.05, bb + 0.05
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c, d = hi - gr * (hi - lo), lo + gr * (hi - lo)
    fc, _ = obj(c)
    fd, _ = obj(d)
    for _ in range(35):
        if fc < fd:
            hi, d, fd = d, c, fc
            c = hi - gr * (hi - lo)
            fc, _ = obj(c)
        else:
            lo, c, fc = c, d, fd
            d = lo + gr * (hi - lo)
            fd, _ = obj(d)
    bh = 0.5 * (lo + hi)
    _, ah = obj(bh)
    return ah, bh


def close(label: str, got: float | None, exp: float | None, tol: float = 2e-4) -> None:
    if got is None and exp is None:
        return
    if got is None or exp is None or abs(got - exp) > tol:
        raise AssertionError(f"{label}: got {got}, expected {exp} (tol={tol})")


def verify_subset(label: str, groups: list[dict], ref: dict | None) -> dict | None:
    by_d: dict[str, list[dict]] = {}
    for g in groups:
        by_d.setdefault(g["date"], []).append(g)
    dates = sorted(by_d)
    nd = len(dates)
    if nd < 2:
        assert ref is None, f"{label}: expected None"
        return None
    assert ref is not None, f"{label}: unexpected None"
    assert nd == ref["n_dates"], f"{label}.n_dates"
    assert len(groups) == ref["n_groups"], f"{label}.n_groups"
    assert sum(g["n"] for g in groups) == ref["n_calls"], f"{label}.n_calls"
    assert (nd < 5) == ref["underpowered"], f"{label}.underpowered"

    dnll: dict[str, tuple[float, float, float, int]] = {}
    betas = []
    tms = tpc = tft = 0.0
    tg = 0
    for dh in dates:
        tp, tr = [], []
        for d, gs in by_d.items():
            if d == dh:
                continue
            for g in gs:
                tp.extend(g["ps"])
                tr.extend(g["r2s"])
        ntr = len(tp)
        s2 = max(math.fsum(tr) / ntr, 1e-12)
        c2 = max(math.fsum(r2 / (p * p) for p, r2 in zip(tp, tr)) / ntr, 1e-12)
        af, bf = mle_beta(tp, tr)
        betas.append(bf)
        dm = dp = df = 0.0
        dg = 0
        for g in by_d[dh]:
            for p, r2 in zip(g["ps"], g["r2s"]):
                dm += 0.5 * (L2PI + math.log(s2) + r2 / s2)
                vp = c2 * p * p
                dp += 0.5 * (L2PI + math.log(vp) + r2 / vp)
                vf = max((af * ((p / 200.0) ** bf)) ** 2, 1e-12)
                df += 0.5 * (L2PI + math.log(vf) + r2 / vf)
                dg += 1
        dnll[dh] = (dm, dp, df, dg)
        tms += dm
        tpc += dp
        tft += df
        tg += dg

    assert tg == ref["n_gaps"], f"{label}.n_gaps"
    close(f"{label}.nll_ms", tms / tg, ref["nll_ms"])
    close(f"{label}.nll_pct", tpc / tg, ref["nll_pct"])
    close(f"{label}.nll_fit", tft / tg, ref["nll_fit"])
    delta = (tpc - tms) / tg
    close(f"{label}.delta_nll", delta, ref["delta_nll"])
    med_b = statistics.median(betas)
    close(f"{label}.median_beta_fit", med_b, ref["median_beta_fit"], tol=5e-4)
    close(f"{label}.median_rms_ms", statistics.median(g["rms"] for g in groups), ref["median_rms_ms"], tol=0.02)
    close(f"{label}.median_mad_ms", statistics.median(g["mad"] for g in groups), ref["median_mad_ms"], tol=0.02)

    eqs = [(dnll[d][1] - dnll[d][0]) / dnll[d][3] for d in dates]
    close(f"{label}.eq_date_delta_nll", math.fsum(eqs) / nd, ref["eq_date_delta_nll"])
    assert sum(1 for x in eqs if x > 0) == ref["dates_fav_ms"], f"{label}.dates_fav_ms"

    ci = None
    if nd >= 5:
        rng = random.Random(20261225)
        bds = []
        for _ in range(1000):
            sm = sp = 0.0
            sg = 0
            for _i in range(nd):
                dm, dp, _df, dg = dnll[dates[rng.randrange(nd)]]
                sm += dm
                sp += dp
                sg += dg
            bds.append((sp - sm) / sg)
        bds.sort()
        ci = [bds[25], bds[975]]
        assert ref["ci95"] is not None, f"{label}.ci95 missing"
        close(f"{label}.ci_lo", ci[0], ref["ci95"][0])
        close(f"{label}.ci_hi", ci[1], ref["ci95"][1])
    else:
        assert ref["ci95"] is None, f"{label}.ci95 should be None when n_dates < 5"

    slopes = []
    for g in groups:
        if g["even"]:
            continue
        xs = [math.log(v) for v in g["means"]]
        ys = [math.log(max(v, 1e-6)) for v in g["pos_rms"]]
        mx, my = math.fsum(xs) / len(xs), math.fsum(ys) / len(ys)
        sxx = math.fsum((x - mx) ** 2 for x in xs)
        if sxx > 1e-12:
            slopes.append(math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx)
    pb = math.fsum(slopes) / len(slopes) if slopes else None
    close(f"{label}.pos_beta_uneven", pb, ref["pos_beta_uneven"], tol=5e-4)
    return {"delta": delta, "ci": ci, "beta": med_b, "underpowered": nd < 5}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s02", type=Path, required=True)
    ap.add_argument("--s19a", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=Path(__file__).with_name("results.json"))
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    s02_g = read_s02(args.s02)
    s19a_g = read_s19a(args.s19a, drop_both=False)
    s19a_db = read_s19a(args.s19a, drop_both=True)

    checks = {
        "S02_NC4_ALL": s02_g,
        "S02_NC4_NON_REG": [g for g in s02_g if g["clan"] != "REG"],
        **{f"S02_NC4_{c}": [g for g in s02_g if g["clan"] == c] for c in CLAN_LIST},
        "S02_NC4_EVEN": [g for g in s02_g if g["even"]],
        "S02_NC4_UNEVEN": [g for g in s02_g if not g["even"]],
        "S02_NC4_MIN8": [g for g in s02_g if g["n"] >= 8],
        "S19A_FOCAL_NC4": [g for g in s19a_g if g["nc"] == 4],
        "S19A_FOCAL_NC5_10": [g for g in s19a_g if g["nc"] >= 5],
        "S19A_FOCAL_ALL_4_10": s19a_g,
        "S19A_FOCAL_NC4_DROPBOTH": [g for g in s19a_db if g["nc"] == 4],
        "S19A_FOCAL_NC5_10_DROPBOTH": [g for g in s19a_db if g["nc"] >= 5],
        "S19A_FOCAL_ALL_4_10_DROPBOTH": s19a_db,
    }

    got_map = {}
    for name, grps in checks.items():
        got_map[name] = verify_subset(name, grps, ref["subsets"][name])

    for name in ("WITHOUT_COARSE_ROWS", "WITHOUT_JUN1992_APR1993"):
        block = ref["timing_grid_sensitivity"][name]
        gone: list[str] = []
        gg = read_s02(args.s02, grid=name, removed=gone)
        assert len(gone) == block["load_stats"]["drop_timing_grid"], f"{name}: removed rows"
        assert sum(num(x) == 4 for x in gone) == block["load_stats"]["drop_timing_grid_nc4"], f"{name}: removed 4-click rows"
        for key, part in {
            "ALL": gg,
            "NON_REG": [g for g in gg if g["clan"] != "REG"],
            "UNEVEN": [g for g in gg if not g["even"]],
            "EVEN": [g for g in gg if g["even"]],
        }.items():
            verify_subset(f"{name}.{key}", part, block["subsets"][key])

    a = got_map["S02_NC4_ALL"]
    nr = got_map["S02_NC4_NON_REG"]
    s4 = got_map["S19A_FOCAL_NC4"]
    s4_bad = (
        s4 is not None
        and not s4["underpowered"]
        and s4["ci"] is not None
        and s4["delta"] < -0.02
        and s4["ci"][1] < 0.0
    )
    if (
        a and nr and a["ci"] and nr["ci"]
        and a["delta"] > 0.02 and a["ci"][0] > 0.0
        and nr["delta"] > 0.02 and nr["ci"][0] > 0.0
        and nr["beta"] < 0.489
        and not s4_bad
    ):
        exp_verdict = "REPLICATES_FIXED_MS_4CLICK"
    elif (
        a and nr and a["ci"] and nr["ci"]
        and a["delta"] < -0.02 and a["ci"][1] < 0.0
        and nr["delta"] < -0.02 and nr["ci"][1] < 0.0
    ):
        exp_verdict = "FIXED_PCT_4CLICK"
    else:
        exp_verdict = "MIXED_OR_NULL"
    assert ref["verdict"] == exp_verdict, f"verdict mismatch: {ref['verdict']} vs {exp_verdict}"

    print(
        f"CHECK PASS: independent verifier matched all {len(checks)} S02/S19A 4-click vs 5-10-click "
        f"Weber subsets, LODO NLLs, CIs, betas, pos_beta, and verdict ({exp_verdict}), "
        "plus 8 timing-grid sensitivity subsets (added after scoring)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
