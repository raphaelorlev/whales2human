#!/usr/bin/env python3
"""Does the echo off the ground tell who made the call? The counts of plan.md, from the two tables of read.py. No sound is needed.

    python3 judge.py read.csv pairs.csv [every-pair.csv]

Alike: the fingerprints of two calls have a likeness of .25 or more. Not alike: less than .15. Steady: the two halves of a call reach .3 with each other.
A clear spacing: the hump is 3.5 times the usual scatter or more, and odd and even clicks agree within .06 ms. One spacing: at most .1 ms apart. Two spacings: .15 ms or more apart. A second hump: 2 or more at twice the spacing.
Evened out: a likeness divided by how steady the two calls are in themselves, so that faint calls are not at a loss.
In brackets: 95 of 100 draws, first with whole encounters drawn by lot, then with stretches of five minutes.
"""
import csv, sys
import numpy as np
from scipy.stats import rankdata

ALIKE, UNLIKE, STEADY, HUMP, HALVES, SAME, OTHER, SECOND = .25, .15, .3, 3.5, .061, .101, .149, 2.
UP_TO, STRATA, SHORT = 20., ((.5, 5.), (5., 10.), (10., 20.)), (.6, 2.5)              # s
RULES = {1: (50., 2.), 2: (.65, .60), 3: (.65, .60), 4: (50., 37.)}; DRAWS = 2000
ENOUGH = {2: ((40, 10, 6), (15, 5)), 3: (40, 40, 6), 4: (30, 8)}                       # pairs of the one kind, pairs of the other, encounters; with fewer a rule is undecided


def told(a, b):
    """How often a value of a lies above one of b, 0 to 1. .5 is chance."""
    if not len(a) or not len(b): return np.nan
    r = rankdata(np.r_[a, b]); return (r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b))


def load(one, two):
    """Calls and pairs as arrays. Every pair carries what is known of its two calls."""
    num = lambda v: float(v) if v != "" else np.nan; A = list(csv.DictReader(open(one))); B = list(csv.DictReader(open(two))); at, C = {}, {}
    for r in A: at.setdefault(r["deployment"], []).append(r)
    for k in ("clicks", "level", "twin", "steady", "stranger", "spacing", "hump", "hump_at_twice", "spacing_odd", "spacing_even", "row_steady", "clock"): C[k] = np.array([num(r[k]) for d in at for r in at[d]])
    C["deployment"] = np.array([d for d in at for r in at[d]]); C["encounter"] = np.array([f"{d} {r['encounter']}" for d in at for r in at[d]]); base = dict(zip(at, np.cumsum([0] + [len(v) for v in at.values()])))
    C["clear"] = (C["hump"] >= HUMP) & (np.abs(C["spacing_odd"] - C["spacing_even"]) <= HALVES); P = {k: np.array([float(r[k]) for r in B]) for k in ("clock", "apart", "pause", "next", "alike", "shift", "row")}
    P["i"], P["j"] = (np.array([base[r["deployment"]] + int(r[k]) for r in B], int) for k in ("first", "second")); P["encounter"] = C["encounter"][P["i"]]; P["block"] = np.array([f"{e} {int(c // 300)}" for e, c in zip(P["encounter"], P["clock"])]); P["steady"] = np.minimum(C["steady"][P["i"]], C["steady"][P["j"]]) >= STEADY
    P["clear"] = C["clear"][P["i"]] & C["clear"][P["j"]]; P["off"] = np.abs(C["spacing"][P["i"]] - C["spacing"][P["j"]]); P["twice"] = np.minimum(C["hump_at_twice"][P["i"]], C["hump_at_twice"][P["j"]])
    for k, name in (("steady", "both_steady"), ("row_steady", "both_rows")): P[name] = np.maximum(np.sqrt(np.clip(C[k][P["i"]], .01, 1) * np.clip(C[k][P["j"]], .01, 1)), .1)
    P["as_loud"], P["young"] = -np.abs(C["level"][P["i"]] - C["level"][P["j"]]), -P["apart"]; return C, P


def limits(P, k, f, by, rng):
    g = P[by][k]; u, q = np.unique(g, return_inverse=True); M = [k[q == m] for m in range(len(u))]; r = [f(np.concatenate([M[m] for m in rng.integers(0, len(M), len(M))])) for _ in range(DRAWS)]; return np.nanpercentile(r, (2.5, 97.5))


def both(P, k, f, rng=None):
    """Value, limits by encounters, limits by five minutes."""
    rng = rng or np.random.default_rng(1); return (f(k), *limits(P, k, f, "encounter", rng), *limits(P, k, f, "block", rng)) if len(k) else (np.nan,) * 5


def spacings(P, up_to=UP_TO, twice=-9.): return np.flatnonzero((P["apart"] <= up_to) & P["clear"] & (P["twice"] >= twice) & ((P["off"] <= SAME) | (P["off"] >= OTHER)))
def by_spacing(P, what="alike"): return lambda k: told(P[what][k][P["off"][k] <= SAME], P[what][k][P["off"][k] >= OTHER])


def aged(P, kinds, what):
    """At equal age: in each of the three strata, how often the first kind of pair has the higher value; the mean, weighted by the number of pairs."""
    def f(k):
        o = []
        for lo, hi in STRATA:
            w = k[(P["apart"][k] > lo) & (P["apart"][k] <= hi)]; a, b = (P[what][w][m] for m in kinds(w))
            if len(a) and len(b): o.append((told(a, b), len(a) * len(b) / (len(a) + len(b))))
        return np.average([x for x, _ in o], weights=[w for _, w in o]) if o else np.nan
    return f


def rule2(P, what="alike"): return aged(P, lambda w: (P["off"][w] <= SAME, P["off"][w] >= OTHER), what)
def rule3(P, what="row"): return aged(P, lambda w: (P["alike"][w] >= ALIKE, P["alike"][w] < UNLIKE), what)


def share(P, what): return lambda k: 100 * np.mean(P["alike"][k] >= ALIKE) if what == "place" else 100 * np.mean(P["off"][k] <= SAME)
def quick(P): w = (P["next"] == 1) & (P["pause"] >= SHORT[0]) & (P["pause"] <= SHORT[1]); return np.flatnonzero(w & P["steady"]), np.flatnonzero(w & P["clear"])


def word(*parts):
    """Every part is (is there enough, does it hold)."""
    return "NOT HELD" if any(e and not h for e, h in parts) else "HELD" if all(e for e, _ in parts) else "UNDECIDED"


def rules(C, P):
    """The four verdicts and the numbers behind them."""
    o, v = {}, {}; P["alike_even"], P["row_even"] = P["alike"] / P["both_steady"], P["row"] / P["both_rows"]; one = lambda k: int((P["off"][k] <= SAME).sum()); two = lambda k: int((P["off"][k] >= OTHER).sum()); meets = lambda k: len(set(P["encounter"][k])); least = lambda have, want: all(x >= y for x, y in zip(have, want))
    q = (C["twin"] == 0) & np.isfinite(C["steady"]); f = C["stranger"][q]; f = f[np.isfinite(f)]; o[1] = 100 * np.mean(C["steady"][q] >= STEADY), 100 * np.mean(f >= ALIKE); v[1] = word((True, o[1][0] >= RULES[1][0] and o[1][1] <= RULES[1][1]))
    k, h = spacings(P), spacings(P, twice=SECOND); d = rule2(P); o[2] = both(P, k, d), one(k), two(k), meets(k), both(P, h, d), one(h), two(h), both(P, k, rule2(P, "alike_even")); r, s = o[2][0], o[2][7]; v[2] = word((least(o[2][1:4], ENOUGH[2][0]), r[0] >= RULES[2][0] and min(r[1], r[3]) > .5 and s[0] >= RULES[2][1]), (least(o[2][5:7], ENOUGH[2][1]), o[2][4][0] >= RULES[2][1]))
    k = np.flatnonzero((P["apart"] > STRATA[0][0]) & (P["apart"] <= UP_TO) & P["steady"]); r, s = both(P, k, rule3(P)), both(P, k, rule3(P, "row_even")); o[3] = r, int((P["alike"][k] >= ALIKE).sum()), int((P["alike"][k] < UNLIKE).sum()), meets(k), s; v[3] = word((least(o[3][1:4], ENOUGH[3]), r[0] >= RULES[3][0] and min(r[1], r[3]) > .5 and s[0] >= RULES[3][1]))
    a, b = quick(P); x, y = both(P, a, share(P, "place")), both(P, b, share(P, "spacing")); o[4] = x, len(a), y, len(b); v[4] = word((len(a) >= ENOUGH[4][0], min(x[1], x[3]) > RULES[4][0]), (len(b) >= ENOUGH[4][1], min(y[1], y[3]) > RULES[4][1])); return o, v


def main(one, two, out=None):
    C, P = load(one, two); o, v = rules(C, P); L = lambda v, n=2: f"{v[0]:.{n}f} ({v[1]:.{n}f} to {v[2]:.{n}f}; {v[3]:.{n}f} to {v[4]:.{n}f})"
    print(f"{len(C['twin'])} calls at {', '.join(dict.fromkeys(C['deployment']))}, {int(C['twin'].sum())} of them echoes in the list, {int((C['twin'] == 0).sum())} counted, {len(P['i'])} pairs up to 60 s apart\n")
    print(f"1. IS THERE A FINGERPRINT? {o[1][0]:.0f} of 100 calls are steady (asked: {RULES[1][0]:.0f} or more), and {o[1][1]:.1f} of 100 are alike with a call an hour or more away (asked: at most {RULES[1][1]:.0f}). {v[1]}")
    r, n, m, e, s, n2, m2, w = o[2]; print(f"2. JUDGED BY THE SPACING of the whale's own pulses, at equal age, pairs up to {UP_TO:.0f} s apart: {n} with one spacing, {m} with two, in {e} encounters. The fingerprint tells them apart {L(r)} (asked: {RULES[2][0]:.2f} or more, both ranges above .50), evened out {L(w)} (asked: {RULES[2][1]:.2f} or more). With spacings that show a second hump at twice the time, as pulses of a head do, {n2} and {m2} pairs: {L(s)} (asked: {RULES[2][1]:.2f} or more). {v[2]}")
    r, n, m, e, w = o[3]; print(f"3. JUDGED BY THE ROW of pulses, at equal age, steady calls: {n} pairs alike, {m} not alike, in {e} encounters. Told apart {L(r)} (asked: {RULES[3][0]:.2f} or more, both ranges above .50), evened out {L(w)} (asked: {RULES[3][1]:.2f} or more). {v[3]}")
    x, n, y, m = o[4]; print(f"4. WHO CALLS NEXT after a pause of {SHORT[0]} to {SHORT[1]} s? From the same place {L(x, 0)} of 100, {n} next calls between steady calls (asked: both lower ends above {RULES[4][0]:.0f}). With the same spacing {L(y, 0)} of 100, {m} next calls with two clear spacings (asked: both lower ends above {RULES[4][1]:.0f}). {v[4]}\n")
    k = spacings(P); print("Without a vote"); d = by_spacing(P); e = by_spacing(P, "young"); print(f"   rule 2 without regard to age: {L(both(P, k, d))}, and an ear that knows only the time, the younger the more alike: {L(both(P, k, e))}. At equal age that ear reaches {rule2(P, 'young')(k):.2f}")
    print(f"   rule 2 by an ear that knows only how steady the two calls are: {L(both(P, k, rule2(P, 'both_steady')))}"); q = np.flatnonzero((P["apart"] > STRATA[0][0]) & (P["apart"] <= UP_TO) & P["steady"]); print(f"   rule 3 by an ear that knows only how steady the two rows are: {L(both(P, q, rule3(P, 'both_rows')))}")
    print(f"   rule 2 by an ear that knows only the loudness, the nearer the more alike: {L(both(P, k, rule2(P, 'as_loud')))}. The fingerprint less that: {L(both(P, k, lambda q: rule2(P)(q) - rule2(P, 'as_loud')(q)))}")
    print(f"   rule 2 by the row of pulses, which holds the spacing itself: {L(both(P, k, rule2(P, 'row')))}")
    for words, w in (("alike", P["alike"][k] >= ALIKE), ("between", (P["alike"][k] >= UNLIKE) & (P["alike"][k] < ALIKE)), ("not alike", P["alike"][k] < UNLIKE)): print(f"   pairs {words}: one spacing in {(P['off'][k][w] <= SAME).sum()} of {w.sum()}" + (f", {L(both(P, k[w], share(P, 'spacing')), 0)} of 100" if w.sum() > 2 else ""))
    far = []
    for e_ in np.unique(C["encounter"]): w = np.flatnonzero((C["encounter"] == e_) & C["clear"] & (C["twin"] == 0)); i, j = np.triu_indices(len(w), 1); t, v = C["clock"][w], C["spacing"][w]; g = np.abs(t[i] - t[j]) > 300; far += list(np.abs(v[i] - v[j])[g] <= SAME)
    print(f"   by chance, two calls of one encounter more than five minutes apart: one spacing in {100 * np.mean(far) if far else np.nan:.0f} of 100, {len(far)} pairs\n")
    print("Next call after a pause of    steady pairs   alike   not alike  |  clear pairs   one spacing")
    for lo, hi in ((.3, .6), (.6, 1.5), (1.5, 2.5), (2.5, 5), (5, 10), (10, 20), (20, 60)):
        w = (P["next"] == 1) & (P["pause"] > lo) & (P["pause"] <= hi); a, b = w & P["steady"], w & P["clear"]; f = lambda v: f"{100 * v.mean():3.0f}%" if len(v) else "  - "; print(f"   {lo:>4} to {hi:>3} s                 {a.sum():5d}        {f(P['alike'][a] >= ALIKE)}      {f(P['alike'][a] < UNLIKE)}     |     {b.sum():4d}          {f(P['off'][b] <= SAME)}")
    print("\nRecorder        calls  steady  clear spacing   pairs with one, two spacings   told apart")
    for dep in dict.fromkeys(C["deployment"]): c = (C["deployment"] == dep) & (C["twin"] == 0); w = k[C["deployment"][P["i"][k]] == dep]; print(f"   {dep:12s} {c.sum():5d}   {100 * np.mean(C['steady'][c] >= STEADY):3.0f}%     {100 * np.mean(C['clear'][c]):3.0f}%            {(P['off'][w] <= SAME).sum():4d} {(P['off'][w] >= OTHER).sum():4d}                {rule2(P)(w):.2f}")
    if out:
        with open(out, "w", newline="") as f_:
            w = csv.writer(f_, lineterminator="\n"); w.writerow("encounter first_clock apart_s alike row spacing_first spacing_second one_spacing".split())
            for q in k: w.writerow([P["encounter"][q], f"{P['clock'][q]:.3f}", P["apart"][q], P["alike"][q], P["row"][q], C["spacing"][P["i"][q]], C["spacing"][P["j"][q]], int(P["off"][q] <= SAME)])


if __name__ == "__main__": main(*sys.argv[1:])
