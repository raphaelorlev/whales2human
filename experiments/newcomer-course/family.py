"""Could recorders turn now and then in a way that whales at the entrance of the Gulf do not show, and still make the likeness inside the Gulf (T-2233)?

    python3 family.py              turns, pairs 12 to 90 degrees apart at the entrance
    python3 family.py 30           only pairs less than 30 degrees apart, where hardly any common way leads between the two
    python3 family.py 90 half      in half of the recordings with one pair the whales go round opposite ways, as if a common way led between them
    python3 family.py times        how long the two whales are heard together in both places. A turn to and fro counts by what is left of it over that time

After Codex found that the limit of still.py holds for steady turns with normal rates only: a recorder that turns fast in one recording of ten has a large
root mean square and a small mean product. So here the turns are a family: a share of the recordings with a turn, and a rate of one size, either way round.
Each member is put into both places. The entrance has two readings, pairs 12 to 90 degrees apart, encounters drawn, intervals widened as in still.py:
the mean product of the two drifts, and the share of pairs that both drift by 2 errors or more the same way round, less those the opposite way.
A member is hidden if both readings of the real whales reach as high as its mean. After the scores, no vote"""
import sys

import numpy as np

import ships_gulf as G
import still as W

SHARES, RATES, WORLDS, TRIES, STRONG = (0.05, 0.1, 0.125, 0.15, 0.2, 0.3, 0.5, 0.75, 1), (0.1, 0.15, 0.2, 0.225, 0.25, 0.3, 0.35, 0.4, 0.6, 1, 1.5, 2.5), 300, 1000, 2.0


def strong(x, turn=0.0, sign=(1, 1)):
    a, b = ((x[:, 4 + 2 * i] * sign[i] + turn) / x[:, 5 + 2 * i] for i in (0, 1))
    return np.where(np.minimum(abs(a), abs(b)) >= STRONG, np.sign(a * b), 0.0)


def limit(x, y):
    rng = np.random.default_rng(1)
    s, (lo, hi) = W.mean(y, x[:, 8]), W.interval(x, y, rng)
    f = W.widening(np.bincount(np.unique(x[:, 0], return_inverse=True)[1], x[:, 8]))
    return s, lo, hi, s + f * (hi - s)


def times():
    """minutes from the first to the last common one"""
    import collections
    here, real = [], W.drift
    W.drift = lambda m, a: (here.append(np.ptp(m)), real(m, a))[1]
    x = W.pairs(W.GROUPS["entrance"])
    W.drift, there = real, collections.deque()
    rate = G.rate
    G.rate = lambda w: (there.append(np.ptp(w[:, 0]) / 60), rate(w))[1]
    P = G.together()[0]
    # together() asks for the drift of every whale first, for the strangers, then for both whales of each pair
    there = list(there)[-2 * len(P):]
    for name, v in (("entrance", here), ("inside the Gulf", there)):
        print(f"{name}: {len(v) // 2} pairs, minutes heard together " + ", ".join(f"{q}% {np.percentile(v, q):.1f}" for q in (10, 25, 50, 75, 90)))


if __name__ == "__main__":
    if sys.argv[1:] == ["times"]:
        sys.exit(times())
    if len(sys.argv) > 1:
        W.NEAR = float(sys.argv[1])
    x = W.pairs(W.GROUPS["entrance"])
    lone = np.flatnonzero(x[:, 8] == 1) if len(sys.argv) > 2 else []
    one, two = limit(x, W.alike(x)), limit(x, strong(x))
    print(f"entrance, {len(x)} pairs 12 to {W.NEAR:.0f} degrees apart" + (f", {len(lone)} alone in their recording, half of these the opposite way round" if len(lone) else ""))
    print("    mean product {:+.2f} ({:+.2f} to {:+.2f}, widened to {:+.2f})".format(*one))
    print("    both strong, same way less opposite ways {:+.3f} ({:+.3f} to {:+.3f}, widened to {:+.3f})".format(*two), flush=True)
    P, pr, pe, q = G.together()
    r = np.unique(x[:, 1], return_inverse=True)[1]
    rng, worst, every = np.random.default_rng(7), [], []
    print(f"inside the Gulf, likeness {q:+.3f}. For each turn: mean product and strong pairs at the entrance, how often strangers inside are as much alike")
    for share in SHARES:
        for v in RATES:
            A = []
            for _ in range(WORLDS):
                t = (v * rng.choice([-1, 1], r.max() + 1) * (rng.random(r.max() + 1) < share))[r]
                s = rng.choice([-1, 1], size=(2, len(x)))
                k = [i for i in lone if rng.random() < 0.5]
                s[1, k] = -s[0, k] * np.sign(x[k, 4] * x[k, 6])
                A.append((W.mean(W.alike(x, t, s), x[:, 8]), W.mean(strong(x, t, s), x[:, 8])))
            m = np.mean(A, 0)
            by = [m[0] <= one[3], m[1] <= two[3]]
            high = (G.tries(P, pr, pe, lambda g: v * g.choice([-1, 1]) * (g.random() < share), TRIES, 71) >= q).mean()
            every.append((high, share, v, by[0]))
            if all(by):
                worst.append((high, share, v))
            print(f"    {share:4.0%} of recordings, {v:5.3f} degrees a minute: {m[0]:+.2f}, {m[1]:+.3f}, {high:6.1%}  {'hidden at the entrance' if all(by) else 'hidden from the mean alone' if by[0] else 'hidden from the strong pairs alone' if by[1] else ''}", flush=True)
    high, share, v = max(worst)
    mean_only = max((h, a, b) for h, a, b, ok in every if ok)
    print(f"  Hidden from the mean, whatever the strong pairs show: at worst {mean_only[0]:.1%} ({mean_only[1]:.0%} of recordings at {mean_only[2]} degrees a minute)")
    print(f"  THE WORST TURN THAT THE ENTRANCE HIDES: {share:.0%} of recordings at {v} degrees a minute, as much alike as our whales in {high:.1%}")
