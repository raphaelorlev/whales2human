"""What could the test see? Encounters like the two large ones of the open part, copied with moves of their own. Moved codas only.

python3 power.py FOUND.pkl"""

import pickle
import sys

import listeners as L
import numpy as np


def copies(q, k, rng):
    return np.concatenate([q[rng.permutation(len(q))][:, [i % q.shape[1]]] for i in range(k)], 1)


def share(got, what):
    return f"{100 * got.count(what) / len(got):3.0f}%"


if __name__ == "__main__":
    some, rng = L.encounters(pickle.load(open(sys.argv[1], "rb"))), np.random.default_rng(3)
    a, b = L.pauses(some, "codas")[1:], L.paces(some, "codas")[1:]
    for k in (4, 6, 8, 10):
        A, B = copies(a, k, rng), copies(b, k, rng)
        print(f"{k} encounters, {A[:, :, 2].sum(1).mean():.0f} pairs of coda and listener, {B[:, :, 1].sum(1).mean():.0f} bouts")
        for q in (0, 0.05, 0.08, 0.1, 0.15):
            got = []
            for s in range(200):
                r = A[s].copy()
                r[:, 0] += rng.binomial((r[:, 2] - r[:, 0] - r[:, 1]).astype(int), q)
                v = L.hush.verdict(r, np.delete(A, s, 0))
                got.append(
                    "found" if v["p"] <= 0.05 and v["half"] < v["x"] else "none" if v["p"] > 0.05 and abs(v["x"]) + v["half"] <= L.hush.SMALL else "open"
                )
            print(f"   {q:.0%} more listeners pause: found {share(got, 'found')}, 'no change of more than 8 points' {share(got, 'none')}")
        for q in (0, 0.03, 0.04, 0.05, 0.07):
            got = []
            for s in range(200):
                r = B[s].copy()
                r[:, 0] += q * r[:, 1]
                got.append(L.pace_of.reading(r, np.delete(B, s, 0), floors=False))
            print(f"   the pace of all changes by {q:.0%}: found {share(got, 'changes after a coda')}, 'at most 4%' {share(got, 'at most 4%')}")
