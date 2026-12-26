"""Later looks at the test of plan-elsewhere.md. No vote.

    python3 after-elsewhere.py angles              does the likeness fall with the angle as the geometry alone would make it?
    python3 after-elsewhere.py turning             could a recorder that turns in the current do it? All whales heard at the same time, on opposite sides
    python3 after-elsewhere.py doubtful            without days of other animals (../whale-minutes/days.csv) and without a recorder with two swapped hydrophones
    python3 after-elsewhere.py truth TRACKS.pkl    Blake Escarpment 2018-2019: the same whales in the tracks with echoes and depth (from ../adeon/scan.py)"""
import collections
import csv
import datetime
import sys
from multiprocessing import Pool

import numpy as np

import elsewhere as e

EDGES = [(12, 25), (25, 40), (40, 90), (90, 181), (40, 181)]


def ratio(C, lo, hi):
    a = b = 0
    for c in C:
        for h in c[3]:
            if lo <= abs(e.turn(h[3])) < hi:
                x = h[0] * e.z(c[2]) * e.z(h[1:3]) / len(c[3]) ** 0.5
                a, b = a + x, b + abs(x)
    return a / b if b else np.nan


def job(a):
    C, u, seed, common, errors = a
    M = e.made(C, u, np.random.default_rng(seed), common, errors)
    return [ratio(M, *q) for q in EDGES]


def angles():
    here = lambda names: [e.HERE.parent / f"{x}.csv.gz" for x in names]
    B = e.load([e.HERE / "blake-bearings.csv.gz"])
    errors = [d[1] for c in e.cases(B) for d in (c[2], *(h[1:3] for h in c[3]))]
    print("likeness by the angle between newcomer and hunter. Made: whales with a common velocity in 0.25 of 0.65 m2/s2, mean and spread of 300 trials")
    with Pool(4) as pool:
        for name, R in (("Blake Escarpment 2018-2019", B), ("the test", e.load(here(e.INSIDE + e.SOUTH))), ("Northeast Channel", e.load(here(e.ENTRANCE)))):
            C = e.cases(R)
            u = e.encounters(C, R)
            X = np.array(pool.map(job, [(C, u, s, 0.25, errors) for s in range(300)]))
            for (lo, hi), m, d in zip(EDGES, np.nanmean(X, 0), np.nanstd(X, 0)):
                n = sum(lo <= abs(e.turn(h[3])) < hi for c in C for h in c[3])
                print(f"  {name:28s} {lo:3d} to {min(hi, 180):3d} degrees: seen {ratio(C, lo, hi):+.2f}, made {m:+.2f} +- {d:.2f}, {n} pairs", flush=True)


def turning():
    """a recorder that turns moves all whales the same way round, so the plain product of two drifts is above 0 on opposite sides too. Whales that swim one way give a product below 0 there"""
    here = lambda names: [e.HERE.parent / f"{x}.csv.gz" for x in names]
    print("two whales heard at the same time for 120 s or more: plain product of their drifts, -1 to +1")
    for name, R in (("Blake Escarpment 2018-2019", e.load([e.HERE / "blake-bearings.csv.gz"])), ("the seven places", e.load(here(e.INSIDE + e.SOUTH))), ("Northeast Channel", e.load(here(e.ENTRANCE)))):
        P = []
        for site, hour, W in R:
            for i, a in enumerate(W):
                for b in W[:i]:
                    lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
                    p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (a, b))
                    if hi - lo >= 120 and min(len(p), len(q)) >= e.LEAST:
                        P.append((site, hour, e.z(e.drift(p)) * e.z(e.drift(q)), abs(e.turn(np.median(p[:, 1]) - np.median(q[:, 1])))))
        unit, x, gap = e.encounters(P, R), np.array([c[2] for c in P]), np.array([c[3] for c in P])
        for title, g in (("12 to 60 degrees apart", (gap >= 12) & (gap < 60)), ("120 degrees apart or more", gap >= 120)):
            u = np.unique(unit[g], return_inverse=True)[1]
            A, B = np.bincount(u, x[g]), np.bincount(u, abs(x[g]))
            k = np.random.default_rng(0).integers(len(A), size=(10000, len(A)))
            lo, hi = np.percentile(A[k].sum(1) / np.maximum(B[k].sum(1), 1e-9), [2.5, 97.5])
            print(f"  {name:28s} {title:26s} {A.sum() / B.sum():+.2f} ({lo:+.2f} to {hi:+.2f}), {g.sum()} pairs, {len(A)} encounters worth {B.sum() ** 2 / (B ** 2).sum():.1f}", flush=True)


def doubtful():
    R = e.load([e.HERE.parent / f"{x}.csv.gz" for x in e.INSIDE + e.SOUTH])
    day = lambda c: (datetime.datetime(2018, 1, 1) + datetime.timedelta(hours=c[1])).strftime("%Y%m%d")
    other = {(r["recorder"][:3].lower(), r["day"]) for r in csv.DictReader(open(e.HERE.parent / "whale-minutes" / "days.csv")) if r["kind"] == "other"}
    C = [c for c in e.cases(R) if (c[0], day(c)) not in other]
    print("doubtful days and recorders left out of the test")
    e.say("without days of other animals", C, R)
    e.say("and without Hatteras 2019-2020", [c for c in C if c[0] != "hat" or day(c) < "20191001"], R)


def truth(path):
    sys.path[:0] = [str(e.HERE.parent / "adeon"), str(e.HERE.parent / "newcomer-depth")]
    import heading
    from newcomer import steps, way_down
    Q = {round(q["hour"], 2): q for q in heading.read(path)}
    B = e.load([e.HERE / "blake-bearings.csv.gz"])
    C = [(hour, W, i) for site, hour, W in B for i in range(len(W)) if any(c[2] == e.drift(W[i]) for c in e.cases([(site, hour, W)]))]
    away = lambda w, v, off: np.median(e.turn(v[:, 1] - off - np.interp(v[:, 0], w["t"], np.degrees(np.unwrap(np.radians(w["az"]))))))
    D = np.array([away(w, v, 0) for hour, W, _ in C if round(hour, 2) in Q for w in Q[round(hour, 2)]["whales"] for v in W if ((v[:, 0] > w["t"][0]) & (v[:, 0] < w["t"][-1])).sum() >= 4])
    n, edge = np.histogram(D, np.arange(-180, 181, 3))
    off = np.median(D[abs(e.turn(D - edge[n.argmax()] - 1.5)) < 4])
    print(f"{len(C)} newcomers by bearings alone. The two sets of bearings differ by {off:+.1f} degrees: {n.max()} pairs in that step of 3 degrees, {np.median(n):.0f} in the middle one")

    def match(q, v):
        d = [(abs(away(w, v[m], off)), j) for j, w in enumerate(q["whales"]) for m in [(v[:, 0] > w["t"][0] - 30) & (v[:, 0] < w["t"][-1] + 30)] if m.sum() >= 3]
        return min(d)[1] if d and min(d)[0] < 4 else None

    every = [match(Q[round(h, 2)], w) is not None for _, h, W in B if round(h, 2) in Q for w in W if len(w) >= e.LEAST]
    print(f"  of all {len(every)} whales with four windows {np.mean(every):.0%} are in the tracks with echoes")
    K = collections.Counter()
    for hour, W, i in C:
        q, w = Q.get(round(hour, 2)), W[i]
        a = match(q, w) if q else None
        if a is None:
            K["not in the tracks with echoes"] += 1
            continue
        x = q["whales"][a]
        J = [match(q, v) for j, v in enumerate(W) if j != i and v[0, 0] < w[0, 0] and v[-1, 0] >= w[0, 0] + e.STAYS and abs(e.turn(np.interp(w[0, 0], v[:, 0], v[:, 1]) - w[0, 1])) >= e.APART]
        T, Z = steps(x)
        K["in both"] += 1
        K["  one of its hunters is the same whale there"] += a in J
        K["  begins there too, 90 s earlier at most"] += x["t"][0] > w[0, 0] - 90
        K["  heard there for longer"] += x["t"][0] <= w[0, 0] - 90
        K["  begins there with a steady way down"] += len(T) > 3 and way_down(T, Z)[0] > 0
    for k, v in K.items():
        print(f"  {v:4d} {k}")


if __name__ == "__main__":
    {"angles": angles, "turning": turning, "doubtful": doubtful, "truth": truth}[sys.argv[1]](*sys.argv[2:])
