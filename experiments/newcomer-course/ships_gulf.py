"""Two readings for ships at the recorders inside the Gulf of Maine, fixed before anybody heard them. See plan-ships-gulf.md.

    python3 ships_gulf.py days                     the days asked for: recorder, day, new whales
    python3 ships_gulf.py needs                    how much the recorders may turn, from made-up turns. No ships
    python3 ships_gulf.py score stretches.csv      the two readings, once

stretches.csv: one row for each stretch of three minutes, with recorder, recording, ship, from_s, left_over, by_wrong_place, as in #3294, without those in
which heard minus true jumps by 3 degrees or more in half a minute"""
import collections
import csv
import datetime
import sys

import numpy as np

import elsewhere as E
import turns_on as T

sys.path.insert(0, str(E.HERE.parent / "adeon"))
import far as F                                       # noqa: E402

AWAY, NEAR, TRIES, REDRAWS, FEW = 3, 20.0, 2000, 200, 400          # days to a stranger, degrees to its bearing, as in ../aeon/again.py


def when(day):
    return datetime.date.fromisoformat(f"{day[-8:-4]}-{day[-4:-2]}-{day[-2:]}").toordinal()


def together():
    """two whales of one recording, as in ../aeon/again.py: cosine, both drifts (degrees a minute, error), strangers for each. Then the likeness"""
    files = {}
    for p in E.INSIDE:
        files.update(F.read(E.HERE.parent / f"{p}.csv.gz")[0])
    pool = [(d[:-8], when(d), w[:, 1].mean(), *rate(w)) for (_, d), v in files.items() for w in v]
    ps, pd, pb, pr, pe = (np.array([p[k] for p in pool]) for k in range(5))
    P = []
    for (name, d), whales in files.items():
        for i, a in enumerate(whales):
            for b in whales[:i]:
                lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
                p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (a, b))
                if hi - lo < F.OVERLAP or min(len(p), len(q)) < 4:
                    continue
                gap = float(F.turn(p[:, 1].mean() - q[:, 1].mean()))
                if abs(gap) >= F.APART:
                    near = [np.flatnonzero((ps == d[:-8]) & (abs(pd - when(d)) >= AWAY) & (abs(F.turn(pb - x[:, 1].mean())) < NEAR)) for x in (p, q)]
                    P.append(((name, d), np.cos(np.radians(gap)), rate(p), rate(q), near))
    y = np.array([c * z(a) * z(b) for _, c, a, b, _ in P])
    return P, pr, pe, y.sum() / abs(y).sum()


def rate(w):
    t = (w[:, 0] - w[:, 0].mean()) / 60
    b = (t @ w[:, 1]) / (t @ t)
    r = w[:, 1] - w[:, 1].mean() - b * t
    return b, float(np.sqrt(2 * max((r @ r) / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t)))


def z(a, turn=0.0):
    return float(np.clip((a[0] + turn) / a[1], -F.CUT, F.CUT))


def tries(P, pr, pe, one, n, seed):
    """one whale of each pair replaced by a stranger, both turned by one rate for each recording. one(random numbers): degrees a minute"""
    rng, out = np.random.default_rng(seed), []
    for _ in range(n):
        turn, y = {}, []
        for key, c, a, b, near in P:
            o = [(keep, m) for keep, m in ((b, near[0]), (a, near[1])) if len(m)]
            if not o:
                continue
            keep, m = o[rng.integers(len(o))]
            k = m[rng.integers(len(m))]
            r = turn.setdefault(key, one(rng))
            y.append(c * z(keep, r) * z((pr[k], pe[k]), r))
        y = np.array(y)
        out.append(y.sum() / abs(y).sum())
    return np.array(out)


def show(name, x, s):
    print(f"    {name:52s} {x.mean():+.2f} ({np.percentile(x, 2.5):+.2f} to {np.percentile(x, 97.5):+.2f}), as high as the whales in {(x >= s).mean():.1%}", flush=True)


def beside(path, C, u, s, lag, who, V):
    """no vote, proposed by Codex after its check of the fifth plan: every passage alike, and each recorder left out"""
    by = [np.flatnonzero(who == i) for i in np.unique(who)]
    show("    no vote, every passage alike", T.tries(C, u, lambda r: V[r.choice(by[r.integers(len(by))])], TRIES, 35), s)
    for site in sorted({r["recorder"] for r in csv.DictReader(open(path))}):
        W = T.neighbours(path, lag, wrong=999, skip=site)[1]
        if 0 < len(W) < len(V):
            show(f"    no vote, without {site}, {len(V) - len(W)} pairs", T.tries(C, u, lambda r: W[r.integers(len(W))], TRIES, 35), s)


if __name__ == "__main__":
    R = E.load([E.HERE.parent / f"{x}.csv.gz" for x in E.INSIDE])
    C = E.cases(R)
    if sys.argv[1] == "days":
        code = {}
        for p in E.INSIDE:
            for name, d in F.read(E.HERE.parent / f"{p}.csv.gz")[0]:
                code[d[:-8], name.split(".")[1][:13]] = name.split(".")[0]
        N = collections.Counter()
        for site, hour, *_ in C:
            t = datetime.datetime(2018, 1, 1) + datetime.timedelta(hours=hour + 1 / 7200)
            N[site, code[site, t.strftime("%Y%m%dT%H%M")[:13]], t.strftime("%Y%m%d")] += 1
        print("site,recorder,day,new_whales")
        for k, n in sorted(N.items()):
            print(*k, n, sep=",")
        sys.exit()
    u = E.encounters(C, R)
    a, b = E.parts(C)
    s = a.sum() / b.sum()
    P, pr, pe, q = together()
    print(f"new whales: {len(C)}, likeness {s:+.3f}. Two whales of one recording: {len(P)} pairs, likeness {q:+.3f}", flush=True)
    if sys.argv[1] == "needs":
        print("two whales heard at the same time, strangers and a made-up turn, root mean square in degrees a minute:")
        for v in (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.66, 0.8):
            show(f"{v}", tries(P, pr, pe, lambda r: r.normal(0, v), TRIES, 31), q)
        print("new whales, strangers, 0.66 degrees a minute, correlation between hunters and new whale:")
        for rho in (0, 0.25, 0.5, 0.75, 1):
            show(f"{rho}", T.tries(C, u, T.made(0.66, rho), TRIES, 32), s)
        sys.exit()
    path = sys.argv[2]
    print("READING 1, new whales and those heard before them")
    ok = []
    for lag in T.LAGS:
        who, V = T.neighbours(path, lag, wrong=999)
        x = T.tries(C, u, lambda r: V[r.integers(len(V))], TRIES, 33)
        p = [T.redraw((C, u, s, who, V, k)) for k in range(REDRAWS)]
        ok.append(None if len(V) < (30 if lag == 180 else 15) or who.max() + 1 < (15 if lag == 180 else 8) else (x >= s).mean() < 0.05 and np.percentile(p, 95) < 0.10)
        show(f"{lag} s, {len(V)} pairs in {who.max() + 1} passages", x, s)
        print(f"        passages drawn again: 95% below {np.percentile(p, 95):.1%}")
        beside(path, C, u, s, lag, who, V)
    print("    BY THE RULE:", "NO VERDICT, TOO FEW SHIPS" if None in ok else "A TURN ALONE DOES NOT MAKE IT" if all(ok) else "A TURN STAYS POSSIBLE")
    print("READING 2, two whales heard at the same time")
    K = [((r["recorder"], r["recording"], r["ship"]), float(r["left_over"])) for r in csv.DictReader(open(path)) if float(r["by_wrong_place"]) < T.STEADY]
    names = sorted({k for k, _ in K})
    who, V = np.array([names.index(k) for k, _ in K]), np.array([v for _, v in K])
    x = tries(P, pr, pe, lambda r: r.choice(V), TRIES, 34)
    p = []
    for k in range(REDRAWS):
        rng = np.random.default_rng(2000 + k)
        j = np.concatenate([np.flatnonzero(who == i) for i in rng.integers(len(names), size=len(names))])
        p.append((tries(P, pr, pe, lambda r: V[r.choice(j)], FEW, k) >= q).mean())
    by = [np.flatnonzero(who == i) for i in range(len(names))]
    show("    no vote, every passage alike", tries(P, pr, pe, lambda r: V[r.choice(by[r.integers(len(by))])], TRIES, 36), q)
    for site in sorted({k[0] for k in names}):
        j = np.array([i for i in range(len(V)) if names[who[i]][0] != site])
        if len(j):
            show(f"    no vote, without {site}, {len(V) - len(j)} stretches", tries(P, pr, pe, lambda r: V[r.choice(j)], TRIES, 36), q)
    show(f"{len(V)} stretches in {len(names)} passages, {np.sqrt((V ** 2).mean()):.2f} degrees a minute", x, q)
    print(f"        passages drawn again: 95% below {np.percentile(p, 95):.1%}")
    print("    BY THE RULE:", "NO VERDICT, TOO FEW SHIPS" if len(V) < 30 or len(names) < 15 else "A TURN ALONE DOES NOT MAKE IT" if (x >= q).mean() < 0.05 and np.percentile(p, 95) < 0.10 else "A TURN STAYS POSSIBLE")
