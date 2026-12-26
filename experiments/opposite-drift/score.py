import argparse
import csv
import gzip
import hashlib
import math
import random
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"


def table(name, recorder=None):
    if recorder is None:
        with (DATA / (name + ".csv")).open() as f:
            yield from csv.DictReader(f)
    else:
        with gzip.open(DATA / name / (recorder + ".csv.gz"), "rt") as f:
            yield from csv.DictReader(f)


def delta(x, y):
    return (y - x + 1800) % 3600 - 1800


def sign(x):
    return (x > 0) - (x < 0)


def distance(x, y):
    return [abs(delta(a, b)) for a, b in zip(x, y)]


def forecasts(chunk):
    history = {i: (v[0], v[1]) for i, v in chunk.items() if 0 in v and 1 in v}
    drifts = {i: delta(*pair) for i, pair in history.items()}
    for b, angles in sorted(history.items()):
        apart = {a: distance(angles, other) for a, other in history.items() if a != b}
        for side in ("opposite", "same"):
            opposite = side == "opposite"
            ranks = []
            for a, gaps in apart.items():
                if drifts[a] == 0:
                    continue
                if opposite and min(gaps) >= 1350:
                    ranks.append((-min(gaps), a))
                if not opposite and 150 <= min(gaps) and max(gaps) <= 450:
                    ranks.append((max(gaps), a))
            if not ranks:
                continue
            _, a = min(ranks)
            rest = [c for c in sorted(apart) if c != a and min(apart[c]) >= 150
                    and min(distance(history[c], history[a])) >= 150]
            h = fmean(sign(drifts[c]) * math.cos(math.radians((history[c][1] - angles[1]) / 10))
                      for c in rest) if rest else 0.
            own = .5 + .10 * sign(drifts[b])
            base = own + .05 * h
            vote = (-1 if opposite else 1) * sign(drifts[a])
            yield dict(side=side, B=b, A=a, db=drifts[b], da=drifts[a],
                       gap=min(apart[a]), others=" ".join(map(str, rest)), h=h, vote=vote,
                       own=own, base=base, adjusted=base + .05 * vote, rotation=base + .05 * sign(drifts[a]))


def attach(row, chunk):
    a, b = chunk[row["A"]], chunk[row["B"]]
    row.update(dy=None, y=None, gain=None, forward=None, backward=None, block=None)
    if 2 not in b or 3 not in b:
        return
    dy = delta(b[2], b[3])
    y = (1 + sign(dy)) / 2
    gain = (y - row["base"])**2 - (y - row["adjusted"])**2
    row.update(dy=dy, y=y, gain=gain)
    if row["side"] == "opposite" and 2 in a and 3 in a:
        if min(abs(delta(a[k], b[k])) for k in (2, 3)) >= 1350 and delta(a[2], a[3]):
            past = (1 + sign(-row["db"])) / 2
            reverse = .5 - .10 * sign(dy)
            guess = reverse + .05 * sign(delta(a[2], a[3]))
            row.update(forward=alone(row), backward=(past - reverse)**2 - (past - guess)**2)


def alone(r):
    return (r["y"] - r["own"])**2 - (r["y"] - r["own"] - .05 * r["vote"])**2


def collect():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((HERE.parents[1] / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    days = {(r["recorder"], r["day"]): r["kind"] for r in table("days")}
    counts = Counter()
    rows = []
    for device in table("recorders"):
        rec = device["recorder"]
        archive = "AEON" if rec.startswith(("20", "AE2")) else "ADEON"
        files = {r["recording"]: r for r in table("recordings", rec)}
        chunks = defaultdict(lambda: defaultdict(dict))
        for r in table("minutes", rec):
            f, w = r["recording"], int(r["whale"])
            start, slot = divmod(int(r["minute"]), 4)
            counts["minute rows"] += 1
            if days[rec, f[:8]] == "other":
                counts["other"] += 1
            elif int(files[f]["fit"] or 0) < 70:
                counts["fit"] += 1
            elif int(files[f]["seconds"]) < 240 * (start + 1):
                counts["short chunk"] += 1
            elif int(r["clicks"]) < 15:
                counts["few clicks"] += 1
            else:
                assert slot not in chunks[f, start][w]
                chunks[f, start][w][slot] = round(10 * float(r["bearing"]))
        for (f, start), chunk in sorted(chunks.items()):
            prefix = {w: {t: v for t, v in x.items() if t < 2}
                      for w, x in chunk.items() if 0 in x or 1 in x}
            frozen = list(forecasts(prefix))
            counts["two early minutes"] += sum(len(x) == 2 for x in prefix.values())
            assert frozen == list(forecasts(chunk))
            planted = {w: dict(x) for w, x in prefix.items()}
            for x in planted.values():
                x.update({2: 100, 3: -100})
            planted[-1] = {2: 0, 3: 0}
            assert frozen == list(forecasts(planted))
            for forecast in frozen:
                row = dict(archive=archive, recorder=rec, file=f, date=f[:8], minute=start * 4,
                           kind=days[rec, f[:8]], **forecast)
                attach(row, chunk)
                rows.append(row)
    print(counts)
    return rows


def labels(rows):
    previous = -1
    result = {}
    for date in sorted({r["date"] for r in rows}):
        day = datetime.strptime(date, "%Y%m%d").toordinal()
        if day > previous + 1:
            block = date
        result[date] = block
        previous = day
    return result


def means(rows, fn, groups=None):
    dates, blocks = defaultdict(list), defaultdict(list)
    for r in rows:
        dates[r["date"]].append(fn(r))
    if groups is None:
        groups = {r["date"]: r["block"] for r in rows}
    for date in sorted(dates):
        blocks[groups[date]].append(fmean(dates[date]))
    return {k: fmean(v) for k, v in blocks.items()}


def numbers(*values):
    return " ".join(f"{v:.7f}" for v in values)


def summary(name, rows):
    gains = means(rows, lambda r: r["gain"])
    gain = fmean(gains.values())
    losses = [fmean(means(rows, lambda r: (r["y"] - r[key])**2).values())
              for key in ("own", "base", "adjusted", "rotation")]
    print(name, len(rows), len({(r["recorder"], r["file"]) for r in rows}),
          len({r["date"] for r in rows}), len(gains), sum(v > 1e-12 for v in gains.values()),
          numbers(*losses, gain, fmean(means(rows, alone).values())))
    return gain


def tail(n, k, p):
    return sum(math.comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k, n + 1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    rows = collect()
    issued = [r for r in rows if r["side"] == "opposite"]
    test = [r for r in issued if r["y"] is not None]
    same = [r for r in rows if r["side"] == "same" and r["y"] is not None]
    for group in (test, same):
        by_date = labels(group)
        for r in group:
            r["block"] = by_date[r["date"]]
    print("issued", Counter(r["side"] for r in rows))
    print("archive, vote, agreement, covered", sorted(Counter(
        (r["archive"], r["vote"], r["vote"] * sign(r["db"]), r["y"] is not None)
        for r in issued).items()))
    print("rows files dates blocks wins own base adjusted rotation gain gain_without_context")
    avg = summary("main", test)
    panels = [summary(name, [r for r in test if r["archive"] == name]) for name in ("ADEON", "AEON")]
    summary("sperm", [r for r in test if r["kind"] == "sperm"])
    summary("150 degrees", [r for r in test if r["gap"] >= 1500])
    summary("1 degree", [r for r in test if abs(r["da"]) >= 10])
    summary("other tracks", [r for r in test if r["others"]])
    summary("same side", same)
    paired = [r for r in test if r["forward"] is not None]
    print("reverse subset", len(paired), len({r["block"] for r in paired}),
          numbers(*(fmean(means(paired, lambda r: r[k]).values()) for k in ("forward", "backward"))))
    groups = labels(issued)
    for bound in (min, max):
        def extreme(r):
            if r["gain"] is not None:
                return r["gain"]
            return bound((y - r["base"])**2 - (y - r["adjusted"])**2 for y in (0, 1))
        print("all issued", bound.__name__, numbers(fmean(means(issued, extreme, groups).values())))
    gains = means(test, lambda r: r["gain"])
    counts = Counter(r["block"] for r in test)
    for k, v in gains.items():
        print(k, counts[k], numbers(v))
    values = list(gains.values())
    n, wins = len(values), sum(v > 1e-12 for v in values)
    p = tail(n, wins, .5)
    for size in (n, n - 1):
        need = next(k for k in range(size + 2) if tail(size, k, .5) <= .05)
        print("power", size, need, numbers(*(tail(size, need, q) for q in (.5, .6, .7))))
    rng = random.Random(2904)
    draws = sorted(fmean(rng.choices(values, k=n)) for _ in range(20000))
    drops = [(sum(values) - v) / (n - 1) for v in values]
    print("p, interval, drop one, row mean", numbers(p, draws[499], draws[19499],
                                                    min(drops), max(drops), fmean(r["gain"] for r in test)))
    print("wins losses ties, flat targets", Counter(0 if abs(r["gain"]) <= 1e-12 else sign(r["gain"])
                                                  for r in test), sum(r["dy"] == 0 for r in test))
    print("extremes", min(test, key=lambda r: r["gain"]), max(test, key=lambda r: r["gain"]))
    rotation = fmean(means(test, lambda r: (r["rotation"] - r["y"])**2 - (r["adjusted"] - r["y"])**2).values())
    if min(avg, *panels) <= 0:
        print("retire")
    else:
        print("candidate" if p <= .05 and draws[499] > 0 and rotation > 0 else "inconclusive")
    with args.rows.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
