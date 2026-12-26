"""Outward bounds conditional on the reconstructed binary64 feature matrix.

All post-solve residual checks, labels, predictions, Brier coefficients and
certificate endpoints use Python integers. The floating solve only proposes v.
See arithmetic.md for the proof and the explicitly separate Lean boundary.
"""
from fractions import Fraction as F
from math import lcm

import numpy as np

from study import FULL, HUGE, agree, require

S = 10**22 * lcm(*range(1, 15))**2
V = 10**75
ERR = F(1, 10**16)
MARCH = "2015-03-26"


def weights(dates):
    inverse = [len(set(dates)) * dates.count(d) for d in dates]
    require(all(S % i == 0 for i in inverse), "Inexact date weights")
    return inverse


def integers(x):
    cells = [[float(q).as_integer_ratio() for q in row] for row in x]
    base = max(d for row in cells for _, d in row)
    return np.array([[p*(base//d) for p, d in row] for row in cells], object), base


def corrected(gram, cross):
    """One correction on an integer residual. No reliance on solver accuracy."""
    def rounded(a):
        return np.array([[int(round(v)) for v in r] for r in a], object)
    a = gram.astype(float)
    v = rounded(np.linalg.solve(a, cross.astype(float)) * S)
    v += rounded(np.linalg.solve(a, (cross*S - gram @ v).astype(float)))
    return v


def certify_operator(design, train, inv):
    x, base = design
    h = lcm(*inv)
    weight = np.array([h//i for i in inv], object)
    t = h*x - weight @ x[train]
    variance = weight @ (t[train]**2)
    denominator = h**3 * base**2
    scale = np.where(variance * 10**24 < denominator, denominator, variance)
    # dot(u_i,t_j)/V encloses the training kernel up to slack[j]/V.
    u = (h*V*t[train]) // scale
    kernel = u @ t.T
    slack = np.abs(t).sum(axis=1)
    a = kernel[:, train] + np.diag(np.array([i*(V//10) for i in inv], object))
    k = kernel[:, ~train]
    v = corrected(a, k)
    residual = np.abs(S*k - a @ v).max(axis=0) + S*slack[~train] + slack[train] @ np.abs(v)
    abs_error = F(10*len(inv)*int(residual.max()), S*V*min(inv))
    require(abs_error < ERR, "Insufficient residual accuracy")
    # Unpenalized intercept plus the centered correction.
    return (v + np.array([S//i for i in inv], object)[:, None]).T


class Enclosures:
    def __init__(self, data):
        self.data = data
        self.design = [integers(x) for x in data.x]
        self.cache = {}

    def columns(self, y, pool, omit, linked):
        data = self.data
        probs = np.zeros((3, len(y), len(pool)), object)
        covered = np.zeros(len(pool), bool)
        for _, tr, test in data.folds(pool, omit, linked):
            key = tr.tobytes()
            require(tr.sum() >= 20 and len(set(data.date[tr])) >= 4, "Unsupported fold")
            inv = weights(data.date[tr].tolist())
            if key not in self.cache:
                self.cache[key] = [certify_operator(x, tr, inv) for x in self.design]
            require(not np.any(covered[test]) and not np.any(tr & test), "Fold conflict")
            covered[test] = True
            labels = y[:, tr].astype(object)
            for j, coeff in enumerate(self.cache[key]):
                value = labels @ coeff[test[~tr]].T
                probs[j][:, test] = np.clip(value, 0, S)
            probs[2][:, test] = (labels @ np.array([S//i for i in inv], object))[:, None]
        mask = data.active(omit)
        require(np.array_equal(covered, mask), "Missing evaluation row")
        wt = np.array([S//i for i in weights(data.date[mask].tolist())], object)
        require(wt.sum() == S, "Wrong weight sum")
        return y[:, mask].astype(object)*S, probs[:, :, mask], wt

    def scores(self, fixed, linked, train_all):
        d = self.data
        y = d.y[d.worlds[fixed]]
        pool = np.ones(45, bool) if train_all else d.kept | d.eight | (d.ninth if fixed == "41" else False)
        return {o: exact_scores(*self.columns(y, pool, o, linked)) for o in d.scenarios(linked)}


def exact_scores(y, predictions, wt):
    p, a, rate = predictions

    def dot(u, v, factor):
        return np.array([F(int(k)*factor, S**3) for k in (u*v) @ wt], object)

    e = y-rate
    u, v = p-rate, a-rate
    b, add = dot(y-p, y-p, 2), dot(y-a, y-a, 2)
    q = dot(a-p, a-p, 2)
    return {"gain": b-add, "margin": F(49, 50)*b-add, "base": b, "l": b-add+q, "q": q,
            "rate": dot(e, e, 2), "g": dot(e, u, 4), "h": dot(e, v, 4),
            "c": dot(u, u, 2), "d": dot(v, v, 2), "k": dot(u, v, 2)}


def edge_bound(t):
    """For each world, a feasible step toward the cue and three tangent values."""
    out = []
    for base, g, h, c, d, k in zip(*(t[j] for j in ("rate", "g", "h", "c", "d", "k"))):
        require(base > 0 and c >= 0 and d > 0 and k*k <= c*d, "Bad Gram")
        s = max(F(0), min(F(1), h/(2*d)))
        v0 = d*s*s
        edge = s*(h-d*s)
        plane = [v0, v0+g-2*k*s, v0+h-2*d*s]
        upper = max(plane) + 4*ERR
        require(upper >= edge, "Supporting plane")
        out.append((base, edge-4*ERR, upper))
    return out


def blend_certificate(table, r, step):
    """Integer-backed lower and upper bounds for the common-step maximin."""
    t = F(str(step))
    require(0 <= t <= 1, "Step outside the segment")
    b, l, q = [np.concatenate([row[key] for row in table.values()]) for key in ("base", "l", "q")]
    f = t*(l-t*q) - F(str(r))*b
    slopes = l-2*t*q
    # A support with largest near-active slope on the left and smallest on the right.
    left = min(f + np.maximum(-slopes*t, 0))
    right = min(f + np.maximum(slopes*(1-t), 0))
    low = min(f) - 8*ERR
    high = max(left, right) + 8*ERR
    require(low <= high and high-low < F(1, 10**9), "Loose common step")
    return [float(low), float(high)]


def bound(x, scale, lower):
    return int(x*scale//1) if lower else -int(-x*scale//1)


def finite_rows(tables):
    """Outward micro-Brier bounds across ordinary AND linked holdouts."""
    low = lambda x: bound(x - 8*ERR, 10**6, True)
    high = lambda x: bound(x + 8*ERR, 10**6, False)
    rows = []
    for i in range(32):
        cell = [low(min(t[d]["margin"][i] for t in tables for d in t))]
        for d in (HUGE, MARCH):
            cell.extend([low(min(t[d]["margin"][i] for t in tables)),
                         high(max(t[d]["gain"][i] for t in tables))])
        rows.append(cell)
    return rows


def oracle_rows(table):
    """Pico-Brier coefficient boxes, independent of the supporting-plane solver."""
    t = table[HUGE]
    low = lambda x: bound(x - 4*ERR, 10**12, True)
    high = lambda x: bound(x + 4*ERR, 10**12, False)
    rows = []
    for i in range(32):
        b, g, h, d, k = (t[key][i] for key in ("rate", "g", "h", "d", "k"))
        probe = max(0, min(10**6, round(10**6*h/(2*d))))
        rows.append([low(b), high(b), high(g), low(h), max(0, high(h)),
                     low(k), low(d), high(d), probe])
    require(rows == 4*rows[:8], "Projection onto three remaining bits")
    return rows[:8]


def build(data, panels, steps):
    engine = Enclosures(data)
    normal = engine.scores("40", False, True)
    linked = engine.scores("40", True, True)
    observed = engine.scores("40", False, False)
    paired = engine.scores("40", True, False)
    union = engine.scores("41", False, False)
    tables = {"refit_both": normal, "linked_both": linked, "observed": observed,
              "observed_linked": paired, "observed_union": union}
    check = {}
    for name, table in tables.items():
        for d, t in table.items():
            require(min(t["base"]) > 4*ERR, "History denominator")
            if name in panels:
                s = panels[name][d].take(data.worlds["40"])
                agree(s.gain, t["gain"].astype(float), "Integer gain", 1e-10)
                agree(s.margin(.02), t["margin"].astype(float), "Integer floor", 1e-10)
        check[name] = {
            "gain_max_at_26": float(max(table[MARCH]["gain"])),
            "min_l": float(min(min(v["l"]) for v in table.values())),
            "blend": [blend_certificate(table, r, s) for r, s in zip((0., .02), steps[name], strict=True)],
        }
    for name in ("observed", "observed_linked", "observed_union"):
        # Rate and labels exact. Only one probability contributes to either slope.
        table = tables[name][MARCH]
        check[name]["slope_upper_micro"] = [
            bound(max(table[k])+4*ERR, 10**6, False) for k in ("g", "h")]
        require(max(check[name]["slope_upper_micro"]) < 0, "No zero-optimum certificate")
    for name in ("refit_both", "linked_both"):
        cert = edge_bound(tables[name][HUGE])
        lo, hi = max(v/b for b, v, _ in cert), max(v/b for b, _, v in cert)
        require(0 < lo <= hi < F(1, 50) and hi-lo < F(1, 10**10), "Oracle bracket")
        check[name]["oracle_nano_relative"] = [bound(lo, 10**9, True), bound(hi, 10**9, False)]
    return {"integer_operator_solves": 2*len(engine.cache), "tables": check,
            "certificate": finite_rows([normal, linked]), "oracle": oracle_rows(normal) + oracle_rows(linked)}


def lean_table(result):
    def rows(values, width):
        for i, row in enumerate(values):
            bits = ", ".join("true" if c == "1" else "false" for c in f"{i:0{width}b}")
            args = ", ".join(str(n) if n >= 0 else f"({n})" for n in row)
            yield f"  | {bits} => ⟨{args}⟩"
    lines = [
        "import Std", "",
        "/- Generated by enclose.py. These are bounds on hypothetical scores.",
        "   Unknown bit order 454, 1211, 3102, 3147, 3391. True denotes H=1. -/",
        "namespace Opener", "",
        "structure Cell where",
        "  allLow : Rat", "  twoLow : Rat", "  twoHigh : Rat",
        "  sixLow : Rat", "  sixHigh : Rat", "",
        "/-- Micro-Brier. Lower bounds use the 2% margin. Upper bounds use raw gain. -/",
        "def cell : Bool → Bool → Bool → Bool → Bool → Cell",
        *rows(result["certificate"], 5), "",
        "structure Edge where", "  bLo : Rat", "  bHi : Rat",
        "  gHi : Rat", "  hLo : Rat", "  hHi : Rat", "  kLo : Rat",
        "  dLo : Rat", "  dHi : Rat", "  probe : Rat", "",
        "/-- Pico-Brier. Linked fold flag and three surviving bits without 2 March.",
        "    The probe is in millionths. hHi is clipped upwards to at least zero. -/",
        "def edge : Bool → Bool → Bool → Bool → Edge",
        *rows(result["oracle"], 4), "",
        "end Opener", "",
    ]
    return "\n".join(lines)
