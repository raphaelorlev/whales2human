"""Audit the one-bit cue in #1807. See plan.md for the frozen comparison."""
import argparse
import importlib.util
import math
import os
from bisect import bisect_left
from collections import defaultdict
from itertools import pairwise, product
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np

path = Path(__file__).resolve().parents[1] / "recent-starts" / "audit.py"
spec = importlib.util.spec_from_file_location("parent", path)
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
sc, U, MS = parent.sc, parent.U, parent.MS


def channels(starts, clicks):
    pool = sorted(set(clicks))
    resumes = [c for i, c in enumerate(pool) if not i or c - pool[i-1] > U]
    return starts, resumes, pool


def bits(ch, t):
    return tuple(bisect_left(v, t) > bisect_left(v, t-U) for v in ch)


def prepare(group):
    a = [r for r in group if r["focal"] == 0]
    b = [r for r in group if r["focal"] == 1]
    own = sorted(c for r in b for c in r["clicks"])
    kept = [r for r in a if not sc.wj.shared_click(r, own)]

    def collect(rows):
        return channels([r["start"] for r in rows], [c for r in rows for c in r["clicks"]])

    return parent.streams(group), collect(a), collect(kept), len(a)-len(kept)


def build(root):
    rows, dates, flags = sc.load(root)
    sc.add_roles(root, rows)
    iv, ctx = sc.intervals(rows, dates, flags, sc.wearer)
    events, members, _, first = sc.pairs(iv)
    assert all(dates.values())
    assert (len(flags), len(iv), len(first), len(events)) == (457, 1002, 959, 100565)
    check, reasons, _, _ = sc.wj.build(rows, dates, flags)
    assert [(v["line"], v["event"]) for v in iv] == [(v["line"], v["event"]) for v in check]
    print("Exclusions", reasons)
    print("Date tag  first/last mark (s)  rows undated flagged intervals events A-removed")
    data, targets = {}, {}
    for tag, ctx_tag in ctx.items():
        group = sorted(ctx_tag["group"], key=lambda r: (r["start"], r["line"]))
        data[tag] = prepare(group)
        bs = [r for r in group if r["focal"] == 1]
        targets.update((a["line"], b) for a, b in pairwise(bs))
        waits = [v for v in iv if v["tag"] == tag]
        print(dates[tag], tag, round(group[0]["start"]/U, 3), round(max(r["last"] for r in group)/U, 3),
              len(group), sum(not r["date"] for r in group), sum(r["line"] in flags for r in group),
              len(waits), sum(v["event"] for v in waits), data[tag][-1])

    lookup = {r["line"]: r for r in rows}
    design, days, lines = [], [], []
    for i, j in zip(events, members):
        origin, v = iv[i]["line"], iv[j]
        target = targets[origin]
        t = lookup[v["line"]]["end"] + target["start"] - lookup[origin]["end"]
        series, full, clean, _ = data[v["tag"]]
        f = parent.features(t, v["due"], series)
        raw = bits(full, t)
        assert raw[0] == (f[-1] > f[-2])
        if i == j:
            lines.append(target["line"])
            days.append(v["date"])
            prefix = [r for r in ctx[v["tag"]]["group"] if r["start"] < t]
            prefix.sort(key=lambda r: (r["start"], r["line"]))
            assert parent.features(t, v["due"], parent.streams(prefix)) == f
            starts, _, clicks = full
            truncated = channels(starts[:bisect_left(starts, t)] + [t],
                                 clicks[:bisect_left(clicks, t)] + [t])
            assert bits(truncated, t) == raw
        design.append((*f[:5], *raw, False, *bits(full, t+MS), *bits(full, t-MS), *bits(clean, t)))

    x = np.array(design, float)
    mobile = 0
    for lo, hi in zip(first, [*first[1:], len(x)]):
        cells = defaultdict(list)
        for k in range(lo, hi):
            cells[tuple(x[k, 6:8])].append(k)
        for indices in cells.values():
            indices.sort(key=lambda k: (iv[members[k]]["E"], iv[members[k]]["line"]))
            if np.ptp(x[indices, 5]):
                mobile += len(indices)
            x[indices, 8] = np.roll(x[indices, 5], 1)
    print("Mobile members, changed P", mobile, np.sum(x[:, 5] != x[:, 8]))
    x[:, 5:] *= math.log(2)
    return sc.Cox(x, first, days), np.array(lines)


def compare(model, lines, detail):
    x, first, dates = model.X, model.first, model.dates
    days = sorted(set(dates))
    models = {"base": [], "P": [5], "R": [6], "C": [7], "RC": [6, 7],
              "RCP": [6, 7, 5], "rot": [6, 7, 8]}
    for name, col in [("early", 9), ("late", 12), ("clean", 15)]:
        models[name+"P"] = [col]
        models[name+"R"] = [col+1]
        changed = x[:, col:col+3] != x[:, 5:8]
        print(name, "P R C changed at members", changed.sum(0), "events", changed[first].sum(0))

    def fit(extra, train):
        cols = list(range(5)) + extra
        beta = model.fit(cols, train)
        *_, grad, lp = model.terms(cols, beta)
        assert np.max(abs(grad[train].sum(0) - beta)) < 1e-6
        return beta, lp

    scores = {k: np.zeros(len(first)) for k in [*models, "fixed", "linear"]}
    for day in days:
        test = dates == day
        for name, extra in models.items():
            beta, lp = fit(extra, ~test)
            scores[name][test] = lp[test]
            if name == "P":
                scores["fixed"][test] = model.terms([0, 1, 2, 3, 4, 6], beta)[-1][test]
                scores["linear"][test] = (x[first[test], 6]-x[first[test], 5])*beta[-1]
    gain = {k: v-scores["base"] for k, v in scores.items()}
    assert abs(gain["P"].mean() - .053138) < 1e-6
    print("Date events members  P-only R-only at events / members   P R C  RCP-RC rot-RC")
    p, r = x[:, 5] > 0, x[:, 6] > 0
    for day in days:
        test = dates == day
        mask = np.repeat(test, model.size)
        a, b = mask & p & ~r, mask & r & ~p
        print(day, test.sum(), mask.sum(), a[first].sum(), b[first].sum(), a.sum(), b.sum(),
              *(f"{gain[k][test].mean():.7f}" for k in ["P", "R", "C"]),
              *(f"{(gain[k]-gain['RC'])[test].mean():.7f}" for k in ["RCP", "rot"]))
    for name, mask in [("P only", p & ~r), ("R only", r & ~p), ("both", r & p)]:
        print(name, mask.sum(), mask[first].sum(), "example B lines", *lines[mask[first]][:8])
    print("Contrast pooled equal-date events(+/0/-) dates(+/0/-)")

    def signs(arr):
        return "/".join(map(str, [sum(arr > 1e-10), sum(abs(arr) <= 1e-10), sum(arr < -1e-10)]))

    for k, ref in ([(k, "base") for k in models if k != "base"] +
                   [("R", "P"), ("R", "C"), ("RCP", "RC"), ("rot", "RC"),
                    ("RCP", "rot"), ("fixed", "P")]):
        delta = scores[k]-scores[ref]
        means = np.array([delta[dates == d].mean() for d in days])
        print(k+"-"+ref, f"{delta.mean():.8f} {means.mean():.8f}", signs(delta), signs(means))
    linear = scores["linear"]
    den = scores["fixed"]-scores["P"]-linear
    print("Fixed R-P total nats, numerator and negative log denominator", f"{linear.sum():.6f} {den.sum():.6f}")
    if detail:
        for i, line in enumerate(lines):
            print("event", dates[i], line, int(p[first[i]]), int(r[first[i]]),
                  *(f"{scores[k][i]:.10f}" for k in ["base", "P", "R", "C", "RC", "RCP", "rot", "fixed"]))

    # The training set is identical for the two directions of each omitted pair.
    totals = {d: np.zeros(3) for d in days}
    for i, d in enumerate(days):
        for e in days[i+1:]:
            train = (dates != d) & (dates != e)
            for j, extra in enumerate([[], [5], [6]]):
                _, lp = fit(extra, train)
                totals[d][j] += lp[dates == e].sum()
                totals[e][j] += lp[dates == d].sum()
    print("Drop date  P-base R-base retention (%)")
    for d in days:
        b, p_gain, r_gain = totals[d]/sum(dates != d)
        print(d, f"{p_gain-b:.8f} {r_gain-b:.8f} {100*(r_gain-b)/(p_gain-b):.3f}")
    review_refits(model, totals)


def review_refits(model, totals):
    """Post hoc check from #3159. Vary only the four remaining disagreements."""
    ratios = [100*(r-b)/(p-b) for b, p, r in totals.values()]
    print("Drop-date range (%)", f"{min(ratios):.6f} {max(ratios):.6f}")
    omit = "2015-03-02"
    keep = model.dates != omit
    dates, sizes = model.dates[keep], model.size[keep]
    first = np.cumsum(sizes) - sizes
    x = model.X[np.repeat(keep, model.size), :7]
    diff = np.flatnonzero(x[:, 5] != x[:, 6])
    assert (len(first), len(x), len(diff)) == (581, 24813, 4)
    assert not np.isin(diff, first).any()
    assert (np.repeat(dates, sizes)[diff] == "2015-03-26").all()

    b, p, r = totals[omit]
    assert p > b
    print("Post hoc without March 2: 581 returns, 24813 entries")
    print("March 26 choices in entry order  retention (%)")
    retention = {}
    for choices in product("PR", repeat=len(diff)):
        design = x[:, :6].copy()
        for i, choice in zip(diff, choices):
            if choice == "R":
                design[i, 5] = x[i, 6]
        fit = sc.Cox(design, first, dates)
        folds = fit.heldout(list(range(6)), list(range(5)))
        gain = sum(delta for _, delta in folds.values())
        key = "".join(choices)
        retention[key] = 100*gain/(p-b)
        print(key, f"{retention[key]:.6f}")
    assert abs(retention["PPPP"] - 100) < 1e-7
    assert abs(retention["RRRR"] - 100*(r-b)/(p-b)) < 1e-7


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    compare(*build(args.root), args.detail)
