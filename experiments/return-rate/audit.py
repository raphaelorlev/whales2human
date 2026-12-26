"""T-642. Replace the current return indicator by a running, same-role rate."""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import expected_turn as parent


@dataclass
class Row:
    key: tuple
    block: tuple
    count: int
    hits: int
    future: tuple
    lead: tuple


def past(events, now):
    marks = [bit for when, bit in events if now - 20 <= when < now]
    return len(marks), sum(marks)


def select(root, offset):
    tags = parent.DEV + parent.LATER
    calls = parent.read_calls(root, tags)
    for tag in tags:
        group = calls[tag]
        data = parent.sensors(root, tag)
        marks = sorted((s, c.line) for c in group for s in accumulate(c.gaps, initial=c.start))
        counts = Counter()
        history, first = defaultdict(list), {}
        last_full = last_online = -100
        proposals = sorted(parent.scheduled(group, counts), key=lambda r: (r[0], r[2].line))
        for t, u, v, cue in proposals:
            used = (u, v, cue) if cue else (u, v)
            d = t + parent.BAND
            if any(parent.competes(c, marks, d, parent.CLOSE) for c in used):
                counts["competing"] += 1
                continue
            i = int(10 * t) + offset
            window = data[i - 200 : i + 41]
            if i < 200 or len(window) < 207 or not np.isfinite(window[:207]).all():
                counts["history"] += 1
                continue
            voice = tag, v.rec, v.role
            events = history[voice]
            n, hits = past(events, d)
            # Changing all later decisions or inserting a mark now cannot enter R.
            if past(events + [(d, 1), (d + 2, 1)], d) != (n, hits):
                raise ValueError("cutoff")
            online = t - last_online >= 2
            if online:
                events.append((d, int(cue is not None)))
                last_online = t
            follow = len(window) == 241 and np.isfinite(window[207:]).all()
            full = follow and t - last_full >= 2
            if full != online:
                counts["full_only" if full else "online_only"] += 1
            if not full:
                counts["spacing" if follow else f"followup_{int(cue is not None)}"] += 1
                continue
            last_full = t
            counts["kept"] += 1
            rates, _ = parent.log_rates(window)
            block = (*voice, int((d - first.setdefault(voice, d)) // 20))
            key = tag, u.line, v.line, cue.line if cue else 0
            gap = v.start - u.start
            yield Row(
                key,
                block,
                n,
                hits,
                (parent.features(window, rates, group, t, gap, 0), rates[220]),
                (parent.features(window, rates, group, t, gap, 46), rates[174]),
            )
        print(tag, "calls", len(group), dict(counts), file=sys.stderr)


def score(rows, later, target, out):
    if not later:
        rows = [r for r in rows if r.key[0] in parent.DEV]
    tags = np.array([r.key[0] for r in rows])
    x, y = map(np.array, zip(*(getattr(r, target) for r in rows)))
    mark = np.array([int(bool(r.key[3])) for r in rows])
    counts = np.array([r.count for r in rows])
    hits = np.array([r.hits for r in rows])
    bins = defaultdict(list)
    for i, r in enumerate(rows):
        bins[r.block].append(i)
    fraction = np.zeros(len(rows))
    for ix in bins.values():
        fraction[ix] = mark[ix].mean()
    history, observed, running, shifted, pooled, variance = np.zeros((6, len(rows)))
    for train, test in parent.folds(tags, later):
        history[test], _ = parent.ridge(x, y, train, test)
        observed[test], beta = parent.ridge(np.column_stack((x, mark)), y, train, test)
        rate = (hits[test] + mark[train].mean()) / (counts[test] + 1)
        zero = observed[test] - beta * mark[test]
        running[test] = zero + beta * rate
        q = fraction[test]
        pooled[test] = zero + beta * q
        variance[test] = beta**2 * q * (1 - q)
        shifted[test] = (1 - q) * (zero - y[test]) ** 2 + q * (zero + beta - y[test]) ** 2
        np.testing.assert_allclose(
            shifted[test], (pooled[test] - y[test]) ** 2 + variance[test], atol=1e-12, rtol=0
        )
    losses = (np.array([history, running, observed, pooled]) - y) ** 2
    panel = parent.LATER if later else parent.DEV
    daily = []
    print(
        target,
        "later" if later else "development",
        "n marks cold bins mixed mixed_n wins H R M R-M marked_R-M shift-M pool-M variance",
    )
    for tag in panel:
        ix = tags == tag
        marked = ix & (mark == 1)
        h, r, m, p = losses[:, ix].mean(axis=1)
        saving = losses[1] - losses[2]
        mixed = ix & (fraction > 0) & (fraction < 1)
        unique = {rows[i].block for i in np.flatnonzero(ix)}
        blocks = {rows[i].block for i in np.flatnonzero(mixed)}
        values = [
            h,
            r,
            m,
            r - m,
            saving[marked].mean() if marked.any() else np.nan,
            shifted[ix].mean() - m,
            p - m,
            variance[ix].mean(),
        ]
        print(
            tag,
            ix.sum(),
            marked.sum(),
            (counts[ix] == 0).sum(),
            len(unique),
            len(blocks),
            mixed.sum(),
            (saving[ix] > 0).sum(),
            *(f"{v:.9f}" for v in values),
        )
        daily.append(values)
        if out:
            for i in np.flatnonzero(ix):
                out.writerow(
                    [
                        target,
                        *rows[i].key,
                        counts[i],
                        hits[i],
                        y[i],
                        history[i],
                        running[i],
                        observed[i],
                        shifted[i],
                        *losses[:3, i],
                    ]
                )
    print("equal dates", *(f"{v:.9f}" for v in np.mean(daily, axis=0)))
    gains = np.array(daily)[:, 3]
    deleted = (gains.sum() - gains) / (len(panel) - 1)
    print("omit one test date R-M (fixed fits)", f"{deleted.min():.9f}", f"{deleted.max():.9f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--offset", type=int, choices=(-1, 0, 1), default=0)
    parser.add_argument("--details", type=argparse.FileType("w"))
    args = parser.parse_args()
    out = csv.writer(args.details, lineterminator="\n") if args.details else None
    if out:
        out.writerow(
            [
                "target",
                "tag",
                "u",
                "v",
                "mark",
                "n",
                "hits",
                "y",
                "H",
                "R",
                "M",
                "shift",
                "H2",
                "R2",
                "M2",
            ]
        )
    rows = list(select(args.root, args.offset))
    for target in ("future", "lead"):
        for later in (False, True):
            score(rows, later, target, out)


if __name__ == "__main__":
    main()
