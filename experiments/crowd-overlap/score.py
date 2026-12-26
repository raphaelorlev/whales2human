"""Coastal track overlap, T-2564. Run from this checkout, no outside data."""
from collections import Counter, defaultdict, namedtuple
import csv
from datetime import date
import gzip
import hashlib
import math
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "crowd-pace"
NEW = ROOT / "whale-minutes"
SITES = "BLE CHB HAT JAX SAV VAC WIL".split()
Track = namedtuple("Track", "recorder key length day week kind fit span start stop minutes uneven steady interval")
Case = namedtuple("Case", "track n group")


def verify():
    paths = [OLD / "atlantic.csv.gz", OLD / "atlantic-even.csv.gz", NEW / "days.csv", NEW / "recorders.csv"]
    for folder in ("minutes", "whales", "recordings"):
        paths.extend(p for p in (NEW / folder).glob("*.csv.gz") if p.name[:3] in SITES)
    digest = hashlib.sha256()
    for p in sorted(paths):
        digest.update(p.read_bytes())
    if len(paths) != 88 or digest.hexdigest() not in {
        "ae2d2d75f36db87a8254e5b8d6bf124110fe4a165685b04759dc9c521453296a",  # original
        "ee73cdcbacd4bb567f10d803d644dcbd3871d0d724a25663636aa280e4685374",  # T-3158
    }:
        raise ValueError("Expected 88 inputs from 134da06d4 or 62bb1fb3d")


def rows(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
        yield from csv.DictReader(f)


def number(s):
    return float(s or "nan")


def old_tracks():
    all_rows, even = [], []
    for t, u in zip(rows(OLD / "atlantic.csv.gz"), rows(OLD / "atlantic-even.csv.gz"), strict=True):
        if t["recording"] != u["recording"]:
            raise ValueError("Evenness table out of order")
        if t["region"] != "Off Virginia to Florida":
            continue
        r = t["recorder"]
        amar, stamp = t["recording"].split(".")
        if not r.endswith(amar):
            raise ValueError("Recorder mismatch")
        item = (r, (r[:3].upper(), amar, stamp), float(t["interval"]))
        all_rows.append(item)
        if number(u["unevenness"]) < 0.10:
            even.append(item)
    return all_rows, even


def unique(items, key):
    index = {}
    for item in items:
        k = key(item)
        if k in index:
            raise ValueError(f"Duplicate key {k}")
        index[k] = item
    return index


def new_tracks():
    days = unique(rows(NEW / "days.csv"), lambda t: (t["recorder"], t["day"]))
    files, result = set(), []
    for r in rows(NEW / "recorders.csv"):
        rec = r["recorder"]
        if rec[:3] not in SITES:
            continue
        name = rec + ".csv.gz"
        recordings = unique(rows(NEW / "recordings" / name), lambda t: t["recording"])
        tracks = unique(rows(NEW / "whales" / name), lambda t: (t["recording"], t["whale"]))
        minutes = unique(rows(NEW / "minutes" / name), lambda t: (t["recording"], t["whale"], t["minute"]))
        active = {k: set() for k in tracks}
        for (stamp, whale, m), t in minutes.items():
            group = active[stamp, whale]
            if int(t["clicks"]) > 0:
                group.add(int(m))
        counts = Counter(stamp for stamp, _ in tracks)
        for stamp, meta in recordings.items():
            key = rec[:3], r["amar"], stamp
            if key in files or counts[stamp] != int(meta["whales"]):
                raise ValueError(f"Check recording {key}")
            files.add(key)
        for (stamp, whale), t in tracks.items():
            meta = recordings[stamp]
            day = stamp[:8]
            week = date.fromisoformat(day).isocalendar()[:2]
            kind = days[rec, day]["kind"]
            start, stop = int(t["first"]) - 30, int(t["last"]) + 30
            result.append(Track(rec, (rec[:3], r["amar"], stamp), math.ceil(float(meta["seconds"]) / 60),
                                day, week, kind, number(meta["fit"]), stop - start, start, stop,
                                active[stamp, whale], number(t["uneven"]), number(t["steady"]), number(t["interval"])))
    return files, result


def classify(tracks, sperm=False, fit=70, steady=60, complete=False, show=False):
    kept, rejected = defaultdict(list), set()
    failures = Counter(dict.fromkeys(("kind", "fit", "uneven", "steady", "interval", "minutes"), 0))
    for t in tracks:
        for name, ok in (("kind", t.kind == "sperm" if sperm else t.kind != "other"),
                         ("fit", t.fit >= fit), ("uneven", 0.5 <= t.uneven < 10),
                         ("steady", t.steady >= steady), ("interval", t.interval > 0), ("minutes", t.minutes)):
            if not ok:
                failures[name] += 1
                rejected.add(t.key)
                break
        else:
            kept[t.key].append(t)
    cases = []
    for key, group in kept.items():
        if complete and key in rejected:
            continue
        for a in group:
            others = [b for b in group if a is not b]
            if not others:
                label = "solo"
            elif any(a.minutes & b.minutes for b in others):
                label = "shared"
            elif any(a.start < b.stop and b.start < a.stop for b in others):
                label = "separate only"
            else:
                label = "disjoint"
            cases.append(Case(a, len(group), label))
    if show:
        print("Coastal track rows:", len(tracks), "first failures", dict(failures), "kept", len(cases))
        print("  dates", min(c.track.day for c in cases), "to", max(c.track.day for c in cases),
              "UTC dates", len({c.track.day for c in cases}), "deployments", len({c.track.recorder for c in cases}))
        for n in (1, 2, 3):
            print(f"  N={'3+' if n == 3 else n}", dict(Counter(c.group for c in cases if min(c.n, 3) == n)))
    return cases


def percent(beta):
    return 100 * np.expm1(beta)


def center(values, cell):
    return values - (np.bincount(cell, values) / np.maximum(1, np.bincount(cell)))[cell]


def slope(label, items):
    count = Counter(k for _, k, _ in items)
    group = np.unique([r for r, _, _ in items], return_inverse=True)[1]
    x = center(np.log2([count[k] for _, k, _ in items]), group)
    y = center(np.log([v for _, _, v in items]), group)
    effect = percent((x @ y) / (x @ x))
    print(f"{label:17} tracks={len(items)} recordings={len(count)} slope={effect:+.4f}%")
    return effect


def bridge(old, files, cases):
    fresh = [(t.recorder, t.key, t.interval) for t, _, _ in cases]
    before, after = (Counter(k for _, k, _ in sample) for sample in (old, fresh))
    common = before.keys() & after.keys()
    print(f"Old even keys absent from new recordings={len(before.keys() - files)}, "
          f"without a retained track there={len((before.keys() & files) - common)}")
    print(f"New eligible keys absent from old even={len(after.keys() - common)}, "
          f"common={len(common)}, unequal counts={sum(before[k] != after[k] for k in common)}")
    slope("new", fresh)
    for name, sample in (("old even", old), ("new", fresh)):
        slope(name + " common", [row for row in sample if row[1] in common])
    return common


def compare(label, cases, exposed="disjoint", control="solo", n=2, match="duration", primary=False):
    """Match before pooling. Refit cell means with each week or station omitted."""
    cells = defaultdict(list)
    for t, count, group in cases:
        if exposed == "separate" and group in ("disjoint", "separate only"):
            group = "separate"
        if group not in (control, exposed) or (group != "solo" and n and count != n):
            continue
        key = {"deployment": t.recorder, "duration": (t.recorder, t.length, t.span),
               "day": (t.recorder, t.length, t.span, t.day), "recording": t.key,
               "recording+span": (t.key, t.span)}[match]
        cells[key].append((t, group == exposed))
    both = [v for v in cells.values() if len({flag for t, flag in v}) == 2]
    sample = [(i, t, flag) for i, v in enumerate(both) for t, flag in v]
    if not sample:
        print(label, "no support")
        return
    ids, tracks, flags = zip(*sample)
    groups = np.array(ids)
    x = np.array(flags, float)
    y = np.log([t.interval for t in tracks])
    week_names, week = np.unique(["%d-W%02d" % t.week for t in tracks], return_inverse=True)
    site = np.array([t.key[0] for t in tracks])

    def fit(mask):
        z = center(x[mask], groups[mask])
        if not z.any():
            return np.nan
        return (z @ center(y[mask], groups[mask])) / (z @ z)

    b = fit(slice(None))
    w = len(week_names)
    deleted = np.array([fit(week != k) for k in range(w)])
    se = np.sqrt((w - 1) / w * np.sum((deleted - deleted.mean()) ** 2))
    lo, hi = percent(b + np.array([-1.96, 1.96]) * se)
    omissions = {s: percent(fit(site != s)) for s in sorted(set(site))}
    print(f"{label:23} exposed/control={sum(flags)}/{len(flags)-sum(flags)} "
          f"files={len({t.key for t in tracks})} dates={len({t.day for t in tracks})} "
          f"weeks={w} cells={len(both)} stations={len(omissions)} "
          f"{percent(b):+.4f}% [{lo:+.4f},{hi:+.4f}]")
    if primary:
        print("  supported by station, exposed/control", *(
            f"{s}={sum(x[site == s]):.0f}/{sum(1-x[site == s]):.0f}" for s in omissions))
        print("  omit station", *(f"{s}={v:+.4f}" for s, v in omissions.items()))
        counts = Counter(week)
        k = max(counts, key=lambda i: (counts[i], -i))
        print(f"  omit week range [{percent(min(deleted)):+.4f},{percent(max(deleted)):+.4f}] "
              f"largest {week_names[k]} n={counts[k]} omitted={percent(deleted[k]):+.4f}")
        if w < 20 or len(omissions) < 2 or not np.isfinite([hi, *omissions.values()]).all():
            verdict = "insufficient support"
        elif b >= 0:
            verdict = "direction failed"
        elif hi < 0 and max(omissions.values()) < 0:
            verdict = "retained"
        else:
            verdict = "inconclusive"
        print("  verdict:", verdict)


def common_mix(cases):
    """Post hoc. All contrasts refer to the same distribution of disjoint tracks."""
    labels = ("solo", "disjoint", "shared")
    cells = defaultdict(list)
    for t, n, group in cases:
        if n <= 2 and group in labels:
            cells[t.recorder, t.length, t.span].append((labels.index(group), t.week, math.log(t.interval)))
    cells = {k: v for k, v in cells.items() if len({g for g, w, y in v}) == 3}
    weeks = sorted({w for v in cells.values() for g, w, y in v})
    totals = Counter(g for v in cells.values() for g, w, y in v)
    print("Post hoc, common mix:", len(cells), "cells", len(weeks), "weeks", *(
        f"{name}={totals[i]}" for i, name in enumerate(labels)))

    def estimate(omit=None):
        sums, weight = np.zeros(3), 0
        for v in cells.values():
            groups = [[y for g, w, y in v if w != omit and g == j] for j in range(3)]
            if all(groups):
                count = len(groups[1])
                sums += count * np.array([np.mean(group) for group in groups])
                weight += count
        solo, disjoint, shared = sums / weight
        return np.array([disjoint - solo, shared - solo, shared - disjoint])

    effects = estimate()
    deletes = np.array([estimate(w) for w in weeks])
    se = deletes.std(axis=0) * np.sqrt(len(weeks) - 1)
    for i, label in enumerate(("disjoint vs solo", "shared vs solo", "shared vs disjoint")):
        lo, hi = percent(effects[i] + np.array([-1.96, 1.96]) * se[i])
        print(f"  {label} {percent(effects[i]):+.4f}% [{lo:+.4f},{hi:+.4f}]")
    largest = min(cells, key=lambda k: (-sum(g == 1 for g, w, y in cells[k]), k))
    print("  largest cell (recorder, ceil minutes, duration s)", largest)
    for i, label in enumerate(labels):
        values = [y for g, w, y in cells[largest] if g == i]
        print(f"    {label} n={len(values)} geometric mean={np.exp(np.mean(values)):.4f}s")


def main():
    verify()
    all_rows, old = old_tracks()
    for label, items, expected, target in (("old", all_rows, 8459, -2.3), ("old even", old, 7193, -2.6)):
        if len(items) != expected or round(slope(label, items), 1) != target:
            raise ValueError("Reconcile T-2564 before proceeding")
    dates = [k[2][:8] for _, k, _ in all_rows]
    print("Old coastal dates", min(dates), "to", max(dates))
    files, tracks = new_tracks()
    cases = classify(tracks, show=True)
    common = bridge(old, files, cases)
    compare("disjoint vs solo", cases, primary=True)
    compare("separate vs solo", cases, "separate")
    compare("shared vs solo", cases, "shared")
    compare("shared vs disjoint", cases, "shared", "disjoint")
    compare("disjoint any N vs solo", cases, n=None)
    for match in ("recording", "recording+span"):
        compare(match, cases, "shared", "disjoint", n=None, match=match)
    for match in ("deployment", "day"):
        compare(match, cases, match=match)
    compare("common recordings", [c for c in cases if c.track.key in common])
    for label, options in (("sperm days", dict(sperm=True)), ("fit >=90", dict(fit=90)),
                           ("steady >=120", dict(steady=120)), ("no rejected tracks", dict(complete=True))):
        compare(label, classify(tracks, **options))
    common_mix(cases)
    print("Post hoc, omit AEON Wilmington AMAR371")
    adeon = [c for c in cases if c.track.recorder != "WIL2020-371"]
    slope("ADEON only", [(t.recorder, t.key, t.interval) for t, _, _ in adeon])
    compare("ADEON disjoint vs solo", adeon)


if __name__ == "__main__":
    main()
