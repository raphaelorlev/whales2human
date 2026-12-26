"""T-3252. Reconstruct #2885's breaks and match B's regular-click activity."""
import csv
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / name) for name in ("shared-effort", "click-imprint")]
import run as effort
from intervals import intervals

SCALES = dict(depth=100, travel=20, other=200, strokes=2, trend=2,
              pace=0.2, lag=30, gap=1)
VARIANTS = ("original", "prior", "middle", "primary", "through_issue",
            "minus1", "plus1", "soc")


class Activity:
    """Union of half-open intervals on one tag, in pressure-clock seconds."""

    def __init__(self, spans, offset):
        merged = []
        for start, end in sorted(map(tuple, spans + offset)):
            if not np.isfinite([start, end]).all() or start >= end:
                continue
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        self.spans = np.asarray(merged).reshape(-1, 2)
        self.edges = self.spans.ravel()
        self.total = np.cumsum(np.r_[0, np.diff(self.edges)[::2]])

    def elapsed(self, times):
        i = self.edges.searchsorted(times, side="right")
        stop = np.r_[self.edges, np.inf][i]
        return self.total[(i + 1) // 2] - np.where(i % 2, stop - times, 0)

    def features(self, start, third, issue):
        prior = self.elapsed(start - 3) - self.elapsed(start - 63)
        marked = self.edges.searchsorted(third, side="right") % 2
        recent = self.elapsed(issue) - self.elapsed(issue - 60)
        return prior, marked, recent

    def check_prefix(self, start, third, issue):
        assert start < third < issue
        # Delete all future starts and truncate ongoing intervals at issue.
        cut = self.spans[self.spans[:, 0] < issue].copy()
        cut[:, 1] = np.minimum(cut[:, 1], issue)
        prefix = Activity(cut, 0)
        args = start, third, issue
        np.testing.assert_allclose(prefix.features(*args), self.features(*args),
                                   atol=1e-8, rtol=0)


def other_starts(t, blocked):
    gaps = np.lib.stride_tricks.sliding_window_view(np.diff(t), 4)
    indices = np.flatnonzero(gaps.min(axis=1) > .198)
    indices = indices[indices > 0]
    left = blocked.searchsorted(t[indices] - 120)
    right = blocked.searchsorted(t[indices] + 120, side="right")
    return indices[left == right]


def pool(series, b, t, indices, wait):
    """First index is the shared onset. Target counts are never match features."""
    tb, depth, f, base, *_ = series[b]
    ta, za, _, ma, *_ = series[1-b]
    onset = t[indices]
    k = tb.searchsorted(onset + wait)
    h = tb.searchsorted(onset - 3) - 2
    j = ta.searchsorted(tb[h], side="right") - 1
    ok = (h >= 1) & (k < len(tb)) & (j >= 0) & (tb[h] - ta[j] < 60)
    positions = np.flatnonzero(ok)
    ok[positions] = t[indices[positions] + 4] < tb[k[positions]]
    assert ok[0]
    i, k, h, j = (x[ok] for x in (indices, k, h, j))
    p = np.median(np.diff(t[i[:, None] + np.arange(4)]), axis=1)
    travel = depth[h] - depth[h-1]
    gap = np.log((t[i] - t[i-1]) / p)
    joint = base[h] & base[h-1] & ma[j]
    valid = ((joint == joint[0]) & (np.sign(travel) == np.sign(travel[0])) &
             (np.abs(gap) > .2) & (np.sign(gap) == np.sign(gap[0])))
    assert valid[0]
    values = dict(depth=depth[h], travel=travel, other=za[j], strokes=f[h],
                  trend=f[h]-f[h-1], pace=np.log(p), lag=tb[k]-t[i], gap=gap)
    cost = sum(np.abs(values[key] - values[key][0]) / scale
               for key, scale in SCALES.items())
    # Sort controls once by the original cost and two tie breakers.
    candidates = np.flatnonzero(valid)[1:]
    time = t[i[candidates]]
    order = np.lexsort((time, abs(time - t[i[0]]), cost[candidates]))
    take = np.r_[0, candidates[order]]
    differences = {key: abs(v[take] - v[0]) for key, v in values.items()}
    return t[i[take]], t[i[take]+2], h[take], k[take], differences


def outcome(series, b, h, k):
    _, _, f, _, ids, _ = series[b]
    d = f[k] - f[h]
    return dict(ref=ids[h], row=ids[k], D=int(d), P=int(f[h] - f[h-1]),
                last=int(f[k] - f[k-1]), error=abs(d),
                gain=abs(d) - abs(f[k] - max(0, f[h] - 1)))


def compare(event, block, series, marks, run, free, coverage, alternatives):
    b = 1 - event["sender"]
    t, tb = marks[b], series[b][0]
    first = run[0][b]
    wait = max(marks[j][run[11][j]] for j in (0, 1)) + 10 - t[first]
    nearby = free[b][abs(t[free[b]] - t[first]) <= 3600]
    start, third, h, k, differences = pool(series, b, t, np.r_[first, nearby], wait)
    assert k[0] == event["k"]
    close = ((k - h == k[0] - h[0]) & (differences["depth"] <= 100)
             & (differences["travel"] <= 20))
    for name in VARIANTS:
        activity = coverage[b].get(name, coverage[b]["primary"])
        prior, mid, recent = activity.features(start, third, tb[k])
        keep = np.arange(len(k)) > 0
        if name not in ("original", "middle"):
            keep &= abs(prior - prior[0]) <= 15
        if name not in ("original", "prior"):
            keep &= mid == mid[0]
        if name == "through_issue":
            keep &= (k - h == k[0] - h[0]) & (abs(recent - recent[0]) <= 15)
        row = dict(rule=name, run=event["run"], A="ab"[1-b], block=block,
                   first=event["first"], candidates=keep.sum(),
                   close_candidates=(keep & close).sum(), mid=mid[0],
                   **outcome(series, b, h[0], k[0]))
        activity.check_prefix(start[0], third[0], tb[k[0]])
        if keep.any():
            j = np.flatnonzero(keep)[0]
            activity.check_prefix(start[j], third[j], tb[k[j]])
            row.update(b_mid=mid[j], prior=prior[0], b_prior=prior[j],
                       prior_gap=round(abs(prior[0]-prior[j]), 5),
                       recent_gap=round(abs(recent[0]-recent[j]), 5))
            row.update({"diff_" + key: val[j] for key, val in differences.items()})
            row.update({"b_" + key: value for key, value in
                        outcome(series, b, h[j], k[j]).items()})
            if name == "primary":
                keys = sorted(set(zip(h[keep], k[keep])))
                alternatives.append([outcome(series, b, ref, target) for ref, target in keys])
        yield row


def summarize(name, rows):
    n = len(rows)
    if not n:
        print(name, "no matches")
        return

    def col(field):
        return np.array([r[field] for r in rows])

    def contrast(field):
        return col(field) - col("b_" + field)

    print(name, "mean prior seconds", round(col("prior").mean(), 4), round(col("b_prior").mean(), 4))
    print("  median differences", *(round(np.median(col("diff_"+s)), 4) for s in SCALES))
    delta = contrast("D")
    blocks = np.unique(col("block"))
    leave = [delta[col("block") != b].mean() for b in blocks if len(blocks) > 1]
    print("  matched, blocks, controls", n, len(blocks), len(set(col("b_row"))),
          "marked real/control, discordant", col("mid").sum(), col("b_mid").sum(),
          np.count_nonzero(contrast("mid")), "median gaps",
          np.median(col("prior_gap")), np.median(col("recent_gap")))
    for side in ("", "b_"):
        d = col(side+"D")
        print("  falls/ties/rises", sum(d < 0), sum(d == 0), sum(d > 0),
              "mean D, repeat MAE, gain, from last",
              *(round(col(side+k).mean(), 4) for k in ("D", "error", "gain", "last")))
    print("  contrast, detrended, from last, gain difference",
          *(round(x.mean(), 4) for x in (delta, delta - contrast("P"),
                                         contrast("last"), contrast("gain"))))
    if leave:
        print("  block omissions", round(min(leave), 4), round(max(leave), 4))
    if name == "primary":
        if n < 12 or len(blocks) < 4 or len(set(col("A"))) < 2:
            verdict = "inconclusive"
        elif (delta.mean() <= -1 and (delta - contrast("P")).mean() <= -1 and
              contrast("gain").mean() > 0 and max(leave) < 0):
            verdict = "passed"
        else:
            verdict = "failed"
        print("  planned specificity test", verdict)
    for key, value in (("A", "a"), ("A", "b"), ("first", 1)):
        part = delta[col(key) == value]
        if len(part):
            print(" ", key, value, len(part), round(part.mean(), 4))


def challenge(rows, alternatives):
    """Post-score range, counting each choice of control row pairs once."""
    n = len(rows)
    # Each matched run here is its own block, with both directions represented.
    assert n == len(alternatives) == len({r["block"] for r in rows}) == 12
    assert len({r["A"] for r in rows}) == 2
    print("options", *(len(a) for a in alternatives))

    def values(r):
        return r["D"], r["D"] - r["P"], r["last"], r["gain"]

    real = np.array([values(r) for r in rows])
    for distinct in (False, True):
        totals, passed = [], 0
        for choice in product(*alternatives):
            if distinct and len({c["row"] for c in choice}) != n:
                continue
            delta = real - np.array([values(c) for c in choice])
            total = delta.sum(axis=0)
            totals.append(total)
            if (max(total[:2]) <= -n and total[3] > 0 and
                    total[0] - delta[:, 0].min() < 0):
                passed += 1
        print("distinct required", distinct, "passes", passed, "of", len(totals))
        if totals:
            print("  D, detrended, last, gain difference min/max",
                  np.round(np.array([np.min(totals, axis=0), np.max(totals, axis=0)]) / n, 4))


def main(directory, output=None):
    x, y, series = effort.read(directory / "clall.txt", directory / "Supplementary_data.Rdata")
    full, narrow, _ = intervals(directory / "experiment_clean.RData")
    _, pairs = effort.templates(x, y)
    runs = effort.groups(x, y, pairs)
    events, gates = effort.select(series, x, y, pairs, runs)
    print("groups", len(runs), Counter(gates.values()))
    with (ROOT / "shared-effort/cases.csv").open() as file:
        expected = [(int(r["run"]), r["A"], int(r["B_row"])) for r in csv.DictReader(file)]
    assert len(runs) == 50 and len(events) == 26
    assert expected == [(r["run"], "ab"[r["sender"]], r["row"]) for r in events]
    marks = x + effort.ORIGIN, y + effort.ORIGIN
    free, coverage = [], []
    for b, t in enumerate(marks):
        blocked = np.unique([t[pair[b]+j] for pair in pairs for j in range(5)])
        free.append(other_starts(t, blocked))
        offset = effort.ORIGIN + b * 4230
        coverage.append(dict(primary=Activity(full[b], offset),
                             minus1=Activity(full[b], offset - 1),
                             plus1=Activity(full[b], offset + 1),
                             soc=Activity(narrow[b], offset)))
    print("median difference order", *SCALES)
    rows, alternatives = [], []
    block, last = 0, -np.inf
    for event in events:
        block += int(event["issue"] - last > 600)
        last = event["issue"]
        rows.extend(compare(event, block, series, marks, runs[event["run"]-1],
                            free, coverage, alternatives))
    if output:
        with open(output, "x", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
            writer.writeheader()
            writer.writerows(rows)
    for name in VARIANTS:
        keep = [r for r in rows if r["rule"] == name and r["candidates"]]
        summarize(name, keep)
        print("  eligible starts, close movement, runs with close movement",
              sum(r["candidates"] for r in keep), sum(r["close_candidates"] for r in keep),
              [r["run"] for r in keep if r["close_candidates"]])
        if name == "primary":
            shared = {r["run"] for r in keep}
            summarize("original on same runs", [r for r in rows if
                      r["rule"] == "original" and r["run"] in shared])
            challenge(keep, alternatives)
    print("run A block shared_D old_D old_mid old_close_n new_n new_D new_gain shared_gain")
    original = {r["run"]: r for r in rows if r["rule"] == "original"}
    for r in rows:
        if r["rule"] == "primary":
            old = original[r["run"]]
            print(r["run"], r["A"], r["block"], r["D"], old["b_D"], old["b_mid"],
                  old["close_candidates"], r["candidates"], r.get("b_D", "-"),
                  r.get("b_gain", "-"), r["gain"])


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:])
