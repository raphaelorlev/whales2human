"""POST HOC, 26 December 2026, after a check of the corrections. Not part of the frozen plan; no verdict rests on it.
The date bootstrap of the development coefficient b counted out in full: every combination of the dates with its
probability, instead of random draws. For the plan's sample and for the hunts inside the annotated span, then with one
tag per date, because two tags of a date can show one dive twice.

python3 -I experiments/caller-descent-hunt-length/posthoc3.py REPO D"""
import os, sys
from itertools import combinations_with_replacement, product
from math import factorial
import numpy as np

sys.argv = sys.argv[:3]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posthoc2 as Q
S = Q.S


def b_of(R):
    return S.fit(R, float(np.nanmean([r["P"] for r in R])), ("own",))[-1]


def exact(R):
    """2.5% and 97.5% points of b over all date resamples, those without both kinds of hunt left out as in score.py."""
    dd = S.by_date(R)
    keys, val, w = sorted(dd), [], []
    for pick in combinations_with_replacement(range(len(keys)), len(keys)):
        X = [r for i in pick for r in dd[keys[i]]]
        if 0 < sum(r["own"] for r in X) < len(X):
            val.append(b_of(X))
            w.append(factorial(len(keys)) / np.prod([factorial(pick.count(i)) for i in set(pick)]))
    o = np.argsort(val)
    v, c = np.array(val)[o], np.cumsum(np.array(w)[o]) / np.sum(w)
    return v[np.searchsorted(c, .025)], v[np.searchsorted(c, .975)], len(v), float(np.sum(np.array(w)[o][v >= 0]) / np.sum(w))


def show(R, name):
    lo, hi, n, up = exact(R)
    print(f"  {name}: {len(R)} hunts, {sum(r['own'] for r in R)} cued, {len(S.by_date(R))} dates, b {b_of(R):+.4f}, full count {lo:+.4f} to {hi:+.4f} "
          f"({n} combinations), {100 * up:.1f}% of the weight at or above zero")


def main():
    S.verify()
    C = S.codas()
    tags = sorted(t for t in C if Q.glob.glob(os.path.join(S.D, "S06", t + "prh*.mat")))
    if len(tags) != 22:
        sys.exit(f"{len(tags)} of 22 depth records found")
    K = S.clicks([S.S429.get(t, t) for t in tags])
    ends = {t: (min(C[t][0] + C[t][1]), max(C[t][0] + C[t][1])) for t in tags}
    inside = lambda R: [r for r in R if r["D0"] <= ends[r["tag"]][1] and r["F"] >= ends[r["tag"]][0]]
    plan = Q.split(Q.load(tags, C, K)[0])[0]
    whole = Q.split(Q.load(tags, C, K, cut=False, clock=True)[0])[0]
    span = inside(plan)

    print("(1) development coefficient b, 95% date bootstrap counted out in full")
    show(plan, "as planned")
    show(whole, "14 hunts of plan rule 3 restored")
    show([r for r in plan if r["D0"] <= ends[r["tag"]][1]], "dive starts before the last annotated coda")
    show(span, "inside the annotated span")
    show(inside(whole), "inside the annotated span, 14 hunts restored")

    print("\n(2) inside the annotated span, 2,000 random draws with seeds 1 to 40")
    B = np.array([Q.boot_b(span, seed) for seed in range(1, 41)])
    print(f"  lower end {B[:, 0].min():+.4f} to {B[:, 0].max():+.4f}, upper end {B[:, 1].min():+.4f} to {B[:, 1].max():+.4f}, "
          f"upper end above zero for {(B[:, 1] > 0).sum()} of 40 seeds")

    print("\n(3) one tag per date")
    first = {}
    for r in plan:
        first.setdefault(r["date"], r["tag"])
    show([r for r in span if r["tag"] == first[r["date"]]], "first tag by name, then the span")
    by = {}
    for r in span:
        by.setdefault(r["date"], set()).add(r["tag"])
    show([r for r in span if r["tag"] == min(by[r["date"]])], "the span, then the first tag by name")
    est, out = [], 0
    for pick in product(*(sorted(by[d]) for d in sorted(by))):
        R = [r for r in span if r["tag"] in pick]
        lo, hi, *_ = exact(R)
        est.append(b_of(R))
        out += lo > 0 or hi < 0
    print(f"  every choice of one tag per date inside the span: {len(est)} choices, b {min(est):+.4f} to {max(est):+.4f}, below zero in {sum(e < 0 for e in est)}, "
          f"interval excludes zero in {out}")


if __name__ == "__main__":
    main()
