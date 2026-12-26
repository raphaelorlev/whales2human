"""Do recorders on the sea floor turn? Asked of the whales that they hear, no ships. After the scores of T-2233 and T-3175, no vote.

    python3 still.py score GROUP      how large a turn the whales allow at most
    python3 still.py power GROUP      made-up turns, every whale's drift given a sign by chance, so the answer stays hidden
    python3 still.py count GROUP      pairs, encounters and days

GROUP: entrance, blake, savannah-wilmington (power only: too few pairs, so never scored), or names of recorders with commas.

Two whales heard at the same time get the same turn. If they are less than 90 degrees apart, a common way moves them round alike too, on average over all
ways. So all their likeness together is an upper limit for the turn. A way that leads between the two would hide some of it, less so for close bearings:
a third word, such as 45, takes only pairs less than that apart. Bearings by the minute from ../whale-minutes
(T-2986 by @lemonleks), without the days on which other animals were heard."""
import collections
import csv
import datetime
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "whale-minutes"
GROUPS = {"savannah-wilmington": ["SAV2017-510", "SAV2018-505", "SAV2018-509", "SAV2019-679", "WIL2017-511", "WIL2018-379", "WIL2018-504", "WIL2019-532", "WIL2020-371"],
          "entrance": ["2022", "2023", "2024"], "blake": ["BLE2017-501", "BLE2018-384", "BLE2018-508", "BLE2019-705"]}
MINUTES, APART, NEAR, CUT, FLOOR, BREAK = 4, 12.0, 90.0, 3.0, 0.05, 24.0      # minutes together; degrees apart from, to; largest drift in errors; degrees; hours to a new encounter
RATES = (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8)                 # degrees a minute, root mean square
DRAWS, WORLDS, SEED = 10000, 1000, 1


def turned(a):
    return (a + 180) % 360 - 180


def drift(t, b):
    """degrees a minute, and its error, as in ../adeon/far.py: neighbouring values are not independent"""
    t = t - t.mean()
    s = (t @ b) / (t @ t)
    e = b - b.mean() - s * t
    return s, np.sqrt(2 * max((e @ e) / (len(t) - 2), FLOOR ** 2) / (t @ t))


def pairs(names):
    """encounter, recording, day, degrees apart, drift and error of both, weight"""
    other = {(r["recorder"], r["day"]) for r in csv.DictReader(open(TABLES / "days.csv")) if r["kind"] == "other"}
    out, enc, rec = [], -1, -1
    for name in names:
        T = collections.defaultdict(lambda: collections.defaultdict(dict))
        for r in csv.DictReader(gzip.open(TABLES / "minutes" / f"{name}.csv.gz", "rt")):
            if (name, r["recording"][:8]) not in other:
                T[r["recording"]][r["whale"]][int(r["minute"])] = float(r["bearing"])
        last = None
        for recording in sorted(T):
            hour = datetime.datetime.strptime(recording, "%Y%m%dT%H%M%SZ").timestamp() / 3600
            enc += last is None or hour - last > BREAK
            last, rec, W, Q = hour, rec + 1, list(T[recording].values()), []
            for i, a in enumerate(W):
                for b in W[:i]:
                    m = np.array(sorted(set(a) & set(b)), float)
                    if len(m) < MINUTES:
                        continue
                    p, q = (np.degrees(np.unwrap(np.radians([w[int(k)] for k in m]))) for w in (a, b))
                    g = abs(turned(p.mean() - q.mean()))
                    if APART <= g < NEAR:
                        Q.append((enc, rec, int(recording[:8]), g, *drift(m, p), *drift(m, q)))
            out += [(*q, len(Q) ** -0.5) for q in Q]
    return np.array(out)


def alike(x, turn=0.0, sign=(1, 1)):
    z = [np.clip((x[:, 4 + 2 * i] * sign[i] + turn) / x[:, 5 + 2 * i], -CUT, CUT) for i in (0, 1)]
    return z[0] * z[1]


def mean(y, w):
    return (y * w).sum() / w.sum()


def interval(x, y, rng, n=DRAWS):
    """encounters drawn with replacement"""
    u = np.unique(x[:, 0], return_inverse=True)[1]
    a, b = np.bincount(u, y * x[:, 8]), np.bincount(u, x[:, 8])
    k = rng.integers(len(a), size=(n, len(a)))
    return np.percentile(a[k].sum(1) / b[k].sum(1), [2.5, 97.5])


def widening(w):
    """by how much intervals from drawn encounters are too short for encounters of such weights: rule of #2716 by @cheack and of #2969"""
    rng, n = np.random.default_rng(5), len(w)
    k = np.random.default_rng(6).multinomial(n, np.full(n, 1 / n), size=1000) * w
    k, light, best = k / k.sum(1, keepdims=True), np.minimum(w.mean() / w, 100), 1.0
    for skew in (False, True):
        for own in (1, 0.5, 0):
            e = rng.normal(size=(2000, n))
            if skew:
                e = (e * (0.4 * e + np.sqrt(0.84) * rng.normal(size=e.shape)) - 0.4) / np.sqrt(1.16)
            v = e * np.sqrt(own + (1 - own) * light / light.mean())
            m, (lo, hi) = v @ w / w.sum(), np.percentile(v @ k.T, [2.5, 97.5], axis=1)
            best = max(best, np.quantile(np.where(m > 0, m / np.maximum(m - lo, 1e-12), m / np.minimum(m - hi, -1e-12)), 0.95))
    return best


def world(x, v, rng):
    """signs by chance for every whale in every pair, one steady turn for each recording"""
    r = np.unique(x[:, 1], return_inverse=True)[1]
    return alike(x, rng.normal(0, v, r.max() + 1)[r], rng.choice([-1, 1], size=(2, len(x))))


if __name__ == "__main__":
    what, group = sys.argv[1:3]
    NEAR = float(sys.argv[3]) if len(sys.argv) > 3 else NEAR
    x = pairs(GROUPS.get(group, group.split(",")))
    print(f"{group}: {len(x)} pairs {APART:.0f} to {NEAR:.0f} degrees apart, {len(set(x[:, 1]))} recordings, {len(set(x[:, 2]))} days, {len(set(x[:, 0]))} encounters, "
          f"middle error of a drift {np.median(np.r_[x[:, 5], x[:, 7]]):.2f} degrees a minute")
    if what == "count":
        sys.exit()
    rng = np.random.default_rng(SEED)
    M = {}
    for v in (0, *RATES):
        Y = [world(x, v, rng) for _ in range(WORLDS)]
        M[v] = np.array([mean(y, x[:, 8]) for y in Y])
        if what == "power":
            top = np.array([interval(x, y, rng, 400)[1] for y in Y[:200]])
            print(f"  turns of {v:.2f}: likeness {M[v].mean():+.2f} ({np.percentile(M[v], 2.5):+.2f} to {np.percentile(M[v], 97.5):+.2f}), upper end of its interval in the middle {np.median(top):+.2f}", flush=True)
    if what == "score":
        y = alike(x)
        s, (lo, hi) = mean(y, x[:, 8]), interval(x, y, rng)
        for v in RATES:
            print(f"  turns of {v:.2f} would give {M[v].mean():+.2f} ({np.percentile(M[v], 2.5):+.2f} to {np.percentile(M[v], 97.5):+.2f})")
        w = np.bincount(np.unique(x[:, 0], return_inverse=True)[1], x[:, 8])
        f = widening(w)
        low, high = s - f * (s - lo), s + f * (hi - s)
        rate = lambda a: np.interp(a, [M[v].mean() for v in (0, *RATES)], (0, *RATES))
        print(f"  LIKENESS OF THE WHALES {s:+.2f} ({lo:+.2f} to {hi:+.2f}, widened {low:+.2f} to {high:+.2f})")
        print(f"  A TURN THAT MADE ALL OF IT ALONE: {rate(s):.2f} degrees a minute, at most {rate(hi):.2f}, widened {rate(high):.2f}")
