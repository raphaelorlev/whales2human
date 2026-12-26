"""POST HOC, written on 26 December 2026 after the score, the recount and an independent review. Decides nothing.

The plan and score.py are unchanged. This program asks what the frozen result rests on:
  1  which first clicks belong to a click train that both tags list, by a rule that forgives single outliers
  2  the matched count and the planned gain without those dives
  3  partner codas that the listener's own tag credits to the listener as well
  4  the exposure rule when the copied dives are kept (planned sensitivity s6)
  5  which dives have no scored step, and why
  6  the known one-hour errors of TagOnTime, the other reading of the ridge penalty and of the third-voice window
  7  cue dives on the aligned Dominica pairs that the plan left out
  8  the most dives with a cue that these codas allow, whenever the listener starts to click

python3 -I experiments/partner-coda-first-click/posthoc.py RETAG.csv CLALL.txt S06_FOLDER --out posthoc.txt"""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import score as S  # noqa: E402

OUT = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
if OUT:
    sys.stdout = open(OUT, "w")
RETAG, CLALL, FOLDER = sys.argv[1:4]
# T-2862 clocks, first = second + offset. Shared sounds (078b), photographs good to about 5 s (106, 114, 100, 061a, 090c)
# 061a, 061c and 090c have no codas in S19A, so they can only listen, and 061a with 061c tests nothing
EXTRA = {("106a", "106b"): 12897.0, ("114a", "114b"): 4288.0, ("100a", "100b"): 2752.0, ("061b", "061a"): -4986.0,
         ("078a", "078b"): 1224.0, ("078b", "078c"): 1243.0, ("090a", "090c"): 4789.0, ("090b", "090c"): 3339.0}
lib.YEAR.update({"106": "14", "114": "14"})
MAIN = dict(lib.PAIRS)
C = lib.codas(RETAG)
TAGS = sorted({t for q in list(MAIN) + list(EXTRA) for t in q})
K = lib.clicks(CLALL, TAGS)
for t in TAGS:
    lib.check_prh(FOLDER, t)
Z = {t: lib.depth(FOLDER, t) for t in TAGS}


def quiet(f, *a, **k):
    """score.build prints the first click of every copied dive, which must not be published (S429C has no license)."""
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a, **k)


def shared(L, P, shift, t1, tol=0.010, reach=5.0):
    """Listener clicks from t1 on that lie within tol of a partner click at one constant lag (|lag| <= reach, partner minus listener).
    The lag is the one with the most hits, then the smallest. Returns lag, hits among the first 14 clicks, n, hits in the first 60 s, n, index of the first hit."""
    k = K[L][(K[L] >= t1) & (K[L] < t1 + 60)]
    o = K[P] + shift
    d = o[(o > t1 - 1 - reach) & (o < t1 + 61 + reach)][None, :] - k[:, None]
    lags = d[np.abs(d) <= reach]
    if not len(lags):
        return None, 0, min(14, len(k)), 0, len(k), None
    hits = np.array([(np.abs(d - lag).min(1) <= tol).sum() for lag in lags])
    lag = lags[np.lexsort((np.abs(lags), -hits))[0]]
    hit = np.abs(d - lag).min(1) <= tol
    return float(np.median([row[np.argmin(np.abs(row - lag))] for row in d[hit]])), int(hit[:14].sum()), min(14, len(k)), int(hit.sum()), len(k), int(np.argmax(hit))


def first_click(L, s0):
    """t1 of a deep dive by the planned rule, None if there is none."""
    end = next(e for a, e in S.dives(Z[L]) if a == s0)
    lo, hi = np.searchsorted(K[L], [s0 - 60, end])
    return next((float(K[L][i]) for i in range(lo, hi) if S.train_start(K[L], i)), None)


class Run:
    """The planned table of steps, with changes named in the call. `codas` replaces the coda table, `drop` removes dives."""

    def __init__(self, codas=C, keep=False, drop=()):
        X0, info, self.counts, listing = quiet(S.build, codas, K, Z, 5, keep)
        C30, F30, chat, third = S.cue_features(info, listing)
        m = np.array([r["dive"] not in drop for r in info])
        self.info = [r for r, k in zip(info, m) if k]
        self.listing, self.X0 = listing, X0[m]
        self.C30, self.F30, self.chat, self.third = C30[m], F30[m], chat[m], third[m]
        self.y = np.array([r["ev"] for r in self.info], float)
        self.g = np.array([r["group"] for r in self.info])
        self.X = S.design(self.X0, self.chat, self.third)
        self.dive = [r["dive"] for r in self.info]

    def cue_dives(self):
        return sorted({d for d, c in zip(self.dive, self.C30) if c})

    def line(self, name, third=None):
        X = self.X if third is None else S.design(self.X0, self.chat, third)
        gain, per, _ = S.logo(X, self.C30, self.y, self.g)
        placebo = S.logo(X, self.F30, self.y, self.g)[0]
        w = S.fit(np.c_[X, self.C30], self.y)[0][-1]
        cue = self.cue_dives()
        print(f"  {name}: {len(set(self.dive))} dives scored, {len(self.y)} steps, {int(self.y.sum())} first clicks; cue steps {int(self.C30.sum())} in {len(cue)} dives of "
              f"group(s) {''.join(sorted({lib.GROUP[d[0][:3]] for d in cue}))}, first clicks there {int(self.y[self.C30 == 1].sum())}; gain {gain:+.2f} bits "
              f"({', '.join(f'{k} {v:+.2f}' for k, v in per.items())}); placebo {placebo:+.2f}; coefficient {w:+.3f}")
        return gain, per, placebo, w

    def matched(self, select=None):
        """First clicks in cue steps, and the number expected from no-cue steps in the same 30-s band of time since leaving 10 m and the same 50-m band of listener depth."""
        on = np.ones(len(self.y), bool) if select is None else select
        band = np.array([(r["b"] - r["dive"][1]) // 30 for r in self.info])
        z = self.X0[:, 0] // 50
        exp, cells = 0.0, 0
        for i in np.flatnonzero((self.C30 == 1) & on):
            base = (band == band[i]) & (z == z[i]) & (self.C30 == 0) & on
            if base.any():
                exp += self.y[base].mean()
                cells += 1
        return int(self.y[(self.C30 == 1) & on].sum()), exp, cells, int(((self.C30 == 1) & on).sum())


def near_excerpt(R):
    spans = {t: lib.coverage(C[t]) for t in C}
    return np.array([any(s - 60 <= r["b"] - r["shift"] <= e + 60 for s, e in spans[r["P"]]) for r in R.info])


def name(d):
    return f"{d[0]} {d[1]:,}"


print("POST HOC, after the score and an independent review. Nothing here decides the verdict.\n")
R, KEPT = Run(), Run(keep=True)
SHIFT = {}
for (a, b), off in MAIN.items():
    SHIFT[(b, a)], SHIFT[(a, b)] = -off, off
PARTNER = {L: P for L, P in SHIFT}

# ---------------------------------------------------------------- 1
print("1. Listener clicks after its first click that lie within 10 ms of a partner click at one constant lag")
at_risk, copied = [], []
for (first, second), off in MAIN.items():
    for L, P, sh in ((second, first, -off), (first, second, off)):
        if P not in C:
            continue
        for s0, _ in S.dives(Z[L]):
            t1 = first_click(L, s0)
            i1 = None if t1 is None else int(np.searchsorted(K[L], t1))
            (copied if t1 is not None and S.copied(K[L], K[P] + sh, i1) else at_risk).append((L, s0, t1))
cue = R.cue_dives()
in_cue = {d for d, y, c in zip(R.dive, R.y, R.C30) if y and c}
share = {}
for L, s0, t1 in at_risk + copied:
    if t1 is not None and t1 < s0 + 600:
        share[(L, s0)] = shared(L, PARTNER[L], SHIFT[(L, PARTNER[L])], t1)
print("   dive                 lag ms   of the first 14   of the first 60 s")
for title, group in (("the 7 dives with a cue", cue), ("the 8 dives that abstained as copied", [(L, s) for L, s, _ in copied])):
    print("  " + title)
    for d in group:
        lag, a, n, b, m, _ = share[d]
        print(f"   {name(d):20s} {'-' if lag is None else format(1000 * lag, '+.0f'):>6s} {a:>11d}/{n} {b:>14d}/{m}")
rest = [d for L, s, _ in at_risk for d in [(L, s)] if d in share and d not in cue]
f = sorted(((share[d][3] / share[d][4], share[d][1] / share[d][2], d) for d in rest), reverse=True)
print(f"  the other {len(rest)} dives at risk with a first click before 600 s, largest shares in 60 s: " + ", ".join(f"{name(d)} {a:.0%} ({b:.0%} of the first 14)" for a, b, d in f[:6]))
SHARED = {d for d in share if share[d][1] / share[d][2] >= .5 or share[d][3] / share[d][4] >= .5}
SHARED -= {(L, s) for L, s, _ in copied}
print(f"  dives at risk with half or more shared, by either count: {', '.join(name(d) for d in sorted(SHARED))}")
print(f"  first click in a cue step: {len(in_cue)} of the {len(cue)} dives with a cue, {len(in_cue & SHARED)} of the {len(SHARED & set(cue))} among them with half or more shared")
allf = sorted(share[d][3] / share[d][4] for d in share)
print(f"  shares in 60 s over all {len(allf)} dives, below one half: at most {max(v for v in allf if v < .5):.0%}; one half or more: at least {min(v for v in allf if v >= .5):.0%}")
print("  why the planned rule missed them: gaps among the first 8 that differ by more than 3 ms from the best aligned partner run, and the largest difference")
for d in sorted(SHARED):
    L, P = d[0], PARTNER[d[0]]
    t1 = first_click(*d)
    i, o = int(np.searchsorted(K[L], t1)), K[P] + SHIFT[(L, P)]
    text = []
    for i in dict.fromkeys((i, i + share[d][5])):
        g = np.diff(K[L][i:i + 9])
        best = min((int((np.abs(np.diff(o[j:j + 9]) - g) > .003).sum()), float(np.abs(np.diff(o[j:j + 9]) - g).max())) for j in np.flatnonzero(np.abs(o - K[L][i]) <= 5) if j + 8 < len(o))
        text.append(f"{best[0]} of 8 gaps, {1000 * best[1]:.0f} ms")
    print(f"   {name(d)}: {text[0]}" + (f"; counted from its first shared click, number {share[d][5] + 1}: {text[1]}" if len(text) > 1 else ""))

# ---------------------------------------------------------------- 2
print("\n2. The planned table with and without the dives of part 1 whose first train is on both lists")
R.line("as planned")
CLEAN = Run(drop=SHARED)
CLEAN.line("without them")
for label, T in (("as planned", R), ("without them", CLEAN)):
    o, e, c, n = T.matched()
    near = near_excerpt(T)
    o2, e2, c2, n2 = T.matched(near)
    quiet_near = near & (T.C30 == 0)
    print(f"  matched count {label}: {o} first clicks in cue steps, {e:.2f} expected ({c} of {n} cue steps with a match); within 60 s of a partner excerpt {o2} against {e2:.2f} "
          f"({c2} of {n2}, from {int(quiet_near.sum())} steps without a cue and {int(T.y[quiet_near].sum())} first clicks in them)")
print("  dives with a cue left: " + ", ".join(name(d) for d in CLEAN.cue_dives()))
print("  steps with a cue left by group: " + ", ".join(f"{g} {int(CLEAN.C30[CLEAN.g == g].sum())}" for g in "ABC"))
print(f"  first clicks in cue steps left: {int(CLEAN.y[CLEAN.C30 == 1].sum())}")


# ---------------------------------------------------------------- 3
def double(L, P, shift):
    """Own codas of P that the tag of L also credits to L: same click count, every gap within 5 ms, start within 2 s."""
    mine = [c for c in C.get(L, []) if c["focal"] == 1]
    return [p for p in C[P] if p["focal"] == 1 and any(S.ici_match(p, c) and abs(p["start"] + shift - c["start"]) <= 2 for c in mine)]


print("\n3. Partner codas that the listener's tag credits to the listener too")
drop = {}
for (L, P), sh in sorted(SHIFT.items()):
    if P in C and L in C:
        own = [c for c in C[P] if c["focal"] == 1]
        dbl = double(L, P, sh)
        drop[P] = {id(c) for c in dbl}
        lags = [1000 * (p["start"] + sh - c["start"]) for p in dbl for c in C[L] if c["focal"] == 1 and S.ici_match(p, c) and abs(p["start"] + sh - c["start"]) <= 2]
        print(f"  {P}: {len(dbl)} of {len(own)} own codas are own codas of {L} as well" + (f", lag {min(lags):+.0f} to {max(lags):+.0f} ms" if lags else ""))
    elif P in C:
        n = sum(r["L"] == L for r in R.info)
        print(f"  {P}: cannot be checked against {L}. S19A lists no coda on {L}, so for its {n} steps the listener's own codas and third voices are unknown, not absent")
total = {}   # no count per dive: with the coda times it would bound the first click
for d in cue:
    P, sh, last = PARTNER[d[0]], SHIFT[(d[0], PARTNER[d[0]])], max(r["b"] for r in R.info if r["dive"] == d)
    first = min(r["b"] for r in R.info if r["dive"] == d)
    w = [c for c in C[P] if c["focal"] == 1 and first - 30 <= c["end"] + sh < last]
    lag = [1000 * (p["start"] + sh - c["start"]) for p in w if id(p) in drop.get(P, ()) for c in C[d[0]] if c["focal"] == 1 and S.ici_match(p, c) and abs(p["start"] + sh - c["start"]) <= 2]
    t = total.setdefault(d[0] in C, [0, 0, 0])
    t[0], t[1], t[2] = t[0] + 1, t[1] + len(w), t[2] + len(lag)
    if lag:
        print(f"   {name(d)}: some partner codas that can set the cue are credited to the listener too, lag {min(lag):+.0f} to {max(lag):+.0f} ms (clicks {1000 * share[d][0]:+.0f} ms)")
for known, (nd, nw, nl) in sorted(total.items(), reverse=True):
    print(f"   {nd} dives of tags {'with' if known else 'without'} listed codas: {nw} partner codas can set the cue, " + (f"{nl} of them credited to the listener too" if known else "double credit cannot be checked"))
# the listener keeps its own codas: only the partner list loses the doubly credited ones
_build = S.build


def build_partner_only(codas, k, z, bin_s=5, keep_copied=False):
    X0, info, counts, listing = _build(C, k, z, bin_s, keep_copied)
    return X0, info, counts, [(L, P, sh, [c for c in pc if id(c) not in drop.get(P, ())], cand) for L, P, sh, pc, cand in listing]


S.build = build_partner_only
Run().line("cue and earlier partner codas without the doubly credited ones")
S.build = _build

# ---------------------------------------------------------------- 4
print("\n4. Planned sensitivity s6, copied dives kept: the exposure rule it would have met")
g, per, pl, w = KEPT.line("copied dives kept")
n, ng = len(KEPT.cue_dives()), len({lib.GROUP[d[0][:3]] for d in KEPT.cue_dives()})
print(f"  (f) at least 10 dives from 2 groups: {n} dives, {ng} groups -> {'met' if n >= 10 and ng >= 2 else 'not met'}; (a) gain > 0: {'yes' if g > 0 else 'no'}. "
      f"The frozen rule would print: {'inconclusive (exposure)' if n < 10 or ng < 2 else 'forecast fails' if g <= 0 else 'depends on (b) to (e)'}")

# ---------------------------------------------------------------- 5
print("\n5. Dives at risk without a scored first click, and dives with no scored step")
scored = {}
for d in R.dive:
    scored[d] = scored.get(d, 0) + 1
print(f"  dives at risk {R.counts['risk']}, with at least one scored step {len(scored)}: " + ", ".join(f"{g} {sum(lib.GROUP[d[0][:3]] == g for d in scored)}" for g in "ABC"))
got = {d for d, y in zip(R.dive, R.y) if y}
for L, s0, t1 in at_risk:
    d, P = (L, s0), PARTNER[L]
    if d in got or t1 is None or t1 >= s0 + 600:
        continue
    sh = SHIFT[(L, P)]
    b = s0 + 5 * ((t1 - s0) // 5)            # start of the step that holds the first click
    why = ("starts before the partner's first listed click" if b < K[P][0] + sh else "starts after the partner's last listed click" if b > K[P][-1] + sh else
           "lies where the partner's depth is cut or missing" if b - sh >= len(Z[P]) or np.isnan(Z[P][int(b - sh)]) else "other")
    n = sum(1 for c in C[P] if c["focal"] == 1 and s0 - 30 <= c["end"] + sh < t1)
    print(f"   {name(d)}: {'some' if d in scored else 'no'} scored steps, the step of its first click {why}, {n} partner codas from 30 s before leaving to the first click")

# ---------------------------------------------------------------- 6
print("\n6. Readings and corrections")
late = {t: [dict(c, tagon=c["tagon"] + 1) for c in v] if t in ("078a", "091a", "091b", "090b") else v for t, v in C.items()}
Run(codas=late).line("an hour added to TagOnTime of 078a, 090b, 091a and 091b (dive-order.md)")
_fit = S.fit
S.fit = lambda X, y, lam=2.0: _fit(X, y, lam)
R.line("penalty read as the full sum of squared coefficients")
S.fit = _fit
by = {(L, P): (pc, cand) for L, P, _, pc, cand in R.listing}
one = np.zeros(len(R.info))
for (L, P), (pc, cand) in by.items():
    th = np.array(sorted(he for he, hs, ps in cand if not np.any((hs - ps >= 0) & (hs - ps <= 3))))
    for i, r in enumerate(R.info):
        if (r["L"], r["P"]) == (L, P):
            one[i] = np.any((th >= r["b"] - 30) & (th < r["b"]))
R.line("third-voice match only 0 to 3 s after the partner coda", third=one)

# ---------------------------------------------------------------- 7
print("\n7. Aligned Dominica pairs the plan left out, same rules, exposure only (clocks as in T-2862)")
lib.PAIRS = EXTRA
lib.GROUP.update({"106": "D", "114": "E", "100": "F"})
X = Run()
known = set(cue)
new = [d for d in X.cue_dives() if d not in known]
print(f"  listener views at risk {X.counts['risk']}, copied {X.counts['copied']}, cue steps {int(X.C30.sum())}")
print("  dives with a cue that are not among the 7: " + (", ".join(f"{name(d)} (first click in a cue step: {'yes' if any(y and c for e, y, c in zip(X.dive, X.y, X.C30) if e == d) else 'no'})" for d in new) or "none"))
print(f"  total with the 7: {len(known) + len(new)}, 10 were asked for")
lib.PAIRS = MAIN

# ---------------------------------------------------------------- 8
print("\n8. How many dives could have had a cue")


def reach(pairs):
    """Dives at risk by the planned rules with a partner coda from 30 s before leaving to 595 s after; the second set asks that the partner's click record covers it."""
    some, covered = set(), set()
    for (first, second), off in pairs.items():
        for L, P, sh in ((second, first, -off), (first, second, off)):
            if P not in C:
                continue
            for s0, _ in S.dives(Z[L]):
                t1 = first_click(L, s0)
                if s0 < 60 or s0 + 600 >= len(Z[L]) or np.isnan(Z[L][s0 - 60:s0 + 601]).any() or (t1 is not None and t1 < s0 + 5):
                    continue
                if t1 is not None and S.copied(K[L], K[P] + sh, int(np.searchsorted(K[L], t1))):
                    continue
                ends = [c["end"] + sh for c in C[P] if c["focal"] == 1 and s0 - 30 <= c["end"] + sh < s0 + 595]
                if ends:
                    some.add((L, s0))
                if any(K[P][0] + sh <= e + 5 and e <= K[P][-1] + sh for e in ends):
                    covered.add((L, s0))
    return some, covered


some, covered = reach(MAIN)
print(f"  dives at risk with a partner coda ending from 30 s before leaving 10 m to 595 s after, whenever the listener starts: {len(some)}; with the partner's click record covering it: {len(covered)}")
some2, covered2 = reach(EXTRA)
print(f"  the pairs of part 7 add {len(some2 - some)} and {len(covered2 - covered)}: {', '.join(name(d) for d in sorted(some2 - some))}")
