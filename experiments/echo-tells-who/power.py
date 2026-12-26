#!/usr/bin/env python3
"""What can the test see? Written and run before any recorder of the test was read.

    python3 power.py known-read.csv known-pairs.csv 814 200 > power.txt

Whole encounters of the two known recorders are drawn by lot until they hold as many calls as the test has. Then the rules of judge.py are asked, 200 times, in three worlds:
as known: nothing is changed. Half deaf: in every second call, by lot, the fingerprint is replaced by one that means nothing. No link: the fingerprints are as they are, but among pairs of one encounter and one age they are dealt out anew, so they know nothing of the caller.
"""
import sys
from multiprocessing import get_context
import numpy as np
import judge as J


def draw(seed):
    world, seed = seed; rng = np.random.default_rng(seed); names = np.unique(C["encounter"]); c = {k: [] for k in C}; p = {k: [] for k in P}; n = m = 0
    while n < WANT:
        e = names[rng.integers(len(names))]; a, b = np.flatnonzero(C["encounter"] == e), np.flatnonzero(P["encounter"] == e); new = np.full(len(C["encounter"]), -1); new[a] = n + np.arange(len(a))
        for k in C: c[k].append(C[k][a] if k != "encounter" else np.array([f"{m} {e}"] * len(a)))
        for k in P: p[k].append(new[P[k][b]] if k in "ij" else np.array([f"{m} {x}" for x in P[k][b]], "U60") if k in ("encounter", "block") else P[k][b])
        n += len(a); m += 1
    c = {k: np.concatenate(v) for k, v in c.items()}; p = {k: np.concatenate(v) for k, v in p.items()}; p["i"], p["j"] = p["i"].astype(int), p["j"].astype(int); f = C["stranger"][np.isfinite(C["stranger"])]
    if world == "half deaf": deaf = rng.random(n) < .5; c["steady"] = np.where(deaf, rng.choice(f, n), c["steady"]); w = deaf[p["i"]] | deaf[p["j"]]; p["alike"] = np.where(w, rng.choice(f, len(w)), p["alike"]); p["steady"] = p["steady"] & ~w; p["both_steady"] = np.maximum(np.sqrt(np.clip(c["steady"][p["i"]], .01, 1) * np.clip(c["steady"][p["j"]], .01, 1)), .1)
    if world == "no link":
        age = np.digitize(p["apart"], (5, 10, 20)); key = np.array([f"{e} {a}" for e, a in zip(p["encounter"], age)])
        for u in np.unique(key): w = np.flatnonzero(key == u); q = rng.permutation(w); p["alike"][w], p["steady"][w], p["both_steady"][w] = p["alike"][q], p["steady"][q], p["both_steady"][q]
    o, v = J.rules(c, p); return [v[k] == "HELD" for k in (1, 2, 3, 4)] + [v[k] == "UNDECIDED" for k in (1, 2, 3, 4)] + [o[2][0][0], o[2][4][0], o[3][0][0], o[2][1], o[2][2], o[2][5], o[2][6], o[4][1], o[4][3]]


if __name__ == "__main__":
    C, P = J.load(*sys.argv[1:3]); WANT, TRIES = int(sys.argv[3]), int(sys.argv[4]); J.DRAWS = 300; print(f"{TRIES} tries of {WANT} calls drawn from {len(np.unique(C['encounter']))} encounters at {' and '.join(dict.fromkeys(C['deployment']))}. In each the ranges come from {J.DRAWS} draws")
    with get_context("fork").Pool(4) as pool:
        for world in ("as known", "half deaf", "no link"):
            R = np.array(pool.map(draw, [(world, s) for s in range(TRIES)], 5), float); m = np.nanmedian(R, 0); print(f"{world}: rules 1 to 4 hold in {', '.join(f'{100 * x:.0f}' for x in R[:, :4].mean(0))} of 100 tries and are undecided in {', '.join(f'{100 * x:.0f}' for x in R[:, 4:8].mean(0))}. In the middle: told apart by rule 2 {m[8]:.2f}, with a second hump {m[9]:.2f}, by rule 3 {m[10]:.2f}; {m[11]:.0f} and {m[12]:.0f} pairs with one and two spacings, {m[13]:.0f} and {m[14]:.0f} with a second hump, {m[15]:.0f} and {m[16]:.0f} next calls", flush=True)
