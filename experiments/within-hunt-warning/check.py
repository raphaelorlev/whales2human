"""Reconstruct #3348 from its plan and separate within-run Brier savings."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from itertools import pairwise, permutations
from pathlib import Path
from typing import NamedTuple

import numpy as np

SECOND = 1_000_000
DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
CLOCKS = {
    "sw02_254": {"a": (40164,), "b": (37731,), "c": (38055,)},
    "sw14_119": {"a": (0, 697, 33363), "b": (1870.17, 0, 31572)},
    "sw15_061": {"b": (0, 0, 26738), "c": (3833.84, 0, 21743)},
    "sw15_078": {"a": (0, 0, 35538), "b": (1224.22, 642, 18930)},
    "sw15_090": {"a": (0, 0, 36851), "b": (1449.72, 0, 32423)},
    "sw15_091": {"a": (0, 0, 31504), "b": (2011.47, 5373, 29500)},
    "sw18_140": {"a": (0,), "b": (2093.46,)},
    "sw21_215": {"a": (0,), "b": (13570.05,)},
}


def read(path):
    with open(path, "rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != DIGEST:
            raise ValueError("S429C checksum mismatch")
    marks = {day + tag: {} for day in CLOCKS for tag in CLOCKS[day]}
    with open(path) as source:
        next(source)
        for line in source:
            _, sec, name, z = line.split()
            tag = name.strip('"')
            if tag in marks:
                marks[tag].setdefault(round(float(sec) * SECOND), np.nan if z == "NA" else float(z))
    traces = {}
    for tag, values in marks.items():
        shift, *limits = CLOCKS[tag[:-1]][tag[-1]]
        t = np.array(sorted(values))
        if limits:
            t = t[(t >= limits[0] * SECOND) & (t <= limits[1] * SECOND)]
        z = np.array([values[k] for k in t])
        t += round(shift * SECOND)
        if tag.startswith("sw02"):
            keep = t >= 55200 * SECOND
            t, z = t[keep], z[keep]
        traces[tag] = t, z
    return traces


def starts(t):
    return np.r_[0, np.flatnonzero(np.diff(t) >= 480 * SECOND) + 1]


def depth(t, z, at):
    i = t.searchsorted(at, side="right") - 1
    if i < 0 or at - t[i] > 30 * SECOND:
        return np.nan
    return z[i]


class History(NamedTuple):
    run: int
    current_depth: float
    motion: list
    pace: list
    times: np.ndarray
    depths: np.ndarray


def history(trace, r, listener, strict=False):
    t, z = trace
    n = t.searchsorted(r)
    bounds = starts(t[:n])
    k = bounds[-1]
    if len(bounds) < 2 or n - k < 302 or r - t[n - 1] > 15 * SECOND:
        return None
    age = (r - t[k]) / SECOND
    if not 600 <= age <= 3605:
        return None
    previous = [(t[j - 1] - t[i]) / SECOND for i, j in pairwise(bounds[1:]) if j - i >= 302]
    t, z = t[k:n], z[k:n]
    d = [depth(t, z, r - (20 + 60 * j) * SECOND) for j in range(6)]
    if not np.isfinite(d).all() or d[0] < 200:
        return None
    peak = np.nanmax(z[t <= r - 20 * SECOND])
    if listener and (d[0] < 0.8 * peak or d[2] - d[0] >= 50):
        return None
    if strict and np.any(np.diff(d) >= 20):
        return None
    motion = [
        age / 60,
        *(max(0, age / 60 - j) for j in range(10, 61, 10)),
        d[0],
        peak,
        d[0] / peak,
        *(v - d[0] for v in d[1:]),
        np.mean(previous) if previous else 0,
        int(not previous),
    ]
    pace = []
    edges = t.searchsorted(r + np.arange(-240, 1, 60) * SECOND)
    for i, j in pairwise(edges):
        gaps = np.diff(t[i:j])
        regular = gaps[(250000 <= gaps) & (gaps <= 2500000)]
        if len(regular) < 10:
            return None
        pace.append(np.log(np.median(regular) / SECOND))
    return History(len(bounds), d[0], motion, pace, t, z)


def copies(a, b, r):
    """Match four successive differences while allowing travel on first mark."""
    times = a.times[a.times >= r - 240 * SECOND]
    gaps = np.diff(times)
    windows = np.lib.stride_tricks.sliding_window_view(gaps, 4)
    valid = ((windows >= 250000) & (windows <= 2500000)).all(axis=1)
    first = times[:-4][valid]
    lo = b.times.searchsorted(first - 2500000)
    hi = np.minimum(b.times.searchsorted(first + 2500000, "right"), len(b.times) - 4)
    other = np.lib.stride_tricks.sliding_window_view(np.diff(b.times), 4)
    candidates = windows[valid]
    for offset in range(max(hi - lo)):
        ok = lo + offset < hi
        delta = other[lo[ok] + offset] - candidates[ok]
        if (np.abs(delta) <= 2000).all(axis=1).any():
            return True
    return False


def verify_prefix(trace, r, listener, original):
    t, z = trace
    n = t.searchsorted(r)
    edited = (np.r_[t[:n], r, r + 1], np.r_[z[:n], 0.0, 0.0])
    rebuilt = history(edited, r, listener)
    assert rebuilt[:4] == original[:4]
    assert np.array_equal(rebuilt.times, original.times)
    assert np.array_equal(rebuilt.depths, original.depths, equal_nan=True)


class Issue(NamedTuple):
    b: str
    run: int
    minute: int
    a: str
    other_run: int
    y: int
    own: list
    partner: list
    recent: float
    older: float


def panel(traces, shift=0, strict=False):
    counts = Counter()
    rows = []
    for day, tags in CLOCKS.items():
        for sender, listener in permutations(tags, 2):
            A, B = day + sender, day + listener
            times = traces[B][0]
            offset = shift * (60 if day == "sw02_254" else 3) * SECOND
            sender_trace = traces[A][0] + offset, traces[A][1]
            boundaries = [*starts(times)[1:], len(times)]
            for left, right in pairwise(boundaries):
                end = times[right - 1]
                for minute in range(10, 61):
                    tick = times[left] + minute * 60 * SECOND
                    if tick > end:
                        break
                    counts["ticks"] += 1
                    t = times[times.searchsorted(tick)]
                    if t > tick + 5 * SECOND:
                        counts["missing"] += 1
                        continue
                    r = t - 90 * SECOND
                    b = history(traces[B], t, True, strict)
                    if b is None:
                        counts["B"] += 1
                        continue
                    a = history(sender_trace, r, False)
                    if a is None:
                        counts["A"] += 1
                        continue
                    prior = depth(b.times, b.depths, r - 20 * SECOND)
                    if not np.isfinite(prior) or abs(prior - a.current_depth) < 25:
                        counts["depth"] += 1
                        continue
                    if copies(a, b, r):
                        counts["copies"] += 1
                        continue
                    verify_prefix(sender_trace, r, False, a)
                    verify_prefix(traces[B], t, True, b)
                    recent = a.pace[2] - a.pace[3]
                    if times[-1] < t + 1080 * SECOND:
                        counts["short +" if recent > 0 else "short other"] += 1
                        continue
                    rows.append(
                        Issue(
                            B,
                            b.run,
                            minute,
                            A,
                            a.run,
                            int(end <= t + 600 * SECOND),
                            b.motion + b.pace,
                            a.motion + [np.mean(a.pace)],
                            recent,
                            a.pace[0] - a.pace[1],
                        )
                    )
    print("screens", dict(counts))
    return rows


def sigmoid(x):
    return np.exp(-np.logaddexp(0.0, -x))


def fit(x, y, w, train):
    """Newton iteration on summed losses. Return held logits and raw cue slope."""
    mean = np.average(x[train], axis=0, weights=w[train])
    sd = np.sqrt(np.average((x[train] - mean) ** 2, axis=0, weights=w[train])).clip(1e-9)
    design = np.column_stack((np.ones(len(y)), (x - mean) / sd))
    z = design[train]
    assert len(set(y[train])) == 2
    beta = np.zeros(z.shape[1])
    penalty = np.diag([0.0] + [0.1] * (len(beta) - 1))
    for _ in range(100):
        p = sigmoid(z @ beta)
        gradient = z.T @ (w[train] * (p - y[train])) + penalty @ beta
        if np.max(np.abs(gradient)) < 1e-11:
            return design[~train] @ beta, beta[-1] / sd[-1]
        hessian = (z.T * (w[train] * p * (1 - p))) @ z + penalty
        beta -= np.linalg.solve(hessian, gradient)
    raise ArithmeticError("fit failed")


def forecast(rows, path):
    days = np.array([row.b[:-1] for row in rows])
    blocks = np.where(days == "sw15_091", "sw15_090", days)
    multiplicity = Counter(row[:3] for row in rows)
    w = np.array([1 / multiplicity[row[:3]] for row in rows])
    y = np.array([row.y for row in rows])
    print(
        "pairs, issues, runs, positives, distinct endings",
        len(rows),
        len(multiplicity),
        len({r[:2] for r in rows}),
        sum(y),
        len({r[:2] for r in rows if r.y}),
    )
    if path:
        assert (len(rows), len(multiplicity), sum(y)) == (777, 708, 194)
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[row[:2] + row[3:5]].append(i)
    for block in np.unique(blocks):
        w[blocks == block] /= w[blocks == block].sum()
    own = np.array([r.own for r in rows])
    rival = np.column_stack((own, [r.partner for r in rows]))
    cue = np.array([r.recent for r in rows])
    designs = [
        own,
        rival,
        np.column_stack((rival, cue)),
        np.column_stack((rival, [r.older for r in rows])),
    ]
    logits = np.zeros((len(rows), 4))
    slope = np.zeros(len(rows))
    assert len(np.unique(blocks)) == 7
    for block in np.unique(blocks):
        test = blocks == block
        for j, design in enumerate(designs):
            logits[test, j], raw = fit(design, y, w, ~test)
            if j == 2:
                slope[test] = raw
    p = sigmoid(logits)
    e = y[:, None] - p
    print("own rival recent older")
    loss = np.average(e**2, axis=0, weights=w)
    print("loss", loss, "misses", ((p >= 0.5) != y[:, None]).sum(axis=0))
    if path:
        assert np.max(abs(loss[1:3] - [0.108139, 0.107229])) <= 1e-6
        with path.open("x", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(
                [
                    "B",
                    "run",
                    "minute",
                    "A",
                    "arun",
                    "y",
                    "weight",
                    "own",
                    "rival",
                    "recent",
                    "older",
                    "speedup",
                    "slope",
                ]
            )
            for i, row in enumerate(rows):
                writer.writerow([*row[:6], w[i], *p[i], cue[i], slope[i]])
    return days, blocks, y, w, groups, e, cue, logits[:, 2], slope


def decompose(days, blocks, y, w, groups, e, cue, logit, slope):
    within = np.empty_like(e)
    between = np.empty_like(e)
    mixed = np.zeros(len(y), dtype=bool)
    rotated = np.empty(len(y))
    flat = np.empty(len(y))
    counts = Counter()
    for idx in groups.values():
        avg = np.average(e[idx], axis=0, weights=w[idx])
        between[idx] = avg**2
        within[idx] = (e[idx] - avg) ** 2
        mixed[idx] = np.ptp(y[idx]) > 0
        counts["mixed" if mixed[idx[0]] else "constant"] += 1
        counts["single"] += len(idx) == 1
        # Each held tick receives each contrast exactly once across cyclic shifts.
        z = logit[idx, None] + slope[idx, None] * (cue[idx] - cue[idx, None])
        center = np.average(cue[idx], weights=w[idx])
        residual = y[idx] - sigmoid(logit[idx] + slope[idx] * (center - cue[idx]))
        flat[idx] = (residual - np.average(residual, weights=w[idx])) ** 2
        rotated[idx] = np.mean((y[idx, None] - sigmoid(z)) ** 2, axis=1)
    assert np.allclose(w @ (between + within), w @ (e**2))
    print(
        "groups", dict(counts), "mixed rows", mixed.sum(), "mixed blocks", len(set(blocks[mixed]))
    )
    print(
        "rival, flattened recent, recent within",
        w @ within[:, 1] / 7,
        w @ flat / 7,
        w @ within[:, 2] / 7,
    )
    print("between", w @ between / w.sum(), "within", w @ within / w.sum())
    # All columns are losses saved. Mixed numerator uses full weight initially.
    gains = np.column_stack(
        (
            e[:, 1] ** 2 - e[:, 2] ** 2,
            within[:, 1] - within[:, 2],
            mixed * (within[:, 1] - within[:, 2]),
            rotated - e[:, 2] ** 2,
            within[:, 1] - within[:, 3],
        )
    )

    def summary(mask):
        result = np.average(gains[mask], weights=w[mask], axis=0)
        mass = np.average(mixed[mask], weights=w[mask])
        result[2] = result[2] / mass if mass else np.nan
        return result

    print("day rows positives | total within mixed-within rotation older-within")
    for day in np.unique(days):
        mask = days == day
        print(day, mask.sum(), y[mask].sum(), summary(mask))
    print("all", summary(np.ones(len(y), bool)))
    for block in np.unique(blocks):
        print("omit", block, summary(blocks != block))
    values = np.array([summary(blocks == b)[[1, 3]] for b in np.unique(blocks)])
    draws = np.random.default_rng(20261226).integers(0, 7, size=(10000, 7))
    print(
        "95% within and rotation", np.quantile(values[draws].mean(axis=1), [0.025, 0.975], axis=0)
    )


if __name__ == "__main__":
    np.set_printoptions(precision=9, floatmode="fixed", suppress=True)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("target", type=Path)
    parser.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    target = args.target.resolve()
    if target.is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("private output must be outside the repository")
    traces = read(args.source)
    reference = {}
    panels = [(0, False)]
    if args.stress:
        panels += [(-1, False), (1, False), (0, True)]
    for shift, strict in panels:
        print("clock direction", shift, "strict ascent", strict)
        rows = panel(traces, shift, strict)
        result = forecast(rows, None if reference else target)
        decompose(*result)
        calls = {row[:4]: z >= 0 for row, z in zip(rows, result[-2])}
        if reference:
            common = calls.keys() & reference.keys()
            print(
                "lost added flipped",
                len(reference) - len(common),
                len(calls) - len(common),
                sum(calls[k] != reference[k] for k in common),
            )
        else:
            reference = calls
