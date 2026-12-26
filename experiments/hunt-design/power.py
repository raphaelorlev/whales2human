"""Conditional rank-test planning on whole dates. All scores are in minutes."""
from __future__ import annotations

import csv
import hashlib
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import require
from schedule import SIZE

GRID = (5, 10, 15, 20, 25, 30, 35, 40, 50, 70)
BUDGETS = (10, 35)
TARGETS = (1300, 2600)
Z = 1.959963984540054


def inputs(path):
    path = Path(path)
    result = {}
    with (path / "support.tsv").open() as src:
        for r in csv.DictReader(src, delimiter="\t"):
            b, d, v = (int(r[k]) for k in ("bank", "day", "variant"))
            name = f"v{v}-b{b}-d{d}.bin"
            require(r["file"] == name and (v, b, d) not in result, "unexpected file entry")
            data = (path / name).read_bytes()
            require(hashlib.sha256(data).hexdigest() == r["sha256"], "simulated score digest")
            table = np.frombuffer(data, dtype="<f8").reshape(SIZE, 4)
            require(np.all((table[:, :2] > 0) == np.isfinite(table[:, 2:])), "support")
            result[v, b, d] = table[:, 2:]
    require(set(result) == {(v, b, d) for v in range(4) for b in range(2) for d in range(7)},
            "incomplete banks")
    return result


def wilson(k, n):
    p, s = k / n, Z ** 2
    center = (k + s / 2) / (n + s)
    half = Z * math.sqrt(n * p * (1 - p) + s / 4) / (n + s)
    return max(0., center - half), min(1., center + half)


def threshold(difference, n):
    """Smallest nonnegative shift in .001 min strictly beating rank 10 in >=80%."""
    k = math.ceil(.8 * len(difference)) - 1
    return max(0, int(np.partition(difference, k)[k]) // n + 1)


def report(difference, n, model, target, status="ok"):
    p = len(difference)
    k = int(np.sum(difference < (n * target if model == "shift" else 0)))
    low, high = wilson(k, p)
    verdict = "clears" if low >= .80 else "misses" if high < .80 else "uncertain"
    if not target:
        verdict = "calibrated" if .03 <= k / p <= .07 else "suspend"
    elif status != "ok":
        verdict = status
    return dict(n=n, model=model, minutes=target / 1000, hits=k, panels=p,
                frequency=k / p, low=low, high=high, verdict=verdict)


@dataclass
class Distribution:
    values: list
    scores: list
    amounts: np.ndarray
    offset: np.ndarray
    flat: np.ndarray


def distribution(bank, design):
    values = [x[np.isfinite(x[:, :design+1]).all(axis=1)] for x in bank]
    nums = np.array([len(x) for x in values])
    if nums.min() < 1024:
        return None
    scores = [x[:, 0] if design == 0 else x[:, 0] - x[:, 1] for x in values]
    y = [np.rint(x * 1000).astype(np.int64) for x in scores]
    if not any(np.ptp(r) for r in y):
        return None
    return Distribution(values, y, nums, np.cumsum(nums) - nums, np.concatenate(y))


def tilt(values, target):
    middle = [np.ascontiguousarray(x[:, 0]) for x in values]
    centered = [x - x.min() for x in middle]
    original = float(np.mean([x.mean() for x in middle]))
    goal = original - target / 1000

    def expected(b):
        terms = []
        for x, m in zip(centered, middle):
            w = np.exp(-b * x)
            terms.append(w @ m / w.sum())
        return np.mean(terms)

    hi = 1.
    while hi <= 1024 and expected(hi) > goal:
        hi *= 2
    if hi > 1024:
        return None, dict(status="outside_bank", before=original)
    lo = 0.
    for _ in range(60):
        b = (hi + lo) / 2
        if expected(b) <= goal:
            hi = b
        else:
            lo = b
    b = (hi + lo) / 2
    cdfs, ess, control, initial_control = [], [], [], []
    for x, r in zip(centered, values):
        w = np.exp(-b * x)
        q = w.cumsum()
        cdfs.append(q / q[-1])
        w /= w.sum()
        ess.append(1 / (w @ w))
        # For the M-only design, C is defined on just a subset. Track it
        # descriptively on that subset for each type (renormalize weights).
        ok = np.isfinite(r[:, 1])
        if ok.any() and w[ok].sum() > 0:
            control.append((w[ok] @ r[ok, 1]) / w[ok].sum())
            initial_control.append(r[ok, 1].mean())
    status = "unstable" if min(ess) < 100 else "ok"
    return cdfs, dict(status=status, beta=b, before=original, after=expected(b),
                      min_effective_orders=min(ess),
                      c_before_if_available=np.mean(initial_control) if control else np.nan,
                      c_after_if_available=np.mean(control) if control else np.nan,
                      c_types=len(control))


def simulate(data, design, variant=0, omit=0, reverse=0):
    days = [d for d in range(7) if d + 1 != omit]
    primary = not (variant or omit or reverse)
    sizes = GRID if primary else BUDGETS
    panels = 8192 if primary else 4096
    args = dict(variant=variant, design=design, omit=omit, reverse=reverse)
    comparisons, test = [distribution([data[variant, b, d] for d in days], design)
                         for b in (reverse, 1 - reverse)]
    if comparisons is None or test is None:
        return [args | dict(verdict="unsupported")], [], []
    gen = np.random.default_rng([1229480, 1, variant, design, omit, reverse])
    laws, params = {}, []
    for target in TARGETS:
        cdf, q = tilt(test.values, target)
        params.append(args | dict(minutes=target / 1000) | q)
        if cdf is not None:
            laws[target] = cdf, q["status"]
    scores = np.zeros((panels, 199), dtype=np.int64)
    test_sum = np.zeros(panels, dtype=np.int64)
    shifted = {target: np.zeros_like(test_sum) for target in laws}
    results, limits = [], []
    for n in range(1, max(sizes) + 1):
        typ = (gen.random(panels) * len(days)).astype(int)
        u = gen.random((panels, 200))
        idx = (u[:, :199] * comparisons.amounts[typ, None]).astype(int)
        idx += comparisons.offset[typ, None]
        scores += comparisons.flat[idx]
        test_sum += test.flat[test.offset[typ] + (u[:, -1] * test.amounts[typ]).astype(int)]
        if n <= max(BUDGETS):
            for i, group_scores in enumerate(test.scores):
                sel = np.flatnonzero(typ == i)
                for target, (cdf, _) in laws.items():
                    draw = np.searchsorted(cdf[i], u[sel, -1], side="right")
                    shifted[target][sel] += group_scores[draw]
        if n in sizes:
            cutoff = np.partition(scores, 9, axis=1)[:, 9]
            diff = test_sum - cutoff
            mde = threshold(diff, n)
            require(np.mean(diff < n * mde) >= .8 and
                    (not mde or np.mean(diff < n * (mde - 1)) < .8), "shift quantile")
            limits.append(args | dict(n=n, detectable_minutes=mde / 1000, panels=panels))
            for target in (0, *TARGETS):
                results.append(args | report(diff, n, "shift", target))
            if n in BUDGETS:
                for target in TARGETS:
                    if target in laws:
                        gap = shifted[target] - cutoff
                        results.append(args | report(gap, n, "tilt", target, laws[target][1]))
                    else:
                        results.append(args | dict(n=n, model="tilt", minutes=target / 1000,
                                                   verdict="outside_bank"))
    return results, limits, params


def scenarios():
    for d in (0, 1):
        yield (d,)
        for omit in range(1, 8):
            yield d, 0, omit
        yield d, 0, 0, 1
        for v in (1, 2, 3):
            yield d, v


def dump(file, rows):
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with file.open("x", newline="") as f:
        out = csv.DictWriter(f, fieldnames=keys, delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def main(root, destination):
    path = Path(destination)
    path.mkdir(parents=True, exist_ok=True)
    data = inputs(root)
    results, limits, params = [], [], []
    for args in scenarios():
        r, l, p = simulate(data, *args)
        results.extend(r)
        limits.extend(l)
        params.extend(p)
        print("completed", args, flush=True)
    for name, rows in [("results", results), ("limits", limits), ("laws", params)]:
        dump(path / (name + ".tsv"), rows)


if __name__ == "__main__":
    main(*sys.argv[1:])
