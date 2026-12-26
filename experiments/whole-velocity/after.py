"""Looks made after the score of velocity.py, none of them planned. See plan.md.

    python3 after.py > after.txt          ten minutes. With as-scored behind it, the looks at the first score"""
import collections

import numpy as np

import velocity as V
from velocity import BASE, NOW, SEEN, cases, load, slope


def factor(w, seed, worlds=4000, draws=2000):
    """as velocity.widening, with other random numbers and more of them"""
    rng, n = np.random.default_rng(seed), len(w)
    k = np.random.default_rng(seed + 100).multinomial(n, np.full(n, 1 / n), size=draws) * w
    k, light, best = k / k.sum(1, keepdims=True), np.minimum(w.mean() / w, 100), 1.0
    for skew in (False, True):
        for own in (1, 0.5, 0):
            e = rng.normal(size=(worlds, n))
            if skew:
                e = (e * (0.4 * e + np.sqrt(0.84) * rng.normal(size=e.shape)) - 0.4) / np.sqrt(1.16)
            v = e * np.sqrt(own + (1 - own) * light / light.mean())
            m, (lo, hi) = v @ w / w.sum(), np.percentile(v @ k.T, [2.5, 97.5], axis=1)
            best = max(best, np.quantile(np.where(m > 0, m / np.maximum(m - lo, 1e-12), m / np.minimum(m - hi, -1e-12)), 0.95))
    return best


def edge(name, a, g):
    q = np.random.default_rng(9).integers(len(a), size=(100000, len(a)))
    lo, s, r = np.percentile(np.concatenate([g[k].sum(1) / a[k].sum(1) for k in np.array_split(q, 20)]), 2.5), g.sum() / a.sum(), []
    r = [s - factor(a, seed) * (s - lo) for seed in range(20, 29)]
    signs = np.random.default_rng(3).choice([-1.0, 1.0], size=(200000, len(g)))
    print(f"{name}: slope {s:+.2f}, lower end drawn {lo:+.3f}, widened with nine sets of random numbers {min(r):+.3f} to {max(r):+.3f}, middle {np.median(r):+.3f}, above 0 in {sum(x > 0 for x in r)} of 9. "
          f"Days turned round at random reach as much in {(abs(signs @ g) >= abs(g.sum())).mean():.2%}", flush=True)


def usual(F, apart=72):
    """for each recording the most likely velocity of all whales of the same recorder more than three days away"""
    by = collections.defaultdict(list)
    for (d, day, h), W in F.items():
        by[d].append((h, [q for w in W.values() for q in w.values()]))
    return {(d, h): V.velocity([q for h2, Q in by[d] if abs(h2 - h) > apart for q in Q], V.OWN, V.GROUP) for d in by for h, _ in by[d]}


def tagged(F):
    """cases with the usual velocity of the recorder's own season as one more forecast"""
    U, X, D = usual(F), [], []
    for key, W in F.items():
        near = {k: v for k, v in F.items() if k[0] == key[0] and abs(k[2] - key[2]) <= 1.6}
        x, d = cases(near)
        # only the rows of this recording: made again alone, in the same order as cases() takes them
        n = 0
        for k2, W2 in near.items():
            m = sum(2 for k in W2 for i, a in W2[k].items() if i in W2.get(k + 1, ()) and any(j in a["apart"] for j in W2[k]))
            if k2 == key and m:
                u = U[key[0], key[2]]
                ang = [q for k in W2 for i, a in W2[k].items() if i in W2.get(k + 1, ()) and any(j in a["apart"] for j in W2[k]) for q in (W2[k + 1][i] if V.AS_SCORED else a)["u"] @ u]
                X.append(np.column_stack([x[n:n + m], ang]))
                D.append(d[n:n + m])
            n += m
    return np.concatenate(X), np.concatenate(D)


if __name__ == "__main__":
    first, F = cases(load(V.FIRST))[0], load(V.TEST)
    X, d = cases(F)
    k, t = X[:, 2] == 0, first[first[:, 2] == 0]
    a, g = slope(X[k], d[k], BASE + [SEEN], t)
    days = np.unique(d[k])
    print("1. How safe is the lower end?")
    edge("  the planned score", a, g)
    z = ~V.doubtful(days)
    edge("  without days of other animals", a[z], g[z])
    edge("  whole velocity", *slope(X, d, BASE + [SEEN], first))
    o = np.argsort(-a)
    print("  the five days that count most: " + ", ".join(f"{days[i]} {a[i] / a.sum():.0%} of the weight, slope {g[i] / a[i]:+.2f}" for i in o[:5]))
    for n in (2, 3):
        V.say(f"  without the {n} heaviest", np.delete(a, o[:n]), np.delete(g, o[:n]))
    print("2. Whales of other days did not give 0. Is it the usual velocity of that season?")
    (Y, e), (T, _) = tagged(F), tagged(load(V.FIRST))
    y, u = Y[:, 2] == 0, T[:, 2] == 0
    last = Y.shape[1] - 6
    assert len(Y) == len(X)
    V.say("  the usual velocity itself, beside base and instrument", *slope(Y[y], e[y], BASE + [SEEN], T[u], last))
    V.say("  neighbours, with the usual velocity in the base", *slope(Y[y], e[y], BASE + [SEEN, last], T[u]))
    V.say("  the same, whole velocity", *slope(Y, e, BASE + [SEEN, last], T))
    print("   weights of base and usual velocity from the other days of the test itself, since the usual velocity of one season need not count as much in another")
    V.say("  neighbours, without the usual velocity", *V.crossed(slope, Y[y], e[y], BASE + [SEEN]))
    V.say("  neighbours, with the usual velocity in the base", *V.crossed(slope, Y[y], e[y], BASE + [SEEN, last]))
    V.say("  the usual velocity, with the neighbours in the base", *V.crossed(slope, Y[y], e[y], BASE + [SEEN, NOW], last))
    r = []
    for s in range(20):
        P, q = cases(F, np.random.default_rng(s))
        w = P[:, 2] == 0
        b, c = slope(P[w], q[w], BASE + [SEEN], t)
        r.append([np.array([v[np.unique(q[w]) == x].sum() for x in days]) for v in (b, c)])
    B, C = np.mean(r, 0)
    V.say("  strangers, 20 draws together", B[B > 0], C[B > 0])
    j = np.random.default_rng(1).integers(len(a), size=(20000, len(a)))
    m = g[j].sum(1) / a[j].sum(1) - C[j].sum(1) / B[j].sum(1)
    print(f"  neighbours less strangers {g.sum() / a.sum() - C.sum() / B.sum():+.2f} ({np.percentile(m, 2.5):+.2f} to {np.percentile(m, 97.5):+.2f})")
    print("3. All three seasons and four places together, every day foretold with weights from all other days. The first season chose the method, so this is a summary and no test")
    A, D = np.concatenate([X[k], t]), np.concatenate([d[k], cases(load(V.FIRST))[1][first[:, 2] == 0]])
    a, g = V.crossed(slope, A, D, BASE + [SEEN])
    V.say("  away from the recorder", a, g)
    edge("  the same", a, g)
    edge("  without days of other animals", *V.crossed(slope, A[~V.doubtful(D)], D[~V.doubtful(D)], BASE + [SEEN]))
    o = np.argsort(-a)
    V.say("  without the 2 heaviest", np.delete(a, o[:2]), np.delete(g, o[:2]))
    V.say("  no day heavier than the tenth heaviest", a * np.minimum(1, a[o[9]] / a), g * np.minimum(1, a[o[9]] / a))
    a, g = V.crossed(V.gain, A, D, BASE)
    V.say("  squared error that goes away", a, g, share=True)
