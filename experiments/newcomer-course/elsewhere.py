"""The newcomers of plan.md at other places, where recorders give bearings and no distances. See plan-elsewhere.md.

    python3 elsewhere.py explore     Blake Escarpment 2018-2019 with bearings only, where the answer is known
    python3 elsewhere.py count       the test: newcomers and encounters, nothing of their movement
    python3 elsewhere.py worlds      made-up whales in the places of the test
    python3 elsewhere.py test        seven other places, once"""
import collections
import csv
import datetime
import gzip
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
INSIDE = ["aeon/inner-tracks", "aeon/course-tracks", "aeon/again-tracks", "aeon/third-tracks"]                    # Gulf of Maine
SOUTH = ["adeon/far-development", "adeon/far-test", "adeon/far-first-test"]                                       # Virginia canyons, Hatteras, Jacksonville, Charleston Bump
ENTRANCE = ["aeon/tracks", "aeon/sides-tracks", "aeon/last-tracks"]                                               # Northeast Channel: a strong tide, no vote
QUIET = 150.0            # s: the recording runs that long before the newcomer's first window
BACK, BEFORE = 270, 60   # s before the first window: windows of the hunters. A window is 60 s long, so they end 30 s before the newcomer's first can begin
STAYS = 30               # s that a hunter is heard on
APART, LOST = 12, 30     # degrees: hunters further away than that, no track lost nearer than that
LEAST, CUT = 4, 3.0      # windows for a drift, largest drift in errors
BREAK = 24.0             # hours without a tracked whale: a new encounter


def turn(x):
    return (np.asarray(x) + 180) % 360 - 180


def load(paths):
    """recordings: place, hours since 2018, whales as (second, bearing), one row each 30 s"""
    T, D = collections.defaultdict(lambda: collections.defaultdict(list)), {}
    for p in paths:
        for r in csv.DictReader(gzip.open(p, "rt")):
            if r["tilt"] == "0":
                T[r["recording"]][r["whale"]].append((float(r["second"]), float(r["bearing"])))
                D[r["recording"]] = r["station_day"][:-8]
    hour = lambda k: (datetime.datetime.strptime(k.split(".")[1][:15], "%Y%m%dT%H%M%S") - datetime.datetime(2018, 1, 1)).total_seconds() / 3600
    return sorted(((D[k], hour(k), [np.array(sorted(v)) for v in W.values()]) for k, W in T.items()), key=lambda r: r[:2])


def drift(w):
    """turn of the bearing divided by its error, as in ../adeon/far.py"""
    t, b = w[:, 0] - w[:, 0].mean(), np.degrees(np.unwrap(np.radians(w[:, 1])))
    s = (t * b).sum() / (t * t).sum()
    e = b - b.mean() - s * t
    return s, np.sqrt(2 * max((e * e).sum() / max(len(t) - 2, 1), 0.05 ** 2) / (t * t).sum())


def cases(R, apart=APART, lost=LOST, first=600):
    """one for each newcomer: place, hour, (drift, error), hunters as (cosine of the angle between, drift, error)"""
    out = []
    for site, hour, W in R:
        for i, w in enumerate(W):
            s, b = w[0]
            new = w[w[:, 0] <= s + first]
            if s < QUIET or len(new) < LEAST:
                continue
            H, again = [], False
            for j, v in enumerate(W):
                if j == i or v[0, 0] >= s:
                    continue
                if v[-1, 0] < s + STAYS:
                    again |= abs(turn(v[-1, 1] - b)) < lost
                    continue
                old = v[(v[:, 0] >= s - BACK) & (v[:, 0] <= s - BEFORE)]
                if len(old) >= LEAST and abs(turn(v[np.argmin(abs(v[:, 0] - s)), 1] - b)) >= apart:
                    H.append((np.cos(np.radians(turn(old[-1, 1] - b))), *drift(old), float(turn(old[-1, 1] - b))))
            if H and not again:
                out.append((site, hour, drift(new), H))
    return out


def encounters(C, R, gap=BREAK):
    """number of the encounter of each newcomer: a break is that many hours without any tracked whale at the place"""
    u, last, k = {}, None, -1
    for site, hour, _ in R:
        k += last is None or last[0] != site or hour - last[1] > gap
        u[site, hour], last = k, (site, hour)
    return np.array([u[c[0], c[1]] for c in C])


def z(d):
    return float(np.clip(d[0] / d[1], -CUT, CUT))


def parts(C):
    """agreement of each newcomer with its hunters, and the most it could be"""
    q = np.array([(z(c[2]) * sum(h[0] * z(h[1:3]) for h in c[3]), abs(z(c[2])) * sum(abs(h[0] * z(h[1:3])) for h in c[3]), len(c[3]) ** -0.5) for c in C])
    return q[:, 0] * q[:, 2], q[:, 1] * q[:, 2]


def score(C, unit, n=10000, seed=0):
    a, b = parts(C)
    u = np.unique(unit, return_inverse=True)[1]
    A, B, r = np.bincount(u, a), np.bincount(u, b), np.random.default_rng(seed)
    k = r.integers(len(A), size=(n, len(A)))
    lo, hi = np.percentile(A[k].sum(1) / np.maximum(B[k].sum(1), 1e-9), [2.5, 97.5])
    p = (1 + (r.choice([-1, 1], size=(n, len(A))) @ A >= A.sum() - 1e-9).sum()) / (n + 1)
    return A.sum() / B.sum(), lo, hi, p, len(A), B.sum() ** 2 / (B ** 2).sum()


def say(name, C, R, gap=BREAK):
    if len(C) < 5:
        return print(f"  {name:44s} {len(C)} newcomers, too few")
    s = score(C, encounters(C, R, gap))
    print(f"  {name:44s} {s[0]:+.2f} ({s[1]:+.2f} to {s[2]:+.2f}), p {s[3]:.4f}, {len(C)} newcomers, {s[4]} encounters worth {s[5]:.1f}", flush=True)
    return s


def strangers(C, u, draws=300):
    """hunters of another encounter in the place of the hunters, at the angle where they were"""
    r, out = np.random.default_rng(1), []
    for _ in range(draws):
        k = [r.choice(np.flatnonzero(u != u[i])) for i in range(len(C))]
        a, b = parts([(*c[:3], C[j][3]) for c, j in zip(C, k)])
        out.append(a.sum() / b.sum())
    return np.array(out)


def looks(C, R):
    u = encounters(C, R)
    x = strangers(C, u)
    print(f"  hunters of other encounters in their place   {x.mean():+.2f}, 95% below {np.percentile(x, 95):+.2f}")
    for g in (6, 48, 72):
        say(f"a new encounter after {g} hours", C, R, g)
    for d in (18, 25, 40):
        say(f"hunters {d} degrees away or more", cases(R, apart=d), R)
    say("no lost track nearer than 60 degrees", cases(R, lost=60), R)
    say("only the newcomer's first 150 s", cases(R, first=120), R)
    a, b = parts(C)
    top = np.argmax(np.bincount(np.unique(u, return_inverse=True)[1], b))
    say("without the encounter that counts most", [c for c, q in zip(C, u) if q != np.unique(u)[top]], R)


def made(C, u, rng, common, errors, own=0.65):
    """whales with a common velocity in each encounter (it holds for two hours), at random distances. Angles, numbers and hours are the real ones"""
    out, V = [], {}
    for c, q in zip(C, u):
        k = (q, int(c[1] // 2))
        if k not in V:
            V[k] = rng.normal(0, np.sqrt(common), 2)
        def whale(angle):
            v = V[k] + rng.normal(0, np.sqrt(own - common), 2)
            d = np.degrees((np.cos(angle) * v[1] - np.sin(angle) * v[0]) / np.exp(rng.normal(np.log(2000), 0.5)))
            e = rng.choice(errors)
            return d + rng.normal(0, e), e
        base = rng.uniform(0, 2 * np.pi)
        out.append((*c[:2], whale(base), [(h[0], *whale(base + np.radians(h[3])), h[3]) for h in c[3]]))
    return out


def one(job):
    C, u, seed, common, errors = job
    s = score(made(C, u, np.random.default_rng(seed), common, errors), u, 2000)
    return s[0], s[3]


if __name__ == "__main__":
    what = sys.argv[1]
    here = lambda names: [HERE.parent / f"{x}.csv.gz" for x in names]
    B = load([HERE / "blake-bearings.csv.gz"])
    if what == "explore":
        C = cases(B)
        print("Blake Escarpment 2018-2019, bearings only")
        say("newcomers, and hunters before their first click", C, B)
        looks(C, B)
        sys.exit()
    R = load(here(INSIDE + SOUTH))
    C = cases(R)
    u = encounters(C, R)
    if what == "count":
        for name, x in (("the test", R), ("Gulf of Maine", load(here(INSIDE))), ("four places further south", load(here(SOUTH))), ("no vote: Northeast Channel", load(here(ENTRANCE)))):
            q = cases(x)
            print(f"{name:28s} {len(x)} recordings, {len(q)} newcomers in {len(set(encounters(q, x)))} encounters", dict(collections.Counter(c[0] for c in q)))
    elif what == "worlds":
        K = cases(B)
        errors, v = [d[1] for c in K for d in (c[2], *(h[1:3] for h in c[3]))], encounters(K, B)
        with Pool(4) as pool:
            for common in (0, 0.10, 0.15, 0.20, 0.25, 0.30):
                X, Y = (np.array(pool.map(one, [(c, w, s, common, errors) for s in range(400)])) for c, w in ((K, v), (C, u)))
                print(f"common velocity {common:.2f} of 0.65 m2/s2 | Blake 2018-2019 {X[:, 0].mean():+.2f}, p < .025 in {(X[:, 1] < 0.025).mean():.1%} | the test {Y[:, 0].mean():+.2f}, p < .025 in {(Y[:, 1] < 0.025).mean():.1%}", flush=True)
    elif what == "test":
        s = say("THE TEST: seven other places", C, R)
        print("  VERDICT:", "HOLDS" if s[0] > 0 and s[3] < 0.025 else "NOT CONFIRMED")
        print("no vote:")
        looks(C, R)
        for name, x in (("Gulf of Maine", INSIDE), ("four places further south", SOUTH), ("Northeast Channel, a strong tide", ENTRANCE)):
            x = load(here(x))
            say(name, cases(x), x)
        for site in sorted({c[0] for c in C}):
            say("only " + site, [c for c in C if c[0] == site], R)
        x = load(here(ENTRANCE))
        print("Northeast Channel in the same looks:")
        looks(cases(x), x)
