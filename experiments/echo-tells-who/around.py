#!/usr/bin/env python3
"""What if we had drawn the lines elsewhere, or left something out? Rules 2, 3 and 4 of judge.py again, from the same two tables. No vote.

    python3 around.py read.csv pairs.csv > around.txt
"""
import datetime, sys
import numpy as np
import judge as J

C, P = J.load(*sys.argv[1:3]); ALL = np.arange(len(P["i"])); f2, f3 = J.rule2(P), J.rule3(P); one, two = (lambda k: int((P["off"][k] <= J.SAME).sum())), (lambda k: int((P["off"][k] >= J.OTHER).sum()))
steady = lambda: np.flatnonzero((P["apart"] > J.STRATA[0][0]) & (P["apart"] <= J.UP_TO) & P["steady"]); pc = lambda v: f"{100 * np.mean(v):3.0f} of 100" if len(v) else "none"
day = lambda k: len({datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date() for t in P["clock"][k]}); sums = lambda k: f"{len(set(P['encounter'][k]))} encounters on {day(k)} days at {len({e.split()[0] for e in P['encounter'][k]})} recorders"


def clear(height=J.HUMP, halves=J.HALVES): c = (C["hump"] >= height) & (np.abs(C["spacing_odd"] - C["spacing_even"]) <= halves); return c[P["i"]] & c[P["j"]]


print("RULE 2, judged by the spacing, at equal age"); k = J.spacings(P); print(f"   as in the plan                                      {f2(k):.2f}   {one(k):4d} and {two(k):3d} pairs, {sums(k)}")
for h in (4., 5., 6.): q = k[clear(h)[k]]; print(f"   humps of {h:.0f} times the scatter or more                 {f2(q):.2f}   {one(q):4d} and {two(q):3d}")
q = k[clear(halves=.021)[k]]; print(f"   odd and even clicks within .02 ms                   {f2(q):.2f}   {one(q):4d} and {two(q):3d}")
for a, b in ((.041, .099), (.101, .199), (.101, .299), (.201, .299)):
    J.SAME, J.OTHER = a, b; q = J.spacings(P); print(f"   one spacing up to {a - .001:.2f} ms, two from {b + .001:.2f} ms        {f2(q):.2f}   {one(q):4d} and {two(q):3d}")
J.SAME, J.OTHER = .101, .149
for s in J.STRATA: q = k[(P["apart"][k] > s[0]) & (P["apart"][k] <= s[1])]; print(f"   only calls {s[0]:>4} to {s[1]:>4} s apart                       {J.by_spacing(P)(q):.2f}   {one(q):4d} and {two(q):3d}")
q = k[P["steady"][k]]; print(f"   only steady calls                                   {f2(q):.2f}   {one(q):4d} and {two(q):3d}")
o = []
for e in np.unique(P["encounter"][k]):
    for s in J.STRATA:
        q = k[(P["encounter"][k] == e) & (P["apart"][k] > s[0]) & (P["apart"][k] <= s[1])]; x, y = one(q), two(q)
        if x and y: o.append((J.by_spacing(P)(q), x * y / (x + y), e))
print(f"   only pairs of one encounter against each other      {np.average([a for a, _, _ in o], weights=[b for _, b, _ in o]):.2f}   {len({e for *_, e in o})} encounters that have both kinds" if o else "   no encounter has both kinds")
u, n = np.unique(P["encounter"][k], return_counts=True); v = [f2(k[P["encounter"][k] != e]) for e in u]; print(f"   without the encounter with the most pairs           {f2(k[P['encounter'][k] != u[n.argmax()]]):.2f}   ({u[n.argmax()]}, {n.max()} of {len(k)} pairs)\n   without each encounter in turn                      {min(v):.2f} to {max(v):.2f}\n")

print("RULE 3, judged by the row, at equal age, steady calls"); k = steady(); print(f"   as in the plan                                      {f3(k):.2f}   {(P['alike'][k] >= J.ALIKE).sum()} and {(P['alike'][k] < J.UNLIKE).sum()} pairs, {sums(k)}")
for a, b in ((.2, .2), (.3, .1), (.4, .1), (.5, .05)):
    J.ALIKE, J.UNLIKE = a, b; print(f"   alike from {a}, not alike below {b:<4}                  {f3(k):.2f}   {(P['alike'][k] >= a).sum()} and {(P['alike'][k] < b).sum()}")
J.ALIKE, J.UNLIKE = .25, .15; q = np.flatnonzero((P["apart"] > J.STRATA[0][0]) & (P["apart"] <= J.UP_TO)); print(f"   all calls, steady or not                            {f3(q):.2f}   {(P['alike'][q] >= J.ALIKE).sum()} and {(P['alike'][q] < J.UNLIKE).sum()}")
for s in J.STRATA: q = k[(P["apart"][k] > s[0]) & (P["apart"][k] <= s[1])]; a = P["alike"][q]; print(f"   only calls {s[0]:>4} to {s[1]:>4} s apart                       {J.told(P['row'][q][a >= J.ALIKE], P['row'][q][a < J.UNLIKE]):.2f}   {(a >= J.ALIKE).sum()} and {(a < J.UNLIKE).sum()}")
u, n = np.unique(P["encounter"][k], return_counts=True); v = [f3(k[P["encounter"][k] != e]) for e in u]; print(f"   without the encounter with the most pairs           {f3(k[P['encounter'][k] != u[n.argmax()]]):.2f}   ({u[n.argmax()]}, {n.max()} of {len(k)} pairs)\n   without each encounter in turn                      {min(v):.2f} to {max(v):.2f}\n")

print("RULE 4, the next call after .6 to 2.5 s"); a, b = J.quick(P); x, y = P["alike"][a] >= J.ALIKE, P["off"][b] <= J.SAME; print(f"   as in the plan                                      place {pc(x)} ({x.sum()} of {len(a)}, {sums(a)}), spacing {pc(y)} ({y.sum()} of {len(b)}, {sums(b)})")
for h in (.2, .3, .4, .5): print(f"   same place from {h}                                 place {pc(P['alike'][a] >= h)}")
for lo, hi in ((.6, 1.), (1., 1.5), (1.5, 2.), (2., 2.5)): m, n = (P["pause"][a] >= lo) & (P["pause"][a] < hi), (P["pause"][b] >= lo) & (P["pause"][b] < hi); print(f"   pause {lo} to {hi} s                                  place {pc(x[m])} (of {m.sum()}), spacing {pc(y[n])} (of {n.sum()})")
for words, k, w in (("place", a, x), ("spacing", b, y)):
    u, n = np.unique(P["encounter"][k], return_counts=True); v = [100 * w[P["encounter"][k] != e].mean() for e in u]; big = u[n.argmax()]; print(f"   {words:8s}without the encounter with the most calls    {100 * w[P['encounter'][k] != big].mean():.0f} ({big}, {n.max()} of {len(k)}); without each in turn {min(v):.0f} to {max(v):.0f}; mean over encounters, each one vote {100 * np.mean([w[P['encounter'][k] == e].mean() for e in u]):.0f}")
