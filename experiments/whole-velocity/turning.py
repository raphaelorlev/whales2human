"""python3 turning.py    a common velocity, or a recorder that turns? After the scores, no vote. Asked by @SeiOkami in #3195.

A recorder that turns shifts all bearings alike and leaves every distance as it is. So for two whales in the same two minutes, D degrees apart:
  speed away x speed away       = common velocity * cos D                          a turning recorder adds nothing
  speed away x speed across     = common velocity * sin D (with its sign)          nothing on average
  speed across x speed across   = common velocity * cos D + turning * range * range
"""
import numpy as np

import encounters as E
import velocity as V

SEASONS = ("ble501", "ble508", "ble384", "ble705")
OWN = 0.65                                                             # m2/s2 per axis, what one whale swims by itself: only for the weights


def pairs(F):
    for (d, day, h), W in F.items():
        for k, Q in W.items():
            for i in sorted(Q):
                for j in sorted(Q):
                    if j < i and j in Q[i]["apart"] and abs(np.degrees(np.arccos(np.clip(Q[i]["u"][0] @ Q[j]["u"][0], -1, 1)))) >= 15:
                        yield (d, day, h, k, i, j, Q[i], Q[j])


def design(P, L):
    """four rows for each pair: encounter, kind (0 away-away, 1 mixed, 2 across-across), weight, what a common velocity and a turning would give, product seen, cos D"""
    X = []
    for d, day, h, _, _, _, p, q in P:
        for a in (0, 1):
            for b in (0, 1):
                w = 1 / ((p["e"][a] ** 2 + OWN) * (q["e"][b] ** 2 + OWN))
                X.append((L[d, day, h], a + b, w, p["u"][a] @ q["u"][b], p["r"] * q["r"] * (a and b), p["v"][a] * q["v"][b], p["u"][0] @ q["u"][0]))
    return np.array(X, float)


def sums(X, z, y):
    k = np.unique(X[:, 0], return_inverse=True)[1]
    a, g = np.bincount(k, X[:, 2] * z * z), np.bincount(k, X[:, 2] * z * y)
    return a[a > 0], g[a > 0]


def common(X):
    """m2/s2 per axis, turning not allowed for"""
    return sums(X, X[:, 3], X[:, 5])


def turning(X):
    """(mrad/s)2, beside a common velocity"""
    z = X[:, 4] - X[:, 3] * (X[:, 2] * X[:, 3] * X[:, 4]).sum() / (X[:, 2] * X[:, 3] ** 2).sum()
    return sums(X, z, X[:, 5])


def say(name, a, g):
    s, lo, hi, l2, h2 = V.interval(a, g)
    print(f"  {name:44s} {len(a):2d} encounters, worth {a.sum() ** 2 / (a ** 2).sum():4.1f}: {s:+.3f} ({lo:+.3f} to {hi:+.3f}), widened {l2:+.3f} to {h2:+.3f}", flush=True)


def world(P, L, swim, turn, rng):
    """the same whales, moments and errors. The common part is a quarter for the encounter, a half for the recording, a quarter for the window, as in #3195"""
    seen, common_, own = {}, {}, {}

    def part(*key):
        return common_.setdefault(key, rng.normal(size=3))

    def whale(d, day, h, k, i, q):
        if (d, h, k, i) not in seen:
            c = 0.5 * part(L[d, day, h]) + np.sqrt(0.5) * part(d, h) + 0.5 * part(d, h, k)
            v = q["u"] @ (swim * c[:2] + 0.7 * own.setdefault((d, h, i), rng.normal(size=2))) + rng.normal(size=2) * q["e"]
            seen[d, h, k, i] = q | {"v": v + np.array([0, turn * c[2] * q["r"]])}
        return seen[d, h, k, i]
    return [(d, day, h, k, i, j, whale(d, day, h, k, i, p), whale(d, day, h, k, j, q)) for d, day, h, k, i, j, p, q in P]


if __name__ == "__main__":
    F = V.load(SEASONS)
    L, P = E.label(F), list(pairs(F))
    X = design(P, L)
    print(f"Blake Escarpment, all seasons, {len(P)} pairs of whales in the same two minutes, 15 degrees apart or more")
    for name, use in (("speed away x speed away", X[:, 1] == 0), ("speed away x speed across", X[:, 1] == 1), ("speed across x speed across", X[:, 1] == 2), ("all three", X[:, 1] >= 0)):
        say(name, *common(X[use]))
    a, g = common(X[X[:, 1] == 0])
    say("speed away x speed away, no largest encounter", np.delete(a, a.argmax()), np.delete(g, a.argmax()))
    say("turning, (mrad/s)2, beside the velocity", *turning(X))
    near = X[(X[:, 1] == 2) & (X[:, 6] > 0)]
    say("turning alone, no velocity, one side (< 90)", *sums(near, near[:, 4], near[:, 5]))
    for d in ("ble384", "ble705"):
        Y = design([p for p in P if p[0] == d], L)
        say(f"{d}: speed away x speed away", *common(Y[Y[:, 1] == 0]))
        say(f"{d}: turning beside the velocity", *turning(Y))
    print("mean product of the two speeds, m2/s2: away, across")
    for lo, hi in ((15, 60), (60, 90), (90, 181)):
        D = np.degrees(np.arccos(np.clip(X[:, 6], -1, 1)))
        m = [(X[:, 1] == k) & (D >= lo) & (D < hi) for k in (0, 2)]
        print(f"  {lo:3d} to {min(hi, 180):3d} degrees apart, {m[0].sum():4d} pairs: " + ", ".join(f"{np.average(X[q, 5], weights=X[q, 2]):+.2f}" for q in m))
    print("made worlds, 200 each: how often is speed away x speed away above 0 (95%, not widened), mean and spread of the turning found")
    rng = np.random.default_rng(11)
    for name, swim, turn in (("common velocity 0.55 m/s", 0.55, 0), ("recorder turns by 0.13 mrad/s", 0, 0.13), ("recorder turns by 0.3 mrad/s", 0, 0.3), ("both, 0.55 m/s and 0.13 mrad/s", 0.55, 0.13), ("neither", 0, 0)):
        hit, found = 0, []
        for _ in range(200):
            Y = design(world(P, L, swim, turn, rng), L)
            a, g = common(Y[Y[:, 1] == 0])
            k = rng.integers(len(a), size=(1000, len(a)))
            hit += np.percentile(g[k].sum(1) / a[k].sum(1), 2.5) > 0
            a, g = turning(Y)
            found.append(g.sum() / a.sum())
        print(f"  {name:34s} {hit / 200:4.0%}   {np.mean(found):+.3f} +- {np.std(found):.3f}", flush=True)
