#!/usr/bin/env python3
"""Do rules 2 and 3 hold within one day? Pairs only against pairs of the same recorder, the same day (UTC) and the same class of age, and never two pairs that share a call. No sound is needed.

    python3 days.py read.csv pairs.csv

The plan holds pairs of equal age against each other, whatever their day. So a day with many alike echoes and alike pulses can lift the score, although within that day nothing goes together. @alitsvin asked for this in pull request 3265. This program is our own, written from the words there.
Three ways to put the days together: every day counts the same, or as much as its pairs, na x nb / (na + nb), or as much as its comparisons. In brackets: 95 of 100 draws of whole days by lot.
"""
import csv, sys
from datetime import datetime, timezone
import numpy as np
from judge import ALIKE, OTHER, SAME, STRATA, UNLIKE, UP_TO, load, rule2, rule3, spacings

DRAWS = 4000


def by_day(P, where, day, age, a, b, value):
    """For each recorder and day: every pair of kind a against every pair of kind b, if they are of one age and share no call."""
    o = {}
    for p in a:
        for q in b:
            if where[p] != where[q] or day[p] != day[q] or age[p] != age[q]: continue
            if {P["i"][p], P["j"][p]} & {P["i"][q], P["j"][q]}: continue
            o.setdefault((day[p], where[p]), []).append((float(value[p] > value[q]) + .5 * float(value[p] == value[q]), p, q))
    return dict(sorted(o.items()))


def together(o):
    """the days put together in three ways: (words, value, its 95% limits, least and most without one day)"""
    x = list(o.values()); v = np.array([np.mean([w for w, _, _ in q]) for q in x]); n = np.array([len(q) for q in x], float); two = [(len({p for _, p, _ in q}), len({r for _, _, r in q})) for q in x]
    pairs = np.array([i * j / (i + j) for i, j in two]); m = len(v); draw = np.random.default_rng(1).integers(0, m, (DRAWS, m)); out = []
    for words, w in (("every day counts the same", np.ones(m)), ("a day counts as its pairs", pairs), ("a day counts as its comparisons", n)):
        r = (v * w)[draw].sum(1) / w[draw].sum(1); L = [np.average(np.delete(v, i), weights=np.delete(w, i)) for i in range(m)]; out.append((words, np.average(v, weights=w), *np.percentile(r, (2.5, 97.5)), min(L), max(L)))
    return out


def show(P, name, kinds, a, b, value, plan, where, day, age):
    o = by_day(P, where, day, age, a, b, value); every = np.r_[a, b]
    print(f"{name}\n   {len(a)} pairs {kinds[0]}, {len(b)} pairs {kinds[1]}, from {len(set(P['encounter'][every]))} encounters on {len(set(day[every]))} days at {len(set(where[every]))} recorders. Told apart as in the plan: {plan:.2f}")
    print(f"   Day          recorder   encounters   pairs {kinds[0]}, {kinds[1]}   comparisons   told apart")
    for (d, r), x in o.items():
        one, two = {p for _, p, _ in x}, {q for _, _, q in x}; print(f"   {d}   {r}   {len(set(P['encounter'][list(one | two)])):6d}   {len(one):14d} {len(two):7d}   {len(x):17d}   {np.mean([w for w, _, _ in x]):10.2f}")
    n = np.sort([len(x) for x in o.values()]); print(f"   {len(o)} days have both kinds, {n.sum()} comparisons, the two busiest days {n[-2:].sum()} of them")
    for words, v, lo, hi, least, most in together(o): print(f"   {words:32s} {v:.2f} ({lo:.2f} to {hi:.2f}), without each day in turn {least:.2f} to {most:.2f}")
    print()


def main(one, two):
    C, P = load(one, two); day = np.array([datetime.fromtimestamp(c, timezone.utc).strftime("%Y-%m-%d") for c in P["clock"]]); where = C["deployment"][P["i"]]
    age = np.digitize(P["apart"], [lo for lo, _ in STRATA], right=True); k = spacings(P); k = k[P["apart"][k] > STRATA[0][0]]
    show(P, "Rule 2, judged by the spacing: are the echoes of one voice more alike than those of two?", ("one voice", "two voices"), k[P["off"][k] <= SAME], k[P["off"][k] >= OTHER], P["alike"], rule2(P)(k), where, day, age)
    print("   Ears that know less, asked of the same pairs. As planned, then within one day: every day the same, a day as its pairs")
    for words, what in (("only how loud the two calls are", "as_loud"), ("only how long ago the first one was", "young"), ("only how steady the two echoes are", "both_steady")):
        (_, v, lo, hi, _, _), (_, w, low, high, _, _), _ = together(by_day(P, where, day, age, k[P["off"][k] <= SAME], k[P["off"][k] >= OTHER], P[what])); print(f"   {words:36s} {rule2(P, what)(k):.2f}   {v:.2f} ({lo:.2f} to {hi:.2f})   {w:.2f} ({low:.2f} to {high:.2f})")
    print()
    q = np.flatnonzero((P["apart"] > STRATA[0][0]) & (P["apart"] <= UP_TO) & P["steady"])
    show(P, "Rule 3, judged by the row of pulses: are the rows of one echo more alike than those of two?", ("one echo", "two echoes"), q[P["alike"][q] >= ALIKE], q[P["alike"][q] < UNLIKE], P["row"], rule3(P)(q), where, day, age)


if __name__ == "__main__": main(*sys.argv[1:])
