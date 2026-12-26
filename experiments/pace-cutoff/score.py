"""Reconstruct T-1171's pace forecast, then cut each track at issue time."""
import argparse
import hashlib
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations
from pathlib import Path
from statistics import median

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "beat-pace-trains.txt"
SHA = "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398"
DATES = ("2017-07-16", "2017-09-18", "2017-10-28")


def read():
    raw = TABLE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("unexpected T-1171 tracks")
    days = {date: {} for date in DATES}
    for line in raw.decode().splitlines():
        left, right = line.split("|")
        date, key, *ticks = left.split()
        times = np.cumsum(np.array(ticks, dtype=np.int64)) / 100000
        first, *ways = right.split()
        delay = {int(first) + i: int(x) / 20000 for i, x in enumerate(ways) if x != "-"}
        days[date][int(key)] = times, delay
    return days


def paces(times, j, mode):
    """Three bins ending at j. In 'closed', only the regularity flag sees later clicks."""
    t = 10 * (j + 1)
    n = len(times) if mode == "full" else times.searchsorted(t)
    x = np.diff(times[:n] if mode == "prefix" else times)
    groups = defaultdict(list)
    for k in range(times.searchsorted(t - 30), min(n - 1, times.searchsorted(t))):
        m = median(x[max(0, k - 5):k + 6])
        if 0.3 < m < 2 and abs(x[k] / m - 1) < 0.25:
            groups[int(times[k] // 10)].append(x[k])
    return {i: np.log(median(v)) for i, v in groups.items() if len(v) >= 5}


def copy(x, y):
    for shift in range(-25, 26):
        lo, hi = max(shift, 0), min(len(x), len(y) + shift)
        if hi - lo < 12:
            continue
        hits = np.flatnonzero(abs(x[lo:hi] - y[lo-shift:hi-shift]) < 0.0015)
        if np.any(hits[9:] - hits[:-9] < 12):
            return True
    return False


def changed(before, after):
    return any(x != y and (None in (x, y) or abs(x - y) > 1e-10)
               for x, y in zip(before, after, strict=True))


def audit(date, tracks):
    bins = defaultdict(list)
    for key, (times, _) in tracks.items():
        for j in np.unique((times // 10).astype(int)):
            bins[int(j)].append(key)

    @cache
    def pace(key, j, mode):
        times = tracks[key][0]
        values = paces(times, j, mode)
        if mode == "prefix":
            t = 10 * (j + 1)
            replaced = np.append(times[times < t], [t, t + 0.5])
            assert paces(replaced, j, mode) == values
        return values

    @cache
    def copied(a, b, t=None):
        def gaps(key):
            times = tracks[key][0]
            return np.diff(times if t is None else times[times < t])
        return copy(gaps(a), gaps(b))

    counts = Counter()
    # Post-score description of scale on rows retaining all four inputs.
    sizes = []
    b_changed = set()
    parent, issued = {}, {}
    for j, keys in sorted(bins.items()):
        t = 10 * (j + 1)
        scene = sum(j in pace(k, j, "prefix") for k in keys)
        for a, b in permutations(keys, 2):
            da, db = tracks[a][1], tracks[b][1]
            separation = [da[i] - db[i] for i in [j-1, j] if i in da and i in db]
            if not separation or abs(sum(separation) / len(separation)) < 0.5:
                continue

            def history(mode):
                return tuple(pace(k, j, mode).get(i) for k in [a, b] for i in [j-1, j])

            key = (date, t, a, b)
            for mode, rows in (("full", parent), ("prefix", issued)):
                h = history(mode)
                if None in h:
                    continue
                prev_a, now_a, prev_b, now_b = h
                if max(abs(now_a - prev_a), abs(now_b - prev_b)) > 0.3:
                    continue
                prefix = mode == "prefix"
                if prefix and min(tracks[k][0].searchsorted(t) for k in (a, b)) < 18:
                    counts["short"] += 1
                    continue
                if copied(a, b) and (not prefix or copied(a, b, t)):
                    counts[mode + "_copy"] += 1
                    continue
                arm = mode + ("_faster" if now_a < prev_a else "_other")
                counts[arm] += 1
                future = pace(b, j+1, mode).get(j+1)
                if future is None:
                    counts[arm + "_missing"] += 1
                    continue
                if abs(future - now_b) > 0.3:
                    counts[arm + "_jump"] += 1
                    continue
                older = pace(a, j, mode).get(j-2)
                lag = prev_a - older if older is not None else np.nan
                if abs(lag) > 0.3:
                    lag = np.nan
                rows[key] = (future - now_b, now_b - prev_b, now_b, now_a - prev_a, now_a,
                             scene, db[j] - db[j-1] if len(separation) == 2 else np.nan,
                             abs(sum(separation) / len(separation)), lag, prev_a)
                if prefix:
                    continue
                cut, closed = history("prefix"), history("closed")
                if None not in cut:
                    sizes.append(max(abs(np.exp(p) - np.exp(q)) for p, q in zip(h, cut)) * 1000)
                if changed(h[2:], cut[2:]):
                    b_changed.add((t, b))
                counts["changed"] += changed(h, cut)
                counts["unfinished"] += changed(h, closed)
                counts["reclassified"] += changed(closed, cut)
                counts["vanished"] += None in cut
                counts["A"] += changed(h[:2], cut[:2])
                counts["B"] += changed(h[2:], cut[2:])
                if changed(h, cut) and counts["changed"] == 1:
                    print("example", key, "seconds", *(tuple(None if p is None else
                          round(float(np.exp(p)), 6) for p in v) for v in (h, closed, cut)))
    print(date, len(tracks), "tracks", sum(len(t) for t, _ in tracks.values()), "clicks")
    for label, rows in [("parent", parent), ("prefix", issued)]:
        print(label, len(rows), "rows", len({(t, b) for _, t, a, b in rows}), "B times")
    print("lost", len(parent.keys() - issued.keys()), "new", len(issued.keys() - parent.keys()))
    print(dict(sorted(counts.items())))
    print("B times changed", len(b_changed), "complete rows", len(sizes),
          "median and p90 max difference (ms)", np.percentile(sizes, [50, 90]))
    return parent, issued


def evaluate(label, rows, details):
    original = label == "parent"
    base = [1, 2] if label in ("parent", "history") else [1, 2, 5, 6, 7]
    added = [8, 9] if label == "older" else [3, 4]
    gains, sizes = [], []
    for day in DATES:
        def matrix(date):
            data = np.array([v for k, v in rows.items() if k[0] == date])
            if original:
                data = data[:, :5]
                return data - data.mean(0)
            return np.column_stack((data, np.ones(len(data))))

        train = np.vstack([matrix(d) for d in DATES if d != day])
        test = matrix(day)
        keys = [k for k in rows if k[0] == day]

        def predict(cols):
            features = cols if original else cols + [-1]
            beta, _, rank, _ = np.linalg.lstsq(train[:, features], train[:, 0], rcond=None)
            if rank != len(features):
                raise ValueError("singular fit")
            return test[:, features] @ beta

        own, both = predict(base), predict(base + added)
        y = test[:, 0]
        loss, extra = (own - y)**2, (both - y)**2
        gain = 1 - extra.sum() / loss.sum()
        gains.append(gain)
        sizes.append(len(y))
        i = np.argmax(extra - loss)
        print(f"{label} {day} n={len(y)} mse={loss.mean():.9f} vs {extra.mean():.9f} "
              f"gain={gain:.8%} worse={sum(extra > loss)} worst={keys[i]} "
              f"actual={y[i]:.6f} base={own[i]:.6f} added={both[i]:.6f}")
        if details:
            for k, values in zip(keys, zip(y, own, both), strict=True):
                print("case", label, *k, *values)
    omissions = [(sum(gains) - g) / 2 for g in gains]
    pooled = np.average(gains, weights=sizes)
    print(f"{label} rows={pooled:.8%} dates={np.mean(gains):.8%} "
          f"omit={min(omissions):.8%} to {max(omissions):.8%}")
    if original:
        assert sizes == [1971, 1598, 3923] and round(pooled, 4) == -0.0002


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    full, prefix = {}, {}
    for day, records in read().items():
        old, fresh = audit(day, records)
        full.update(old)
        prefix.update(fresh)
    context = {k: v for k, v in prefix.items() if np.isfinite(v[6])}
    common = {k: v for k, v in context.items() if np.isfinite(v[8])}
    for name, sample in [("parent", full), ("history", prefix), ("context", context),
                         ("recent", common), ("older", common)]:
        evaluate(name, sample, args.cases)
