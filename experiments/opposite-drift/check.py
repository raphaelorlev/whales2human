import argparse
import csv
import gzip
import math
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from itertools import permutations
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1] / "whale-minutes"


def rows(path):
    with gzip.open(path, "rt") as f:
        yield from csv.DictReader(f)


def bearing(x):
    return int(Decimal(x["bearing"]) * 10)


def change(first, last):
    d = bearing(last) - bearing(first)
    return d + 3600 if d < -1800 else d - 3600 if d >= 1800 else d


def direction(d):
    return 0 if not d else int(math.copysign(1, d))


def gaps(u, v):
    return [abs(change(r, s)) for r, s in zip(u, v)]


def compare(r, a, b, others, past, end, reverse):
    for k, expected in (("A", a), ("db", change(*past[b])), ("da", change(*past[a])),
                        ("gap", min(gaps(past[a], past[b])))):
        assert int(r[k]) == expected
    assert list(map(int, r["others"].split())) == sorted(others)
    terms = [direction(change(*past[c])) * math.cos(math.pi * change(past[b][1], past[c][1]) / 1800)
             for c in others]
    h = sum(terms) / max(len(terms), 1)
    u, v = direction(change(*past[b])), direction(change(*past[a]))
    vote = -v if reverse else v
    p = (10 + 2 * u + h) / 20
    fields = dict(own=.5 + u / 10, vote=vote, h=h, base=p, adjusted=p + vote / 20, rotation=p + v / 20)
    if b in end:
        d = change(*end[b])
        y = .5 * (1 + direction(d))
        fields.update(dy=d, y=y, gain=vote * (y - p) / 10 - .0025)
        if reverse and a in end and min(gaps(end[a], end[b])) >= 1350 and change(*end[a]):
            fields.update(forward=vote * (y - fields["own"]) / 10 - .0025,
                          backward=direction(change(*end[a])) * (direction(d) - 5 * u) / 100 - .0025)
    for k, val in fields.items():
        assert abs(float(r[k]) - val) < 1e-12, (r, k, val)
    for k in ("gain", "forward", "backward", "y", "dy"):
        assert bool(r[k]) == (k in fields)


def verify(saved):
    with (ROOT / "days.csv").open() as f:
        kind = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader(f)}
    crossings = set()
    for path in sorted((ROOT / "minutes").glob("*.csv.gz")):
        rec = path.name[:-7]
        usable = defaultdict(dict)
        for r in rows(path):
            if int(r["clicks"]) >= 15:
                usable[r["recording"], int(r["minute"])][int(r["whale"])] = r
        for f in rows(ROOT / "recordings" / path.name):
            name, length = f["recording"], int(f["seconds"])
            if int(f["whales"]) < 2:
                continue
            if int(f["fit"] or -1) < 70 or kind[rec, name[:8]] == "other":
                continue
            for m in range(0, length // 60 - 3, 4):
                def join(t):
                    x, y = usable[name, t], usable[name, t + 1]
                    return {k: (x[k], y[k]) for k in x.keys() & y.keys()}
                past, end = join(m), join(m + 2)
                choices = defaultdict(list)
                for b, a in permutations(past, 2):
                    if change(*past[a]) == 0:
                        continue
                    lo, hi = sorted(gaps(past[a], past[b]))
                    if lo >= 1350:
                        choices[b, "opposite"].append((lo, -a))
                    elif lo >= 150 and hi <= 450:
                        choices[b, "same"].append((-hi, -a))
                for (b, side), options in choices.items():
                    a = -max(options)[1]
                    key = (rec, name, str(m), str(b), side)
                    r = saved.pop(key)
                    assert r["kind"] == kind[rec, name[:8]] and r["date"] == name[:8]
                    cs = [c for c in past if min(gaps(past[c], past[b]) + gaps(past[c], past[a])) >= 150]
                    compare(r, a, b, cs, past, end, side == "opposite")
                    start = datetime.strptime(name, "%Y%m%dT%H%M%SZ")
                    if b in end and side == "opposite" and (start + timedelta(seconds=length)).day != start.day:
                        crossings.add((rec, name))
    assert not saved
    print("files crossing midnight", sorted(crossings))


def weights(group, gap=1):
    by_day = Counter(r["date"] for r in group)
    prev, first, blocks = 0, None, {}
    for date in sorted(by_day):
        when = datetime.strptime(date, "%Y%m%d").date().toordinal()
        if when - prev > gap:
            first = date
        blocks[date], prev = first, when
    days = Counter(blocks.values())
    if gap == 1:
        assert all(blocks[r["date"]] == r["block"] for r in group)
    return [1 / (len(days) * days[blocks[r["date"]]] * by_day[r["date"]]) for r in group]


def gain(r, v):
    return v * (float(r["y"]) - float(r["base"])) / 10 - (v / 20)**2


def show(label, group):
    w = weights(group)
    value = sum(k * float(r["gain"]) for r, k in zip(group, w))
    print(label, len(group), len({r["block"] for r in group}), round(value, 7))


def extra(group):
    w = weights(group)
    own = [direction(int(r["db"])) for r in group]
    votes = [int(r["vote"]) for r in group]
    actual = sum(k * gain(r, v) for r, k, v in zip(group, w, votes))
    persist = sum(k * gain(r, v) for r, k, v in zip(group, w, own))
    print("gain actual, extra self, difference", actual, persist, actual - persist)
    print("up to three days", sum(k * float(r["gain"]) for k, r in zip(weights(group, 3), group)))
    groups = defaultdict(list)
    for i, r in enumerate(group):
        groups[r["recorder"], own[i]].append(i)
    print("can vary", sum(len(ids) for ids in groups.values() if len({votes[i] for i in ids}) == 2))
    rng = random.Random(3245)
    draws = []
    for _ in range(2000):
        trial = 0.
        for key in sorted(groups):
            ids = groups[key]
            s = [votes[i] for i in ids]
            rng.shuffle(s)
            trial += sum(w[i] * gain(group[i], v) for i, v in zip(ids, s))
        draws.append(trial)
    draws.sort()
    print("shuffle", mean(draws), draws[49], draws[1949], sum(x >= actual - 1e-12 for x in draws))
    for relation in (-1, 0, 1):
        sub = [r for r, a, b in zip(group, votes, own) if a * b == relation]
        print("relation, rows, blocks, gain, direction vs vote", relation, len(sub),
              len({r["block"] for r in sub}), mean_over_existing(sub),
              Counter(direction(int(r["dy"])) * int(r["vote"]) for r in sub))
    def choice(x):
        return 0 if abs(x - .5) <= 1e-12 else direction(x - .5)
    print("base to across", sorted(Counter((choice(float(r["base"])), choice(float(r["adjusted"])))
                                           for r in group).items()))
    for r in group:
        before, after = choice(float(r["base"])), choice(float(r["adjusted"]))
        if before * after < 0:
            print("reversal", r["recorder"], r["file"], r["minute"], r["B"], r["A"],
                  r["db"], before, after, direction(int(r["dy"])))
    for rec in sorted({r["recorder"] for r in group}):
        section = [r for r in group if r["recorder"] == rec]
        print(rec, len(section), mean_over_existing(section))
    for panel in ("ADEON", "AEON"):
        part = [r for r in group if r["archive"] == panel]
        most = Counter(r["block"] for r in part).most_common(1)[0]
        print(panel, most, mean_over_existing([r for r in part if r["block"] != most[0]]))


def mean_over_existing(group):
    cells = defaultdict(list)
    for r in group:
        cells[r["block"], r["date"]].append(float(r["gain"]))
    blocks = defaultdict(list)
    for (b, date), values in cells.items():
        blocks[b].append(mean(values))
    return mean(map(mean, blocks.values()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    with args.rows.open() as f:
        data = list(csv.DictReader(f))
    saved = {tuple(r[k] for k in ("recorder", "file", "minute", "B", "side")): r for r in data}
    assert len(saved) == len(data)
    verify(saved)
    print("checked", len(data))
    for side in ("opposite", "same"):
        issued = [r for r in data if r["side"] == side]
        group = [r for r in issued if r["y"]]
        for sample in (issued, group):
            print("rows, local B, chunks, files, dates", len(sample),
                  len({(r["recorder"], r["file"], r["B"]) for r in sample}),
                  len({(r["recorder"], r["file"], r["minute"]) for r in sample}),
                  len({(r["recorder"], r["file"]) for r in sample}), len({r["date"] for r in sample}))
        show(side, group)
        if side == "opposite":
            by_block = defaultdict(list)
            for r in group:
                by_block[r["block"]].append(r)
            wins = sum(mean_over_existing(g) > 1e-12 for g in by_block.values())
            n = len(by_block)
            print("wins, p", wins, 1 - sum(math.comb(n, k) for k in range(wins)) / 2**n)
            extra(group)


if __name__ == "__main__":
    main()
