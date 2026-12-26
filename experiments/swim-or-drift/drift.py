"""Does the water carry hunting whales on their common course? Then those that swim with it move faster over the ground. See plan.md.

    python3 drift.py table OUT.csv WINDOWS.csv.gz     the table of ../whole-velocity, without what is not needed here
    python3 drift.py explore                          2018-2019, the season of the plan
    python3 drift.py count                            test seasons: whales, days, speeds, nothing of the direction of the fast ones
    python3 drift.py worlds                           made-up whales in the places and minutes of the test seasons
    python3 drift.py test                             2017-2018 and 2019-2020, once"""
import collections
import csv
import gzip
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FIRST, TEST = ("ble384",), ("ble501", "ble508", "ble705", "sav509", "sav679", "wil379", "wil504")
GROUP, OWN = 0.25, 0.40                   # m2/s2 per axis: common velocity, and a whale's difference from it
WORST = 0.35                              # m/s: a velocity less certain than this has no vote
COLUMNS = "deployment day hour whale window along across error_along error_across bearing range apart".split()
WATER, CHOSEN = 0.23, 0.03                # the share by speed in made-up whales of the test seasons, frozen in plan.md


def table(out, path):
    with gzip.open(path, "rt") as f, open(out, "w", newline="") as g:
        o = csv.writer(g)
        o.writerow(COLUMNS)
        o.writerows([x[c] for c in COLUMNS] for x in csv.DictReader(f) if x["apart"])


def load(deployments, path=HERE / "windows.csv.gz"):
    """recording -> window -> whale -> its velocity away from the recorder and around it, errors, and the two directions"""
    F = collections.defaultdict(lambda: collections.defaultdict(dict))
    for x in csv.DictReader(gzip.open(path, "rt")):
        if x["deployment"] not in deployments or abs(float(x["across"])) > 4:
            continue
        v, r, b = np.array([float(x["along"]), float(x["across"])]), float(x["range"]) / 1000, np.radians(float(x["bearing"]))
        e = np.hypot([float(x["error_along"]), float(x["error_across"])], [0.05 + 0.1 * r, 0.05])
        if abs(v[0]) > 4:                                                                                   # no whale: the range jumped
            v[0], e[0] = 0, 9
        F[x["deployment"], x["day"], float(x["hour"])][int(x["window"])][int(x["whale"])] = dict(
            v=v, e=e, u=np.array([[np.cos(b), np.sin(b)], [-np.sin(b), np.cos(b)]]), apart={int(q) for q in x["apart"].split()})
    return F


def velocity(seen):
    """most likely velocity over the ground behind some measured ones, each good along one line and worse along the other"""
    A, b = np.eye(2) / GROUP, np.zeros(2)
    for q in seen:
        w = 1 / (q["e"] ** 2 + OWN)
        A += (q["u"].T * w) @ q["u"]
        b += (q["u"].T * w) @ q["v"]
    return np.linalg.solve(A, b)


def rows(F, worst=WORST):
    """one row for each whale and window: day, whale, its velocity over the ground (2), that of the whales surely apart in the same recording (2), weight"""
    out = []
    for (d, day, h), W in F.items():
        by = collections.defaultdict(list)
        for k in W:
            for i, q in W[k].items():
                by[i].append(q)
        for i, L in by.items():
            others = [q for j in set().union(*[q["apart"] for q in L]) if j in by and j != i for q in by[j]]
            good = [q for q in L if q["e"].max() <= worst]
            if others and good:
                m = velocity(others)
                out += [(d[:3] + day, f"{d} {day} {h} {i}", *(q["u"].T @ q["v"]), *m, len(good) ** -0.5) for q in good]
    return out


def parts(R, daily=False):
    """for each day: the common velocity, and the part of it that comes from the speed of the whales and not from their direction"""
    X, day = np.array([r[2:] for r in R], float), np.unique([r[0] for r in R], return_inverse=True)[1]
    v, m, w, n = X[:, :2], X[:, 2:4], X[:, 4], day.max() + 1
    s = np.hypot(*v.T)
    usual = (np.bincount(day, w * s) / np.bincount(day, w))[day] if daily else (w * s).sum() / w.sum()
    along = (v * m).sum(1)
    return np.bincount(day, w * along, n), np.bincount(day, w * (s - usual) / np.maximum(s, 1e-6) * along, n), np.bincount(day, w * np.hypot(*m.T), n)


def moments(R):
    X = np.array([r[2:] for r in R], float)
    s, w = np.hypot(X[:, 0], X[:, 1]), X[:, 4]
    m = (w * s).sum() / w.sum()
    return m, np.sqrt((w * (s - m) ** 2).sum() / w.sum()), (w * (X[:, :2] * X[:, 2:4]).sum(1)).sum() / w.sum() / 2


# ------------------------------------------------------------------ intervals
def widening(w):
    """by how much intervals from drawn days are too short for days of such weights: rule of #2716 and #2969"""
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


def interval(R, daily=False, factor=None, seed=0, draws=2000):
    a, b, w = parts(R, daily)
    k = np.random.default_rng(seed).integers(len(a), size=(draws, len(a)))
    s, (lo, hi), f = b.sum() / a.sum(), np.percentile(b[k].sum(1) / a[k].sum(1), [2.5, 97.5]), factor or widening(w)
    return s, lo, hi, s - f * (s - lo), s + f * (hi - s), f


def say(name, R, daily=False):
    s, lo, hi, l2, h2, _ = q = interval(R, daily)
    _, _, w = parts(R)
    print(f"{name:58s} {s:+.2f} ({lo:+.2f} to {hi:+.2f}), widened {l2:+.2f} to {h2:+.2f}, {len(R)} windows, {len({r[1] for r in R})} whales, {len(w)} days worth {w.sum() ** 2 / (w ** 2).sum():.1f}", flush=True)
    return q


# ------------------------------------------------------------------ made-up whales
def gathering(r):
    """concentration of directions (von Mises) whose mean arrow has the length r"""
    r = min(max(r, 1e-3), 0.95)
    return 2 * r + r ** 3 + 5 * r ** 5 / 6 if r < 0.53 else -0.4 + 1.39 * r + 0.43 / (1 - r) if r < 0.85 else 1 / (r ** 3 - 4 * r * r + 3 * r)


def world(F, rng, common, mean, sd, water=1.0, lasts=1.5, turn=0.17, faster=0.0, head=0.0, layers=0.0, alike=0.0):
    """whales with a speed and a direction of their own through the water, at the places and minutes of the real ones, measured with the real errors.
    water: how much of the common velocity is a current, the rest is a common direction the whales choose. faster: those that go the common way swim faster by this part.
    head: whales turn against (+) or with (-) the current. layers: part of the current that differs from whale to whale. alike: how much whales of a recording have one speed"""
    places, out = collections.defaultdict(list), {}
    for k in F:
        places[k[0][:3]].append(k)
    for K in places.values():
        c, g, before = rng.normal(size=2), rng.normal(size=2), None
        for k in sorted(K, key=lambda z: (z[2], z[0])):
            if before is not None:
                r = np.exp(-(k[2] - before) / lasts)
                c, g = r * c + np.sqrt(1 - r * r) * rng.normal(size=2), r * g + np.sqrt(1 - r * r) * rng.normal(size=2)
            before, made, mine = k[2], collections.defaultdict(dict), {}
            way, pull, same = np.arctan2(g[1], g[0]), np.hypot(*g) * np.sqrt(common * (1 - water)) / mean, rng.normal()
            if water == 1:
                way, pull = np.arctan2(c[1], c[0]) + (np.pi if head > 0 else 0), abs(head)
            for w in sorted(F[k]):
                for i, q in F[k][w].items():
                    if i not in mine:
                        speed = max(0.1, mean + sd * (np.sqrt(alike) * same + np.sqrt(1 - alike) * rng.normal()))
                        mine[i] = [speed, way + rng.vonmises(0, gathering(pull)), np.sqrt(1 - layers) * c + np.sqrt(layers) * rng.normal(size=2)]
                    mine[i][1] += rng.normal() * turn
                    s, a, stream = mine[i]
                    v = s * (1 + faster * np.cos(a - way)) * np.array([np.cos(a), np.sin(a)]) + stream * np.sqrt(common * water)
                    made[w][i] = {**q, "v": q["u"] @ v + rng.normal(size=2) * q["e"]}
            out[k] = made
    return out


WORLDS = {"the water carries them, courses at random": dict(water=1.0), "  a current that lasts for 6 hours": dict(water=1.0, lasts=6.0), "  whales turn against the current": dict(water=1.0, head=0.3),
          "  whales turn with the current": dict(water=1.0, head=-0.3), "  a third of the current differs between whales": dict(water=1.0, layers=0.33), "  whales of a recording swim equally fast": dict(water=1.0, alike=0.7),
          "half water, half chosen": dict(water=0.5), "a quarter water": dict(water=0.25), "a common direction is chosen, no current": dict(water=0.0),
          "  those that go the common way swim 30% faster": dict(water=0.0, faster=0.3)}


def one(job):
    F, seed, factor, kw = job
    R = rows(world(F, np.random.default_rng(seed), **kw))
    return (*interval(R, factor=factor, draws=500)[:5], *moments(R))


def matched(pool, F, want, factor, **kw):
    """common velocity, mean speed and its spread chosen so that made-up whales look like the real ones"""
    p = dict(common=want[2] * 1.5, mean=want[0] * 0.9, sd=want[1] * 0.8)
    for _ in range(8):
        got = np.mean([z[5:] for z in pool.map(one, [(F, 900 + s, factor, {**p, **kw}) for s in range(32)])], 0)
        p = dict(common=p["common"] * np.clip(want[2] / got[2], 0.6, 1.6), mean=max(0.15, p["mean"] + 0.8 * (want[0] - got[0])), sd=np.clip(p["sd"] * np.clip(want[1] / got[1], 0.7, 1.4), 0.03, 1.0))
    return p


def worlds(n=200):
    F = {k: {w: dict(v) for w, v in W.items()} for k, W in load(TEST).items()}
    R = rows(F)
    want, factor = moments(R), widening(parts(R)[2])
    print(f"real whales of the test: mean speed {want[0]:.2f}, spread {want[1]:.2f} m/s, common velocity {want[2]:.3f} m2/s2 per axis. Intervals are widened by {factor:.2f}")
    with Pool(4) as pool:
        for name, kw in WORLDS.items():
            p = matched(pool, F, want, factor, **kw)
            Z = np.array(pool.map(one, [(F, s, factor, {**p, **kw}) for s in range(n)]))
            print(f"{name:48s} share {np.median(Z[:, 0]):+.2f} (90%: {np.percentile(Z[:, 0], 5):+.2f} to {np.percentile(Z[:, 0], 95):+.2f}), water ruled out in {(Z[:, 4] < WATER).mean():5.1%}, more than direction in {(Z[:, 3] > CHOSEN).mean():5.1%}"
                  f" | speed {Z[:, 5].mean():.2f} spread {Z[:, 6].mean():.2f} common {Z[:, 7].mean():.3f}, made with {p['common']:.2f} {p['mean']:.2f} {p['sd']:.2f}", flush=True)


# ------------------------------------------------------------------ commands
def looks(F):
    say("  beside the usual speed of the day", rows(F), daily=True)
    for worst in (0.25, 0.45, 0.6):
        say(f"  velocities good to {worst} m/s", rows(F, worst))
    R = rows(F)
    w = parts(R)[2]
    heavy = np.unique([r[0] for r in R])[np.argmax(w)]
    say(f"  without the heaviest day ({w.max() / w.sum():.0%} of the weight)", [r for r in R if r[0] != heavy])


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "table":
        table(*sys.argv[2:4])
    elif what == "explore":
        say("2018-2019", rows(load(FIRST)))
        looks(load(FIRST))
    elif what == "count":
        for name, dep in (("the test", TEST), ("2017-2018", TEST[:2]), ("2019-2020", TEST[2:3]), ("Savannah Deep and Wilmington", TEST[3:])):
            R = rows(load(dep))
            w, (m, sd, c) = parts(R)[2], moments(R)
            print(f"{name:30s} {len(R)} windows, {len({r[1] for r in R})} whales, {len(w)} days worth {w.sum() ** 2 / (w ** 2).sum():.1f}, heaviest {w.max() / w.sum():.0%}; speed {m:.2f}, spread {sd:.2f} m/s, common velocity {c:.3f} m2/s2 per axis")
    elif what == "worlds":
        worlds(*map(int, sys.argv[2:]))
    elif what == "test":
        _, _, _, lo, hi, _ = say("THE TEST: part of the common velocity that comes by speed", rows(load(TEST)))
        print(f"  the water carries them: {WATER:+.2f}, a chosen direction: {CHOSEN:+.2f}")
        print("  VERDICT:", "WATER ALONE IS RULED OUT" if hi < WATER else "WATER ALONE IS NOT RULED OUT", "·", "DIRECTION ALONE IS NOT ENOUGH" if lo > CHOSEN else "direction alone may be enough")
        print("no vote:")
        looks(load(TEST))
        for name, dep in (("2017-2018", TEST[:2]), ("2019-2020", TEST[2:3])):
            say("  " + name, rows(load(dep)))
        say("  all seasons together, no test", rows(load(FIRST + TEST)))
