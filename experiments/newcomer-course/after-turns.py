"""python3 after-turns.py    after turns.py, no vote: common way and turning recorder told apart by the angle between two whales

Two whales with a common way have drifts whose product goes with the cosine of the angle between them. A recorder that turns adds the same to every pair,
whatever the angle. So product = way * cosine + turn, fitted by least squares over pairs. Whole encounters are drawn for the intervals, which are not widened for a few heavy ones"""
import numpy as np

import elsewhere as E

GROUPS = [("Blake Escarpment 2018-2019, a turn is excluded there", None), ("seven places", E.INSIDE + E.SOUTH), ("Gulf of Maine", E.INSIDE), ("Virginia to Charleston Bump", E.SOUTH), ("Northeast Channel", E.ENTRANCE)]


def together(R):
    """two whales heard at the same time for 120 s or more: encounter, cosine, product of drifts in errors, one over the root of the pairs in the recording"""
    out, k, last = [], -1, None
    for site, hour, W in R:
        k += last is None or last[0] != site or hour - last[1] > E.BREAK
        last, Q = (site, hour), []
        for i, a in enumerate(W):
            for b in W[:i]:
                lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
                if hi - lo < 120:
                    continue
                p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (a, b))
                if len(p) < E.LEAST or len(q) < E.LEAST:
                    continue
                m = lambda x: np.degrees(np.angle(np.exp(1j * np.radians(x[:, 1])).mean()))
                g = float(E.turn(m(p) - m(q)))
                if abs(g) >= E.APART:
                    Q.append((k, np.cos(np.radians(g)), E.z(E.drift(p)) * E.z(E.drift(q))))
        out += [(*q, len(Q) ** -0.5) for q in Q]
    return np.array(out)


def begin(R):
    """the same for new whales and their hunters"""
    C = E.cases(R)
    return np.array([(k, h[0], E.z(c[2]) * E.z(h[1:3]), len(c[3]) ** -0.5) for c, k in zip(C, E.encounters(C, R)) for h in c[3]])


def fit(x, w):
    X = np.c_[x[:, 1], np.ones(len(x))]
    return np.linalg.solve(X.T @ (X * w[:, None]), X.T @ (w * x[:, 2]))


def say(name, x, n=4000):
    u = np.unique(x[:, 0], return_inverse=True)[1]
    r, f = np.random.default_rng(3), fit(x, x[:, 3])
    G = []
    for _ in range(n):
        w = np.bincount(r.integers(u.max() + 1, size=u.max() + 1), minlength=u.max() + 1)[u] * x[:, 3]
        if ((w > 0) & (x[:, 1] < 0)).sum() > 2:
            G.append(fit(x, w))
    far = x[:, 1] < 0
    if far.sum() < 5:
        return print(f"  {name:54s} {len(x)} pairs, {far.sum()} of them more than 90 degrees apart, too few")
    lo, hi = np.percentile(G, [2.5, 97.5], axis=0)
    left = [fit(x[u != k], x[u != k, 3])[0] for k in range(u.max() + 1)]
    print(f"  {name:54s} way {f[0]:+.2f} ({lo[0]:+.2f} to {hi[0]:+.2f}), turn {f[1]:+.2f} ({lo[1]:+.2f} to {hi[1]:+.2f}), {len(x)} pairs, {far.sum()} of them more than 90 degrees apart in {len(set(u[far]))} of {u.max() + 1} encounters. Way without any one encounter {min(left):+.2f} to {max(left):+.2f}", flush=True)


if __name__ == "__main__":
    for title, f in (("two whales heard at the same time", together), ("new whale and those heard before it", begin)):
        print(title)
        for name, paths in GROUPS:
            say(name, f(E.load([E.HERE / "blake-bearings.csv.gz"] if paths is None else [E.HERE.parent / f"{p}.csv.gz" for p in paths])))
    print("two whales heard at the same time, one place and season")
    for season, path in (("2018-2019", "adeon/far-test"), ("2019-2020", "adeon/far-development")):
        for site, name in (("vac", "Virginia canyons"), ("hat", "Hatteras")):
            say(f"{name} {season}", together([r for r in E.load([E.HERE.parent / f"{path}.csv.gz"]) if r[0] == site]))
