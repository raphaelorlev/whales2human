"""Paired margins, case review masks and the separate frozen historical control."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
import json
from math import lcm

import numpy as np

from oracle import envelope
from study import EPS, FULL, HUGE, PARENT, PINS, RATES, agree, public, require, verified


def span(a):
    return [float(np.min(a)), float(np.max(a))]


def outcome(b, gain):
    require(np.all(b > 0), "Nonpositive loss denominator")
    floor = gain - .02*b
    for v in (gain, floor):
        require(np.array_equal(v > EPS, v > 1e-12) and
                np.array_equal(v < -EPS, v < -1e-12), "Tolerance affects verdict")
    return {"gain": span(gain), "relative": span(gain/b), "negative": int((gain < -EPS).sum()),
            "ties": int((abs(gain) <= EPS).sum()), "above_2": int((floor > EPS).sum()),
            "ties_2": int((abs(floor) <= EPS).sum())}


def robust(scores):
    base = np.stack([s.b for s in scores.values()])
    gain = np.stack([s.gain for s in scores.values()])
    rel = gain/base
    bad = {}
    for r, name in zip(RATES, ("positive", "floor")):
        value = gain-r*base
        pass_all = value.min(0) > EPS
        bad[name] = int(pass_all.sum())
    limiting = np.argmin(gain[1:], axis=0)
    counts = Counter(list(scores)[i+1] for i in limiting)
    return {"dominant": dict(counts), "abs_minima": span(gain.min(0)),
            "relative_minima": span(rel.min(0)), "all_pass": bad,
            "minimum_denominator": float(base.min()), "worlds": int(base.shape[1]),
            "min_abs_margin": float(min(np.min(abs(gain-r*base)) for r in RATES))}


def decisive(data, verdict):
    """Count all answer-independent determining sets. Check single-bit necessity."""
    y = data.y[data.worlds["40"]][:, data.free]
    require(y.tolist() == [list(r) for r in product((0, 1), repeat=5)], "Unknown order")
    required = []
    for j in range(5):
        if any(verdict[i] != verdict[i ^ (16 >> j)] for i in range(32)):
            required.append(j)
    answers = []
    for k in range(6):
        for subset in combinations(range(5), k):
            groups = {}
            for z, passed in zip(y, verdict, strict=True):
                key = tuple(z[list(subset)])
                groups.setdefault(key, set()).add(bool(passed))
            valid = all(len(v) == 1 for v in groups.values())
            require(valid == set(required).issubset(subset), "Projection vs bit flips")
            if valid:
                answers.append(subset)
    return {"required": data.ids[data.free][required].tolist(), "sets": len(answers)}


def protect(data, bad, ninth=False):
    """All hits using minimal mismatch masks, checked by literal subset counts."""
    check = data.eight | data.ninth if ninth else data.eight
    ids = data.ids[check]
    mismatch = data.y[bad][:, check] != data.ref[check]
    codes = set((mismatch @ (1 << np.arange(len(ids)))).tolist())
    minimal = []
    for code in sorted(codes, key=int.bit_count):
        if not any(c & code == c for c in minimal):
            minimal.append(code)
    answer = {}
    for e in (0, 1):
        valid = []
        for k in range(1 << len(ids)):
            ok = all((k & c).bit_count() > e for c in minimal)
            subset = [i for i in range(len(ids)) if k & (1 << i)]
            require(ok == np.all(mismatch[:, subset].sum(1) > e), "Hitting check")
            if ok:
                valid.append(ids[subset].tolist())
        size = min(map(len, valid), default=None)
        answer[str(e)] = {"min": size, "sets": len(valid),
                          "smallest_count": sum(len(s) == size for s in valid),
                          "example": next((s for s in valid if len(s) == size), None)}
    return answer


def summary(data, panels, refusals):
    results, by_date, budgets = {}, [], {}
    for name, p in panels.items():
        results[name] = {}
        complete = name != "retained_both" or not refusals
        for fixed, u in data.worlds.items():
            scores = {key: v.take(u) for key, v in p.items()}
            joint = robust(scores)
            rec = {"scope": "all" if complete else "supported_only", "joint": joint,
                   "full": outcome(scores[FULL].b, scores[FULL].gain)}
            results[name][fixed] = rec
            if complete:
                rec["steps"] = [envelope(scores, r) for r in RATES]
            if fixed == "40" and name == "refit_both":
                deleted = [s.l for key, s in scores.items() if key != FULL]
                rec["negative_deletion_worlds"] = int((np.min(deleted, axis=0) < 0).sum())
            for key, s in scores.items():
                keep = data.active(key)
                free = {"32": ~data.kept, "40": data.free, "41": data.free & ~data.ninth}[fixed]
                unique = int(2**int((free & keep).sum()))
                distinct = len(s.b) if name in ("refit_eval", "linked_eval") else unique
                require(len(s.b) % distinct == 0, "Projection sizes")
                if distinct < len(s.b):
                    codes = data.y[u][:, keep & free] @ (1 << np.arange((keep & free).sum()))
                    first = np.unique(codes, return_index=True)[1]
                    require(len(first) == distinct, "Projected cardinality")
                    for values in (s.b, s.l, s.q):
                        agree(values, values[first[codes]], "Omitted label changed a fit", 1e-11)
                z = outcome(s.b, s.gain)
                if fixed == "40" and name in ("refit_eval", "refit_both"):
                    rec.setdefault("by_date", {})[key] = {
                        "removed": int((~keep).sum()), "rows": int(keep.sum()),
                        "relative": z["relative"], "negative": z["negative"], "above_2": z["above_2"],
                    }
                by_date.append([name, fixed, key, int(keep.sum()), len(s.b), unique, distinct,
                                *span(s.b), *span(s.b-s.gain), *z["gain"], *z["relative"],
                                z["negative"], z["ties"], z["above_2"], z["ties_2"], *span(s.l)])
        if complete:
            plans = {}
            for r, label in zip(RATES, ("gain", "floor")):
                passes = np.stack([s.margin(r) for s in p.values()]).min(axis=0) > EPS
                need = decisive(data, passes[data.worlds["40"]])
                plans[label] = {"eight": protect(data, ~passes),
                                "with_ninth": protect(data, ~passes, True), "five": need}
            budgets[name] = plans
    return results, by_date, budgets


def paths(data, panels):
    """Equal-world contrasts. A change in training and one in scoring may interact."""
    rows = []
    for fixed, u in data.worlds.items():
        for policy in ("retained", "refit", "linked"):
            ev, both = (panels[policy+s] for s in ("_eval", "_both"))
            for key in both:
                if key == FULL:
                    continue
                base = ev[FULL].gain[u]
                partial = ev[key].gain[u]
                final = both[key].gain[u]
                mix, fit = partial-base, final-partial
                agree(mix+fit, final-base, "Paired decomposition", 1e-12)
                rows.append([fixed, policy, key, *span(mix), *span(fit), *span(final-base),
                             int(((partial > EPS) & (final < -EPS)).sum()),
                             int(((partial < -EPS) & (final > EPS)).sum())])
    corners = []
    for policy in ("eval", "both"):
        a, b = panels["retained_"+policy], panels["refit_"+policy]
        for key in a:
            for fixed, u in data.worlds.items():
                a0, b0 = a[FULL].gain[u], b[FULL].gain[u]
                a1, b1 = a[key].gain[u], b[key].gain[u]
                agree((b0-a0)+(b1-b0), (a1-a0)+(b1-a1), "Two paths", 1e-12)
                # Paired intervals for the four edges and the interaction.
                corners.append([fixed, policy, key, *span(b0-a0), *span(b1-b0), *span(a1-a0),
                                *span(b1-a1), *span((b1-a1)-(b0-a0))])
    return rows, corners


def historical():
    """45 free evaluation labels, published frozen predictions, no retraining.
    For a given number of reviews on each date take the largest lifts.
    The surviving sum minus its largest term is coordinatewise nondecreasing.
    """
    def read(k):
        return json.loads(verified(PARENT/k, PINS[k]), parse_float=F)
    cases = read("opener-bounds.json")["case_predictions"]
    other = {v["anchor"]: v["h"] for v in read("opener-crosswalk.json")["tolerances"]["1.0"]["cases"]}
    prior = read("opener-audit-budget.json")["results"]
    counts = Counter(v["date"] for v in cases)
    days = sorted(counts)
    n, largest = len(days), days.index(HUGE)
    output = {}
    for rate in (F(0), F(1, 50)):
        base, lifts = [F(0) for _ in days], [[] for _ in days]
        for row in cases:
            d, a = row["date"], row["anchor"]
            i = days.index(d)
            y = row["y"] if row["y"] is not None else other[a]
            vals = [2*((1-rate)*(row["p0"]-z)**2-(row["p1"]-z)**2)/counts[d] for z in (0, 1)]
            base[i] += min(vals)
            if y is not None:
                lifts[i].append((vals[y]-min(vals), a))
        require(sum(map(len, lifts)) == 41, "Different review pool")
        unit = lcm(*(x.denominator for x in base), *(v.denominator for g in lifts for v, _ in g))
        options = []
        for i, day in enumerate(lifts):
            values = sorted((int(unit*v) for v, _ in day if v > 0), reverse=True)
            options.append([(k, int(base[i]*unit)+sum(values[:k]), values[0] if k else 0)
                            for k in range(len(values)+1)])
        best = {(e, r): {} for e in range(2) for r in ("parent", "all")}
        for choice in product(*options):
            sizes, scores, peaks = zip(*choice)
            k, total = sum(sizes), sum(scores)
            m = peaks.index(max(peaks))
            runner = max(peaks[:m]+peaks[m+1:])
            for flip in (0, 1):
                full = (n-1)*(total-flip*peaks[m])
                drops = [n*(total-v-flip*(runner if i == m else peaks[m])) for i, v in enumerate(scores)]
                for kind, value in (("parent", min(full, drops[largest])), ("all", min(full, min(drops)))):
                    row = best[flip, kind]
                    row[k] = max(row.get(k, value), value)
        for flip in (0, 1):
            key = f"union/{float(rate):.2f}/{flip}"
            rec = prior[key]
            denom = n*(n-1)*unit
            for k, v in best[flip, "parent"].items():
                require(abs(F(v, denom)-rec["curve"][k]["bottleneck"]) < F(1, 10**10), "Budget curve")
            sizes = [min((k for k, v in best[flip, kind].items() if v*10**12 > denom), default=None)
                     for kind in ("parent", "all")]
            size = rec["first"]["k"]
            require(sizes == [size, None], "Historical gate")
            chosen = set(rec["first"]["anchors"])
            byday = [base[i]+sum(v for v, j in items if j in chosen) for i, items in enumerate(lifts)]
            lows = [(sum(byday)-byday[i] - flip*max((v for j, a in enumerate(lifts) if i != j
                                                      for v, k in a if k in chosen), default=0))/(n-1)
                    for i in range(n)]
            output[key] = {"parent": size, "any_date": None,
                           "original_plan_worst": float(min(lows)),
                           "omitted": days[lows.index(min(lows))],
                           "best_at_size": float(F(best[flip, "all"][size], denom)),
                           "best_at_all": float(F(max(best[flip, "all"].values()), denom))}
    return output
