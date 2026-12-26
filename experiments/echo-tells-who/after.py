#!/usr/bin/env python3
"""Written after the count, to find out why rule 2 failed. No vote.

    python3 after.py KEEP-KNOWN KEEP-TEST > after.txt

KEEP-KNOWN has the clicks of phr_a_04 and phr_b_13, KEEP-TEST those of the seven recorders of the test (read.py cut).
"""
import csv, datetime, sys
import numpy as np
import judge as J, read as r

SETS = (("known", sys.argv[1], "known"), ("test", sys.argv[2], "test")); when = lambda t: f"{datetime.datetime.fromtimestamp(t, datetime.timezone.utc):%d %b %Y %H:%M:%S}"; KINDS = (("alike", J.ALIKE, 9.), ("between", J.UNLIKE, J.ALIKE), ("not alike", -9., J.UNLIKE)); T, X = {}, {}
for name, keep, stem in SETS:
    T[name] = J.load(f"{stem}-read.csv", f"{stem}-pairs.csv"); X[name] = {d: r.load(keep, d) for d in dict.fromkeys(T[name][0]["deployment"])}
split = lambda a: ", ".join(f"{((a >= lo) & (a < hi)).sum()} {w}" for w, lo, hi in KINDS)

print("A. ONE VOICE OR TWO, ONE PLACE OR TWO. Pairs up to 20 s apart, both spacings clear")
for name in T: C, P = T[name]; k = J.spacings(P); o = P["off"][k] <= J.SAME; a = P["alike"][k]; print(f"   {name:6s} one spacing ({o.sum()}): {split(a[o])}. Two spacings ({(~o).sum()}): {split(a[~o])}")
print("   two spacings by recorder: " + "; ".join(f"{d} {split(P['alike'][k][w])}" for name in T for C, P in [T[name]] for k in [J.spacings(P)] for d in dict.fromkeys(C["deployment"][P["i"][k]]) for w in [(C["deployment"][P["i"][k]] == d) & (P["off"][k] >= J.OTHER)] if w.any()))

print("\nB. TWO CALLS AT THE SAME MOMENT are two whales for sure, unless the second is an echo of the first (its gaps are those of the first)")
both = []
for name in T:
    C, P = T[name]; at = 0
    for d, (z, x, last) in X[name].items():
        t = z["clock"].astype(float); g = [np.array(v.split(), float) for v in z["gaps"]]; q = np.flatnonzero(C["twin"][at:at + len(t)] == 0); at += len(t)
        for m, i in enumerate(q):
            for j in q[m + 1:]:
                if t[j] > t[i] + last[i]: break
                copy = any(len(g[j]) <= len(g[i]) and np.abs(g[i][s:s + len(g[j])] - g[j]).max() < .5 for s in range(len(g[i]) - len(g[j]) + 1)); (h, *_), (e, *_) = r.answer(x[i]), r.answer(x[j]); a = r.alike(h, e, r.PAIR)[0]
                print(f"   {name:6s}{d} {when(t[i])}, the second {t[j] - t[i]:.2f} s later: " + ("an echo of the first" if copy else f"likeness {a:.2f}")); both += [] if copy else [(name, a)]
for name in (*T, "all"): a = np.array([v for n, v in both if n == name or name == "all"]); print(f"   {name}: {len(a)} pairs, {split(a)}")
f = np.concatenate([T[n][0]["stranger"] for n in T]); f = f[np.isfinite(f)]; print(f"   for comparison, calls an hour or more apart: {split(f)} of {len(f)}")

print("\nC. A FAULT OF THE PLAN. The pulses of a head repeat at twice and three times the spacing. If that is later than 6.6 ms, the third pulse stands in the fingerprint and brings some of the voice with it. plant.py could not see that, because its made calls end their voice at 6.6 ms. The same rules with a fingerprint from 10.4 ms on")
L = lambda v, n=2: f"{v[0]:.{n}f} ({v[1]:.{n}f} to {v[2]:.{n}f}; {v[3]:.{n}f} to {v[4]:.{n}f})"; r.LO = int(10.4 * r.F / 1e3)
for name in T:
    C, P = ({**q} for q in T[name]); H = [r.answer(x) if len(x) >= 3 else None for z, xs, _ in X[name].values() for x in xs]; s = C["steady"] = np.array([r.alike(h[1], h[2], r.HALF)[0] if h else np.nan for h in H]); i, j = P["i"], P["j"]
    P["alike"] = np.array([r.alike(H[a][0], H[b][0], r.PAIR)[0] for a, b in zip(i, j)]); P["steady"] = np.minimum(s[i], s[j]) >= J.STEADY; P["both_steady"] = np.maximum(np.sqrt(np.clip(s[i], .01, 1) * np.clip(s[j], .01, 1)), .1); o, v = J.rules(C, P)
    print(f"   {name:6s} rule 1: {o[1][0]:.0f} of 100 steady, {o[1][1]:.1f} of 100 by chance, {v[1]}. Rule 2: {L(o[2][0])}, {v[2]}. Rule 3: {L(o[3][0])}, evened out {o[3][4][0]:.2f}, {v[3]}. Rule 4: place {L(o[4][0], 0)}, spacing {L(o[4][2], 0)}, {v[4]}")
r.LO = int(r.FROM * r.F / 1e3)

print("\nD. HOW MUCH OF A FINGERPRINT IS ONE SINGLE COPY? Share of its energy within .5 ms of its highest place, steady calls; and how long it lives: of the pairs of calls that far apart, how many are alike")
for name in T:
    C, P = T[name]; at = 0
    for d, (z, xs, _) in X[name].items():
        n = len(xs); good = np.flatnonzero(C["steady"][at:at + n] >= J.STEADY); e = []
        for c in good: h = np.abs(r.answer(xs[c])[0]) ** 2; top = int(h.argmax()); e.append(h[max(0, top - 25):top + 26].sum() / h.sum())
        w = P["steady"] & (P["i"] >= at) & (P["i"] < at + n); at += n; v = [P["alike"][w & (P["apart"] > lo) & (P["apart"] <= hi)] for lo, hi in ((.5, 5), (5, 10), (10, 20), (20, 60))]
        if len(good) >= 20: print(f"   {d}: one copy holds {100 * np.median(e):.0f} of 100 in the middle, {len(good)} calls. Alike: " + ", ".join(f"{100 * np.mean(q >= J.ALIKE):.0f} of 100 ({len(q)}) at {s}" if len(q) > 9 else f"- ({len(q)}) at {s}" for q, s in zip(v, (".5 to 5 s", "5 to 10 s", "10 to 20 s", "20 to 60 s"))))

print("\nE. IS THE ECHO BLIND, SO THAT EVERY PLACE SOUNDS THE SAME? Share of pairs that are alike")
for name in T:
    C, P = T[name]; at = 0; v = []; w = P["clear"] & (P["off"] >= J.OTHER); n = lambda lo, hi: P["alike"][w & (P["apart"] > lo) & (P["apart"] <= hi)] >= J.ALIKE
    for d, (z, xs, _) in X[name].items():
        g = at + np.flatnonzero((C["steady"][at:at + len(xs)] >= J.STEADY) & (C["twin"][at:at + len(xs)] == 0)); H = {c: r.answer(xs[c - at])[0] for c in g}; at += len(xs)
        for m, i in enumerate(g): v += [r.alike(H[i], H[j], r.PAIR)[0] for j in g[m + 1:] if C["encounter"][i] == C["encounter"][j] and 180 <= C["clock"][j] - C["clock"][i] <= 600]
    v = np.array(v) >= J.ALIKE; print(f"   {name:6s} two calls of one encounter, 3 to 10 minutes apart: {v.sum()} of {len(v)}, {100 * v.mean():.0f} of 100. Two voices up to 20 s apart: {n(0, 20).sum()} of {len(n(0, 20))}. Two voices 20 to 60 s apart: {n(20, 60).sum()} of {len(n(20, 60))}")

print("\nF. IS THE TEST WORSE THAN THE KNOWN SOUND, OR ONLY SMALLER? Rule 2, whole encounters drawn by lot, 4000 draws")
D, rng = {}, np.random.default_rng(1)
for name in T: C, P = T[name]; k = J.spacings(P); f = J.rule2(P); u, q = np.unique(P["encounter"][k], return_inverse=True); M = [k[q == m] for m in range(len(u))]; D[name] = f(k), np.array([f(np.concatenate([M[m] for m in rng.integers(0, len(M), len(M))])) for _ in range(4000)])
d = D["known"][1] - D["test"][1]; print(f"   known {D['known'][0]:.2f}, test {D['test'][0]:.2f}, known less test {D['known'][0] - D['test'][0]:.2f} ({np.nanpercentile(d, 2.5):.2f} to {np.nanpercentile(d, 97.5):.2f})")

print("\nG. TWO VOICES, ONE PLACE. All clear spacings within 90 s around, in ms, with the seconds from the first call of the pair")
for name in T:
    C, P = T[name]; k = J.spacings(P); k = k[(P["off"][k] >= J.OTHER) & (P["alike"][k] >= J.ALIKE)]
    for q in k:
        i, j = P["i"][q], P["j"][q]; w = np.flatnonzero((C["encounter"] == C["encounter"][i]) & C["clear"] & (C["twin"] == 0) & (np.abs(C["clock"] - C["clock"][i]) <= 90)); print(f"   {name:6s}{C['deployment'][i]} {when(C['clock'][i])}  {C['spacing'][i]:.2f} then {C['spacing'][j]:.2f}, likeness of the echoes {P['alike'][q]:.2f}, of the rows {P['row'][q]:.2f} | " + ", ".join(f"{t - C['clock'][i]:+.0f} s {s:.2f}" for t, s in zip(C["clock"][w], C["spacing"][w])))
    print(f"   {name}: {len(k)} pairs in {len(set(P['encounter'][k]))} encounters")

print("\nH. A FAULT OF THE LIST. The finder behind calls.csv added up energy in too few digits, found by @GusevV1987 in #2975. With the fault mended 29 of the calls behind #3086 are not found again (fell-out.csv), 25 of them on the known recorders, 2 in the test and 2 at other places. The same rules without them")
gone = [(r["deployment"], float(r["clock"])) for r in csv.DictReader(open("fell-out.csv"))]
for name in T:
    C, P = ({**q} for q in T[name]); bad = np.array([any(d == e and abs(c - g) < .002 for e, g in gone) for d, c in zip(C["deployment"], C["clock"])]); keep = ~(bad[P["i"]] | bad[P["j"]]); C["steady"] = np.where(bad, np.nan, C["steady"]); o, v = J.rules(C, {k: a[keep] for k, a in P.items()})
    print(f"   {name:6s} {bad.sum()} calls and {(~keep).sum()} pairs less. Rule 1: {o[1][0]:.0f} of 100 steady, {v[1]}. Rule 2: {L(o[2][0])}, {o[2][1]} and {o[2][2]} pairs, {v[2]}. Rule 3: {L(o[3][0])}, evened out {o[3][4][0]:.2f}, {v[3]}. Rule 4: place {L(o[4][0], 0)}, spacing {L(o[4][2], 0)}, {v[4]}")
