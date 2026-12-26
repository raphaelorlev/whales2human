#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for cross-ocean-coda-duration-cv.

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
from collections import Counter, defaultdict
from pathlib import Path

DIGESTS = {
    "S02": ("pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("med.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S19A": ("S19A.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}


def sha_ok(p: Path, exp: str) -> None:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != exp:
        raise SystemExit(f"SHA mismatch: {p.name}")


def parse_dt(s: str, mode: str) -> str | None:
    s = (s or "").strip()
    if not s:
        return None
    if mode == "ymd":
        p = s.split("-")
        if len(p) == 3 and all(x.isdigit() for x in p):
            y, m, d = map(int, p)
            if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{m:02d}-{d:02d}"
        return None
    if mode == "mdy":
        p = s.split("/")
        if len(p) == 3 and all(x.isdigit() for x in p):
            m, d, y = map(int, p)
            if y < 100:
                y += 2000 if y < 70 else 1900
            if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{m:02d}-{d:02d}"
        return None
    sep = "-" if "-" in s else "/"
    p = s.split(sep)
    if len(p) == 3 and all(x.isdigit() for x in p):
        if len(p[0]) == 4:
            y, m, d = map(int, p)
        else:
            a, b, y = map(int, p)
            if y < 100:
                y += 2000 if y < 70 else 1900
            m, d = (a, b) if (b > 12 and a <= 12) else (b, a)
        if 1900 <= y <= 2100 and 1 <= m <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{m:02d}-{d:02d}"
    return None


def valid_ct(s: str) -> str | None:
    t = (s or "").strip()
    u = t.upper()
    if not t or u in {"NOISE", "*NOISE*", "#N/A", "NA", "NAN"} or "NOISE" in u:
        return None
    return t


def lin_q(sv: list[float], q: float) -> float:
    pos = q * (len(sv) - 1)
    lo, hi = int(math.floor(pos)), int(math.ceil(pos))
    if lo == hi:
        return sv[lo]
    f = pos - lo
    return sv[lo] * (1.0 - f) + sv[hi] * f


def eval_py(recs, metric: str, min_ici: float | None):
    bkt = defaultdict(list)
    for dt, grp, ct, icis in recs:
        if min_ici is not None and min(icis) <= min_ici:
            continue
        bkt[(dt, grp, ct, len(icis))].append(math.log(sum(icis)))
    by_d = defaultdict(list)
    for (dt, grp, ct, m), vals in bkt.items():
        if len(vals) < 10:
            continue
        if metric == "sd":
            mu = sum(vals) / len(vals)
            v = math.sqrt(sum((x - mu) ** 2 for x in vals) / (len(vals) - 1))
        else:
            sv = sorted(vals)
            v = lin_q(sv, 0.75) - lin_q(sv, 0.25)
        if v <= 0.0:
            continue
        by_d[dt].append((m, math.log(v), len(vals)))
    slopes, nc, nk = [], 0, 0
    for dt in sorted(by_d):
        it = by_d[dt]
        ms = [x[0] for x in it]
        if max(ms) - min(ms) < 2:
            continue
        xs = [math.log(m) for m in ms]
        ys = [x[1] for x in it]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        slopes.append(sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs))
        nc += len(it)
        nk += sum(x[2] for x in it)
    return nk, nc, len(slopes), (sum(slopes) / len(slopes) if slopes else math.nan)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    d = Path(args.data_dir)
    for k, (fn, sha) in DIGESTS.items():
        sha_ok(d / fn, sha)

    cats = {k: [] for k in DIGESTS}
    with (d / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt, ct = parse_dt(r.get("date", ""), "ymd"), valid_ct(r.get("coda_type", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(r.get("nclicks", "")))
            except ValueError:
                continue
            if nc < 3:
                continue
            icis, ok = [], True
            for i in range(1, nc):
                try:
                    v = float((r.get(f"ICI{i}", "") or "").strip())
                except ValueError:
                    ok = False
                    break
                if not math.isfinite(v) or v <= 0.0:
                    ok = False
                    break
                icis.append(v)
            if ok:
                cats["S02"].append((dt, (r.get("clan_name", "") or "").strip() or dt, ct, icis))

    with (d / "med.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("codacontam", "") or "").strip().lower() != "clean":
                continue
            dt, ct = parse_dt(r.get("date", ""), "mdy"), valid_ct(r.get("codatype", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(r.get("nclicks", "")))
            except ValueError:
                continue
            if nc < 3:
                continue
            icis, ok = [], True
            for i in range(1, nc):
                try:
                    v = float((r.get(f"ICI{i}", "") or "").strip())
                except ValueError:
                    ok = False
                    break
                if not math.isfinite(v) or v <= 0.0:
                    ok = False
                    break
                icis.append(v)
            if ok:
                cats["S782M"].append((dt, dt, ct, icis))

    cnum = {}
    with (d / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dt = parse_dt(r.get("Date", ""), "dmy")
            cn = (r.get("codaNUM2018", "") or "").strip()
            if dt and cn:
                cnum[cn] = dt
            ct = valid_ct(r.get("CodaType", ""))
            if not dt or not ct:
                continue
            try:
                nc = int(float(r.get("nClicks", "")))
            except ValueError:
                continue
            if nc < 3:
                continue
            icis, ok = [], True
            for i in range(1, nc):
                try:
                    v = float((r.get(f"ICI{i}", "") or "").strip())
                except ValueError:
                    ok = False
                    break
                if not math.isfinite(v) or v <= 0.0:
                    ok = False
                    break
                icis.append(v)
            if ok:
                cats["S01"].append((dt, (r.get("Unit", "") or "").strip() or dt, ct, icis))

    s19_tmp, td = [], defaultdict(Counter)
    with (d / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("Focal", "") or "").strip() not in ("1", "1.0"):
                continue
            tg = (r.get("Tag", "") or "").strip()
            cn = (r.get("codaNUM2018", "") or "").strip()
            if tg and cn in cnum:
                td[tg][cnum[cn]] += 1
            ct = valid_ct(r.get("guy_coda_type", ""))
            if not tg or not ct:
                continue
            icis = []
            for k in range(1, 41):
                sv = (r.get(f"ICI{k}", "") or "").strip()
                if not sv:
                    break
                try:
                    v = float(sv)
                except ValueError:
                    break
                if not math.isfinite(v) or v <= 0.0:
                    break
                icis.append(v)
            if len(icis) >= 2:
                s19_tmp.append((tg, ct, icis))

    modal = {t: c.most_common(1)[0][0] for t, c in td.items() if c}
    dated = [(modal[t], t, ct, icis) for t, ct, icis in s19_tmp if t in modal]
    by_dm = defaultdict(list)
    for idx, x in enumerate(dated):
        by_dm[(x[0], len(x[3]))].append(idx)
    bad = [False] * len(dated)
    for idxs in by_dm.values():
        k = len(idxs)
        for ai in range(k):
            ia = idxs[ai]
            for bi in range(ai + 1, k):
                ib = idxs[bi]
                if dated[ia][1] != dated[ib][1] and max(abs(a - b) for a, b in zip(dated[ia][3], dated[ib][3])) <= 0.002:
                    bad[ia] = True
                    bad[ib] = True
    cats["S19A"] = [x for idx, x in enumerate(dated) if not bad[idx]]

    md = 0.0
    n_chk = 0
    for grp, met, mi in (("primary", "sd", None), ("g1_minici", "sd", 0.050), ("g2_iqr", "iqr", None)):
        for k in ("S02", "S782M", "S01", "S19A"):
            nk, nc, nd, bd = eval_py(cats[k], met, mi)
            exp = ref[grp][k]
            assert nk == exp["n_codas"] and nc == exp["n_cells"] and nd == exp["n_dates"], f"{grp}/{k} counts"
            if nd > 0:
                diff = abs(bd - exp["b_date"])
                md = max(md, diff)
                assert diff < 1e-9, f"{grp}/{k} diff {diff}"
            n_chk += 1
    print(f"check.py PASSED ({n_chk} cohorts verified, max abs diff = {md:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
