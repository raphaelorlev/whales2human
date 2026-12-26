"""Retrospective test of click pace as a choice between hunting depths."""
import csv
import gzip
import hashlib
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"


def rows(table, recorder):
    with gzip.open(DATA / table / (recorder + ".csv.gz"), "rt") as source:
        yield from csv.DictReader(source)


def inputs():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((DATA / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong version of {name}")
    with (DATA / "days.csv").open() as source:
        kinds = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader(source)
                 if r["recorder"].startswith("BLE")}
    runs = {}
    last = None
    for day in sorted({d for _, d in kinds}):
        date = datetime.strptime(day, "%Y%m%d")
        if last is None or (date - last).days > 1:
            start = day
        runs[day] = start
        last = date
    return kinds, runs


def gap(a, b):
    delta = abs(round(10 * float(a["bearing"])) - round(10 * float(b["bearing"])))
    return min(delta, 3600 - delta)


def forecast(minutes, m, b, good):
    """Only track screens and minutes m-1 and m may enter."""
    now = minutes[m]
    prev = minutes.get(m - 1, {})
    valid = sorted(i for i, row in now.items() if i in good and row["depth"]
                   and row["interval"] and row["bearing"])
    if b not in valid:
        return "track or current data"
    if not prev.get(b, {}).get("depth"):
        return "no prior depth"
    valid.remove(b)
    if len(valid) < 2:
        return "too few companions"

    def separation(pair):
        return min(gap(now[i], now[j]) for i, j in combinations((*pair, b), 2))

    pair = max(combinations(valid, 2), key=separation)
    angle = separation(pair)
    if angle < 200:
        return "angle"
    a, c = sorted(pair, key=lambda i: float(now[i]["interval"]))
    if float(now[a]["interval"]) == float(now[c]["interval"]):
        return "pace tie"
    x, y, z = (int(now[i]["depth"]) for i in (a, b, c))
    change = y - int(prev[b]["depth"])
    h = y + change
    fast, slow = (h + max(-10, min(10, d - h)) for d in (x, z))
    p, q = (prev.get(i, {}).get("interval") for i in (a, c))
    switch = float(p) > float(q) if p and q and float(p) != float(q) else None
    # Post hoc rivals: prior movement before the cue minute, and B's own pace.
    older = minutes.get(m-2, {}).get(b, {}).get("depth")
    last = int(prev[b]["depth"])
    before = (last-int(older)) * (x-last) > 0 if older else None
    i, j, k = (round(1000*float(now[w]["interval"])) for w in (a, b, c))
    closer = fast if j-i < k-j else slow if j-i > k-j else (fast+slow)/2
    return dict(B=b, A=a, C=c, angle=angle / 10, toward=change * (x-y) > 0,
                before=before, closer=closer,
                order="deeper" if x > z else "shallower" if x < z else "tie",
                switch=switch, history=h, fast=fast, slow=slow, deeper=max(fast, slow),
                equal=(fast+slow)/2, prior=None if switch is None else slow if switch else fast)


def cases(counts):
    kinds, runs = inputs()
    for rec in sorted({r for r, _ in kinds}):
        files = {r["recording"]: r for r in rows("recordings", rec)}
        good = defaultdict(set)
        for r in rows("whales", rec):
            if int(r["steady"]) >= 60 and .5 <= float(r["uneven"] or 0) < 10:
                good[r["recording"]].add(int(r["whale"]))
        tables = defaultdict(lambda: defaultdict(dict))
        for r in rows("minutes", rec):
            tables[r["recording"]][int(r["minute"])][int(r["whale"])] = r
        for stamp, minutes in sorted(tables.items()):
            info = files[stamp]
            seconds = int(info["seconds"])
            kind = kinds[rec, stamp[:8]]
            for m, now in sorted(minutes.items()):
                if kind == "other" or float(info["fit"] or 0) < 70 or seconds < 60*(m+1):
                    counts["file, day or short minute"] += len(now)
                    continue
                prefix = {k: v for k, v in minutes.items() if k <= m}
                for b in sorted(now):
                    f = forecast(prefix, m, b, good[stamp])
                    assert f == forecast(minutes, m, b, good[stamp])
                    if isinstance(f, str):
                        counts[f] += 1
                        continue
                    target = minutes.get(m+2, {}).get(b, {}).get("depth")
                    state = ("short file" if seconds < 60*(m+3) else
                             "missing depth" if not target else "scored")
                    counts[f["order"] + " " + state] += 1
                    yield dict(run=runs[stamp[:8]], recorder=rec, file=stamp, minute=m,
                               kind=kind, **f, status=state,
                               target=int(target) if state == "scored" else None)


def group(data, *keys):
    parts = defaultdict(list)
    for row in data:
        parts[tuple(row[k] for k in keys)].append(row)
    return dict(sorted(parts.items()))


def summary(data, prior=False):
    """Mean over decisions, then files, then runs."""
    models = ["history", "equal", "fast", "slow", "deeper", "closer"] + (["prior"] if prior else [])
    runs = group(data, "run")

    def aggregate(key):
        def loss(row):
            if key == "ceiling":
                return abs(row["fast"] - row["equal"])
            return abs(row[key] - row["target"])
        return mean(mean(mean(map(loss, file)) for file in group(run, "recorder", "file").values())
                    for run in runs.values())

    result = {k: aggregate(k) for k in models + ["ceiling"]}
    result["saving"] = result["equal"] - result["fast"]
    return result


def display(label, data, prior=False):
    if not data:
        print(label, "empty")
        return {}
    scores = summary(data, prior)
    print(label, len(data), "rows", len(group(data, "run")), "runs",
          *(f"{k}={v:.6f}" for k, v in scores.items()))
    return scores


def main():
    counts = Counter()
    issued = list(cases(counts))
    if "--cases" in sys.argv:
        writer = csv.DictWriter(sys.stdout, fieldnames=issued[0].keys())
        writer.writeheader()
        writer.writerows(issued)
        return
    print("screen", sum(counts.values()), dict(counts))
    data = [r for r in issued if r["target"] is not None]
    for label, rows in [("issued", issued), ("scored", data)]:
        print(label, len(rows), "files", len(group(rows, "recorder", "file")),
              "tracks", len(group(rows, "recorder", "file", "B")),
              "runs", len(group(rows, "run")))
        print("dates", *sorted({r["file"][:8] for r in rows}))
    different = [r for r in data if r["fast"] != r["slow"]]
    print("differing", len(different), "in", len(group(different, "run")), "runs")
    gains = [abs(r["equal"]-r["target"]) - abs(r["fast"]-r["target"]) for r in data]
    print("wins ties losses", sum(g > 0 for g in gains), gains.count(0), sum(g < 0 for g in gains))
    display("total", data)
    by_run = group(data, "run")
    savings = []
    for (run,), subset in by_run.items():
        scores = display(run, subset)
        savings.append(scores["saving"])
        rest = summary([r for r in data if r["run"] != run])
        print(f"omit {run} saving={rest['saving']:.6f} ceiling={rest['ceiling']:.6f}")
    rng = random.Random(1581)
    draws = sorted(mean(rng.choices(savings, k=len(savings))) for _ in range(10000))
    print("95% interval", draws[249], draws[9749])
    for key in ["order", "toward"]:
        for (value,), subset in group(data, key).items():
            display(f"{key}={value}", subset)
    display("sperm", [r for r in data if r["kind"] == "sperm"])
    display("40 degrees", [r for r in data if r["angle"] >= 40])
    stale = [r for r in data if r["switch"] is not None]
    display("earlier available", stale, True)
    display("rank changed", [r for r in stale if r["switch"]], True)

    # Post hoc. Stress the two largest positive runs and the loss of follow-up.
    for value in (True, False, None):
        display(f"before={value}", [r for r in data if r["before"] is value])
    outside = [r for r in issued if any(not 0 <= r[k] <= 1500 for k in ("history","fast","slow"))]
    print("outside depth range", Counter(r["status"] for r in outside),
          "differing", sum(r["fast"] != r["slow"] for r in outside))
    top = sorted(by_run, key=lambda k: summary(by_run[k])["saving"])[-2:]
    print("two strongest runs", top)
    display("without both", [r for r in data if (r["run"],) not in top])
    print("equal row saving", mean(gains))
    for prediction in ["fast", "slow"]:
        # The two endpoints attain +/- half the gap in the absolute losses.
        completed = [r if r["target"] is not None else dict(r, target=r[prediction])
                     for r in issued]
        print("all issued, missing set to", prediction, "saving", summary(completed)["saving"])


if __name__ == "__main__":
    main()
