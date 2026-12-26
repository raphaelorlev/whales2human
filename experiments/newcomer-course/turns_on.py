"""Does a turn of the recorder go on for long enough to make the likeness of elsewhere.py? See plan-turns-on.md.

    python3 turns_on.py count stretches.csv     neighbouring stretches of ships, nothing of their rates
    python3 turns_on.py score stretches.csv     the tries, once
    python3 turns_on.py after stretches.csv     after the score, no vote: other choices of stretches

stretches.csv as for turns.py"""
import csv
import sys
from multiprocessing import Pool

import numpy as np

import elsewhere as E
from turns import STEADY, WRONG

LAGS, TRIES, REDRAWS, FEW = (180, 360), 4000, 200, 400


def neighbours(path, lag, steady=STEADY, wrong=WRONG, skip="-"):
    """rates of two stretches of one passage, the second begins lag s after the first. passage, first, second in degrees a minute"""
    K = {}
    for r in csv.DictReader(open(path)):
        if float(r["by_wrong_place"]) < steady and abs(float(r["left_over"])) < wrong and not r["recorder"].startswith(skip):
            K[r["recorder"], r["recording"], r["ship"], float(r["from_s"])] = float(r["left_over"])
    P = [(k[:3], v, K[(*k[:3], k[3] + lag)]) for k, v in sorted(K.items()) if (*k[:3], k[3] + lag) in K]
    names = sorted({p[0] for p in P})
    return np.array([names.index(p[0]) for p in P]), np.array([p[1:] for p in P])


def tries(C, u, two, n, seed):
    """as in turns.py, but the hunters get the first rate and the new whale, heard after them, the second. two(random numbers) gives both, degrees a minute"""
    rng, out = np.random.default_rng(seed), []
    site = np.array([c[0] for c in C])
    other = [np.flatnonzero((u != u[i]) & (site == site[i])) for i in range(len(C))]
    other = [o if len(o) else np.flatnonzero(u != u[i]) for i, o in enumerate(other)]
    for _ in range(n):
        turn, K = {}, []
        for c, o in zip(C, other):
            if c[:2] not in turn:
                turn[c[:2]] = np.asarray(two(rng)) / 60
            a, b = turn[c[:2]]
            K.append((*c[:2], (c[2][0] + b, c[2][1]), [(h[0], h[1] + a, *h[2:]) for h in C[rng.choice(o)][3]]))
        a, b = E.parts(K)
        out.append(a.sum() / b.sum())
    return np.array(out)


def redraw(job):
    """share of tries as high as the whales, with the passages of ships drawn again"""
    C, u, s, who, V, seed = job
    rng = np.random.default_rng(1000 + seed)
    k = np.concatenate([np.flatnonzero(who == p) for p in rng.integers(who.max() + 1, size=who.max() + 1)])
    return (tries(C, u, lambda r: V[r.choice(k)], FEW, seed) >= s).mean()


def made(sd, rho):
    return lambda r: (lambda a, b: (sd * a, sd * (rho * a + np.sqrt(1 - rho * rho) * b)))(*r.normal(size=2))


if __name__ == "__main__":
    path = sys.argv[2]
    if sys.argv[1] == "count":
        for lag in LAGS:
            who, V = neighbours(path, lag)
            print(f"{lag} s from one stretch to the next: {len(V)} pairs in {who.max() + 1} passages")
        sys.exit()
    R = E.load([E.HERE.parent / f"{x}.csv.gz" for x in E.INSIDE + E.SOUTH])
    C = E.cases(R)
    u = E.encounters(C, R)
    north = np.array([c[0].startswith("aeon") for c in C])
    a, b = E.parts(C)
    s = a.sum() / b.sum()
    if sys.argv[1] == "after":
        for name, kw in [("as planned", {}), ("wrong sounds left in", dict(wrong=999)), ("less than 1.5 degrees a minute", dict(wrong=1.5)), ("wrong place may change it by 0.4", dict(steady=0.4)), ("by 0.1 only", dict(steady=0.1))] + [(f"without the ships at {k}", dict(skip=k)) for k in ("BLE", "CHB", "HAT", "JAX", "SAV", "VAC", "WIL")]:
            for lag in LAGS:
                who, V = neighbours(path, lag, **kw)
                x = tries(C, u, lambda r: V[r.integers(len(V))], 2000, 24)
                print(f"{name:34s} {lag} s: {len(V):3d} pairs, mean product {V.prod(1).mean():+7.3f}, correlation {np.corrcoef(V.T)[0, 1]:+.2f}: {x.mean():+.2f}, as high as the whales in {(x >= s).mean():.2%}", flush=True)
        for lag in LAGS:
            for place in ("VAC", "HAT", "CHB", "JAX"):
                print(f"{place} {lag} s: {len(neighbours(path, lag)[1]) - len(neighbours(path, lag, skip=place)[1])} pairs")
        sys.exit()
    ok = []
    for lag in LAGS:
        who, V = neighbours(path, lag)
        x = tries(C, u, lambda r: V[r.integers(len(V))], TRIES, 21)
        with Pool(3) as pool:
            p = np.array(pool.map(redraw, [(C, u, s, who, V, q) for q in range(REDRAWS)], chunksize=5))
        ok.append((x >= s).mean() < 0.025 and np.percentile(p, 95) < 0.05)
        print(f"ships, {lag} s from one stretch to the next: {len(V)} pairs, root mean square {np.sqrt((V ** 2).mean()):.2f}, mean product {V.prod(1).mean():+.3f}, correlation {np.corrcoef(V.T)[0, 1]:+.2f}")
        print(f"    THE TEST: {x.mean():+.2f} ({np.percentile(x, 2.5):+.2f} to {np.percentile(x, 97.5):+.2f}), as high as the whales ({s:+.3f}) in {(x >= s).mean():.2%}. Passages drawn again: 95% below {np.percentile(p, 95):.1%}", flush=True)
    print("BY THE RULE:", "A TURN ALONE DOES NOT MAKE IT" if all(ok) else "A TURN STAYS POSSIBLE")
    print("no vote, 180 s:")
    who, V = neighbours(path, 180)
    for name, m in (("Gulf of Maine", north), ("Virginia to Charleston Bump", ~north)):
        D = [c for c, k in zip(C, m) if k]
        a, b = E.parts(D)
        x = tries(D, u[m], lambda r: V[r.integers(len(V))], TRIES, 22)
        print(f"    {name:32s} {x.mean():+.2f} ({np.percentile(x, 2.5):+.2f} to {np.percentile(x, 97.5):+.2f}), as high as the whales ({a.sum() / b.sum():+.3f}) in {(x >= a.sum() / b.sum()).mean():.2%}")
    print("no vote, made-up rates of 0.66 degrees a minute with a correlation between hunters and new whale:")
    for rho in (-0.5, 0, 0.25, 0.5, 0.75, 1):
        x = tries(C, u, made(0.66, rho), 2000, 23)
        print(f"    {rho:+.2f}: {x.mean():+.2f}, as high as the whales in {(x >= s).mean():.1%}", flush=True)
