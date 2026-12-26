"""Independent check of the primary crowd-overlap contrast from pinned summaries."""
import csv
import gzip
import hashlib
import math
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import mean

STATIONS = tuple("BLE CHB HAT JAX SAV VAC WIL".split())


def rows(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as stream:
        yield from csv.DictReader(stream)


def verify(old, new):
    files = [old / "atlantic.csv.gz", old / "atlantic-even.csv.gz",
             new / "recorders.csv", new / "days.csv"]
    for folder in ("recordings", "minutes", "whales"):
        files.extend(p for p in (new / folder).glob("*.csv.gz") if p.name.startswith(STATIONS))
    digest = hashlib.sha256()
    for path in sorted(files):
        digest.update(path.read_bytes())
    if len(files) != 88 or digest.hexdigest() not in {
        "ae2d2d75f36db87a8254e5b8d6bf124110fe4a165685b04759dc9c521453296a",  # original
        "ee73cdcbacd4bb567f10d803d644dcbd3871d0d724a25663636aa280e4685374",  # T-3158
    }:
        raise ValueError("Input version mismatch")


def pct(beta):
    return 100 * math.expm1(beta)


def baseline(records, deployment=None):
    groups = defaultdict(list)
    for (station, amar, start), values in records.items():
        for y in values:
            recorder = deployment[station, amar, start] if deployment else (station, amar)
            groups[recorder].append((math.log2(len(values)), y))
    xx = xy = 0.
    for group in groups.values():
        xbar, ybar = map(mean, zip(*group))
        for x, y in group:
            xx += (x-xbar)**2
            xy += (x-xbar)*(y-ybar)
    return sum(map(len, records.values())), pct(xy / xx)


def bridge(old):
    full, even = defaultdict(list), defaultdict(list)
    for a, b in zip(rows(old / "atlantic.csv.gz"), rows(old / "atlantic-even.csv.gz"), strict=True):
        assert a["recording"] == b["recording"]
        if a["region"] == "Off Virginia to Florida":
            amar, start = a["recording"].split(".")
            assert a["recorder"][3:] == amar
            key = a["recorder"][:3].upper(), amar, start
            y = math.log(float(a["interval"]))
            full[key].append(y)
            if float(b["unevenness"]) < .10:
                even[key].append(y)
    for table, count, slope in [(full, 8459, -2.3), (even, 7193, -2.6)]:
        n, value = baseline(table)
        print("old", n, len(table), value)
        if n != count or round(value, 1) != slope:
            raise ValueError("Bridge differs")
    return even


def tracks(new, deployment):
    days = {}
    for row in rows(new / "days.csv"):
        key = row["recorder"], row["day"]
        assert key not in days
        days[key] = row["kind"]
    seen, cuts = set(), Counter()
    for meta in rows(new / "recorders.csv"):
        dep = meta["recorder"]
        if not dep.startswith(STATIONS):
            continue
        def table(folder):
            return rows(new / folder / (dep + ".csv.gz"))
        windows = {}
        recordings = list(table("recordings"))
        for rec in recordings:
            start = rec["recording"]
            key = dep[:3], meta["amar"], start
            assert key not in seen
            seen.add(key)
            deployment[key] = dep
            windows[start] = []
        active = defaultdict(set)
        unique = set()
        for r in table("minutes"):
            track = r["recording"], r["whale"]
            pair = track, int(r["minute"])
            assert pair not in unique
            unique.add(pair)
            if float(r["clicks"] or "nan") > 0:
                active[track].add(pair[1])
        known = set()
        for r in table("whales"):
            track = r["recording"], r["whale"]
            assert track not in known
            known.add(track)
            windows[track[0]].append(r)
        assert all(track in known for track, minute in unique)
        for rec in recordings:
            start = rec["recording"]
            assert len(windows[start]) == int(rec["whales"])
            retained = []
            for r in windows[start]:
                def number(field):
                    return float(r[field] or "nan")
                if days[dep, start[:8]] == "other":
                    cuts["day"] += 1
                elif not float(rec["fit"] or "nan") >= 70:
                    cuts["fit"] += 1
                elif not .5 <= number("uneven") < 10:
                    cuts["uneven"] += 1
                elif not number("steady") >= 60:
                    cuts["steady"] += 1
                elif not number("interval") > 0:
                    cuts["interval"] += 1
                elif not active[start, r["whale"]]:
                    cuts["minutes"] += 1
                else:
                    retained.append((int(r["first"])-30, int(r["last"])+30,
                                     math.log(number("interval")), active[start, r["whale"]]))
            if retained:
                yield dep, start, math.ceil(float(rec["seconds"])/60), retained
    print("recordings, exclusions", len(seen), cuts)


def fit(sample, report=False):
    cells = defaultdict(lambda: [[], []])
    for dep, start, length, duration, company, y in sample:
        cells[dep, length, duration][company].append((start, y))
    effects, supported = [], []
    for (dep, length, duration), (solo, pair) in cells.items():
        if solo and pair:
            weight = len(solo)*len(pair)/(len(solo)+len(pair))
            delta = mean(y for t, y in pair) - mean(y for t, y in solo)
            effects.append((weight, delta))
            supported.extend((dep, t) for t, y in solo+pair)
    if report:
        print("cells, tracks, recordings, dates", len(effects), len(supported),
              len(set(supported)), len({t[:8] for dep, t in supported}))
    return sum(w*d for w, d in effects) / sum(w for w, d in effects), supported


def week(t):
    return date.fromisoformat(t[:8]).isocalendar()[:2]


def main(root):
    old, new = root / "experiments/crowd-pace", root / "experiments/whale-minutes"
    verify(old, new)
    even = bridge(old)
    deployment, current, sample = {}, {}, []
    for dep, start, length, retained in tracks(new, deployment):
        current[dep, start] = [t[2] for t in retained]
        if len(retained) == 1:
            company = False
        elif (len(retained) == 2 and retained[0][3].isdisjoint(retained[1][3])
              and min(t[1] for t in retained) <= max(t[0] for t in retained)):
            company = True
        else:
            continue
        for left, right, y, _ in retained:
            sample.append((dep, start, length, right-left, company, y))
    modern = {k: current[v, k[2]] for k, v in deployment.items() if (v, k[2]) in current}
    common = sorted(modern.keys() & even.keys())
    print("new", len(modern), baseline(modern, deployment))
    print("old only, new only, common, changed", len(even)-len(common), len(modern)-len(common),
          len(common), sum(len(even[k]) != len(modern[k]) for k in common))
    print("common old/new", baseline({k: even[k] for k in common}),
          baseline({k: modern[k] for k in common}, deployment))
    beta, supported = fit(sample, True)
    weeks = sorted({week(t) for dep, t in supported})
    print("weeks, estimate", len(weeks), pct(beta))
    deleted = [fit([row for row in sample if week(row[1]) != w])[0] for w in weeks]
    center = mean(deleted)
    se = math.sqrt((len(weeks)-1)/len(weeks)*sum((x-center)**2 for x in deleted))
    print("week range", pct(min(deleted)), pct(max(deleted)), "SE (log)", se,
          "limits", pct(beta-1.96*se), pct(beta+1.96*se))
    for station in STATIONS:
        print("omit", station, pct(fit([row for row in sample if not row[0].startswith(station)])[0]))
    adeon = [row for row in sample if row[0] != "WIL2020-371"]
    print("ADEON only", baseline({k: v for k, v in modern.items() if deployment[k] != "WIL2020-371"},
                                 deployment), "disjoint", pct(fit(adeon)[0]))


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parents[2])
    main(parser.parse_args().root)
