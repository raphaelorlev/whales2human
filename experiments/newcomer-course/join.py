"""Does a whale that has just begun to click swim TOWARDS those that hunt already? See plan-join.md. Same table as newcomer_course.py.

    python3 join.py explore     2018-2019, the season of the plan
    python3 join.py count       the test: numbers and distances, nothing of the newcomers' movement
    python3 join.py worlds      made-up newcomers that go to the hunters or not
    python3 join.py test        all other deployments, once"""
import collections
import csv
import sys
from multiprocessing import Pool

import numpy as np

from newcomer_course import FIRST, HERE, OWN, TEST, load, widening

LIMIT = 0.30                                    # m/s towards the hunters: about a quarter of the speed of a newcomer
FAR = (0.2, 6.0)                                # km between newcomer and hunters


def place(x):
    a = np.radians(float(x["bearing"]))
    return float(x["range"]) / 1000 * np.array([np.cos(a), np.sin(a)])


def cases(deployments, target, **kw):
    """newcomers with the unit vector to the hunters as they were just before the first click: their middle, or the nearest"""
    rows = collections.defaultdict(list)
    for x in csv.DictReader(open(HERE / "whales.csv")):
        if x["deployment"] in deployments:
            rows[x["deployment"][:3] + x["day"], float(x["hour"]), x["newcomer"]].append(x)
    known = collections.defaultdict(list)
    for (day, h, _), L in rows.items():
        known[day, h].append(L)
    out = []
    for c in load(deployments, **kw):
        for L in known[c["day"], c["h"]]:
            new = next(x for x in L if x["role"] == "new")
            b = np.degrees(np.arctan2(c["u"][0, 1], c["u"][0, 0]))
            if float(new["depth"]) == c["depth"] and abs((float(new["bearing"]) - b + 180) % 360 - 180) < 0.01:
                break
        else:
            raise SystemExit("newcomer not found")
        last = {}
        for x in L:                             # the window nearest to the first click comes first
            if x["role"] == "hunter":
                last.setdefault(x["whale"], x)
        P = np.array([place(x) - place(new) for x in last.values()])
        d = P.mean(0) if target == "middle" else P[np.hypot(*P.T).argmin()]
        if FAR[0] < np.hypot(*d) < FAR[1]:
            out.append(dict(c, d=d / np.hypot(*d), far=np.hypot(*d), out=place(new) / np.hypot(*place(new))))
    return out


def fit(C, extra=()):
    """newcomer's velocity on the common way and on the direction to the hunters: speed towards them, by days, widened"""
    A, b = np.array([c["A"] for c in C]), np.array([c["b"] for c in C])
    X = np.stack([np.array([c[k] for c in C]) for k in ("d", "m", *extra)], -1)
    G, H = np.einsum("nia,nij,njb->nab", X, A, X), np.einsum("nia,ni->na", X, b)
    day = np.unique([c["day"] for c in C], return_inverse=True)[1]
    g, h = np.array([G[day == q].sum(0) for q in range(day.max() + 1)]), np.array([H[day == q].sum(0) for q in range(day.max() + 1)])
    k = np.random.default_rng(1).integers(len(g), size=(2000, len(g)))
    z = np.linalg.solve(g[k].sum(1) + 1e-9 * np.eye(X.shape[2]), h[k].sum(1)[..., None])[:, 0, 0]
    s, (lo, hi), w = np.linalg.solve(g.sum(0), h.sum(0)), np.percentile(z, [2.5, 97.5]), g[:, 0, 0]
    return s, lo, hi, w


WIDE = {}


def wide(w):
    k = tuple(np.round(w, 9))
    if k not in WIDE:
        WIDE[k] = widening(w)
    return WIDE[k]


def say(name, C, extra=()):
    if len({c["day"] for c in C}) < 4:
        return print(f"{name:46s} too few: {len(C)}")
    s, lo, hi, w = fit(C, extra)
    f = wide(w)
    a, b = s[0] - f * (s[0] - lo), s[0] + f * (hi - s[0])
    print(f"{name:46s} towards the hunters {s[0]:+.2f} m/s ({lo:+.2f} to {hi:+.2f}), widened {a:+.2f} to {b:+.2f}, common way {s[1]:+.2f}; {len(C)} newcomers, {len(w)} days worth {w.sum() ** 2 / (w ** 2).sum():.1f}", flush=True)
    return a, b


def one(job):
    C, to, f, seed = job
    rng = np.random.default_rng(seed)
    g = rng.normal(size=(max(c["time"] for c in C) + 1, 2)) * np.sqrt(0.12)
    D = []
    for c in C:
        v = 0.8 * c["m"] + to * c["d"] + g[c["time"]] + rng.normal(size=2) * np.sqrt(OWN)
        D.append(dict(c, b=(c["u"].T / (c["e"] ** 2 + OWN)) @ (c["u"] @ v + rng.normal(size=2) * c["e"])))
    s, lo, hi, _ = fit(D)
    return s[0], s[0] - f * (s[0] - lo), s[0] + f * (hi - s[0])


if __name__ == "__main__":
    what = sys.argv[1]
    TARGETS = (("middle", "to the middle of the hunters"), ("nearest", "to the nearest hunter"))
    if what == "explore":
        for t, name in TARGETS:
            C = cases(FIRST, t)
            say("2018-2019, " + name, C)
            say("  within 1.5 km", [c for c in C if c["far"] < 1.5])
            say("  beyond 1.5 km", [c for c in C if c["far"] >= 1.5])
        say("  hunters 200 m deeper, middle", cases(FIRST, "middle", deeper=200))
    elif what == "count":
        for t, name in TARGETS:
            C = cases(TEST, t)
            w = fit(C)[3]
            print(f"{name:32s} {len(C)} newcomers, {len(w)} days worth {w.sum() ** 2 / (w ** 2).sum():.1f}, heaviest {w.max() / w.sum():.0%}, {np.percentile([c['far'] for c in C], 10):.1f} to {np.percentile([c['far'] for c in C], 90):.1f} km away, middle {np.median([c['far'] for c in C]):.1f}, widening {wide(w):.2f}")
    elif what == "worlds":
        with Pool(4) as pool:
            for t, name in TARGETS:
                C = cases(TEST, t)
                f = wide(fit(C)[3])
                for to in (0, 0.15, 0.3, 0.45, 0.6, 0.9):
                    Z = np.array(pool.map(one, [(C, to, f, s) for s in range(400)]))
                    print(f"{name:32s} goes to them at {to:.2f} m/s: seen {np.median(Z[:, 0]):+.2f} (90%: {np.percentile(Z[:, 0], 5):+.2f} to {np.percentile(Z[:, 0], 95):+.2f}), 'ruled out' in {(Z[:, 2] < LIMIT).mean():.1%}, 'they go to them' in {(Z[:, 1] > 0).mean():.1%}", flush=True)
    elif what == "test":
        R = [say("THE TEST, " + name, cases(TEST, t)) for t, name in TARGETS]
        print("  VERDICT:", "THEY GO TO THE HUNTERS" if all(a > 0 for a, _ in R) else f"GOING TO THE HUNTERS AT {LIMIT:.2f} m/s OR MORE IS RULED OUT" if all(b < LIMIT for _, b in R) else "NOT DECIDED")
        print("no vote:")
        for t, name in TARGETS:
            C = cases(TEST, t)
            say(f"  {t}, within 1.5 km", [c for c in C if c["far"] < 1.5])
            say(f"  {t}, beyond 1.5 km", [c for c in C if c["far"] >= 1.5])
            say(f"  {t}, all seasons together, no test", cases(FIRST + TEST, t))
        say("  middle, hunters 200 m deeper", cases(TEST, "middle", deeper=200))
        say("  middle, hunters 30 degrees away and more", cases(TEST, "middle", degrees=30))
        say("  middle, and a common drift from the recorder", cases(TEST, "middle"), extra=("out",))
        say("  nearest, one hunter only", [c for c in cases(TEST, "nearest") if c["hunters"] == 1])
