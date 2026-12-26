"""Finite schedule check. Reuses only parsing, age profiles and clock constants.

All alignment, membership, assignment, scoring and finite comparisons below
are independent of the Monte Carlo code in the earlier design study.
"""
import itertools as it
import json
import math
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hunt-design"))
from records import GROUPS, extract, read_seven, require

QUIET = 55200


@dataclass
class Calendar:
    source: np.ndarray
    start: np.ndarray
    blocks: tuple

    def __len__(self):
        return len(self.source)


def intervals(free):
    return tuple(block for block in np.split(free, 1 + np.flatnonzero(np.diff(free) != 1))
                 if len(block))


def calendar(r, offset, law):
    """Every permutation over eligible source labels, in lexicographic order."""
    slots = np.flatnonzero(r.complete & (r.end + offset >= QUIET))
    blocks = intervals(slots)
    zones = blocks if law in ("R", "Fblocks") else (slots,)
    assignments = list(it.product(*(it.permutations(z) for z in zones)))
    source = np.tile(np.arange(len(r.start)), (len(assignments), 1))
    for j, group in enumerate(zones):
        if len(group):
            source[:, group] = np.array([v[j] for v in assignments])
    start = np.tile(r.start, (len(source), 1))
    if law == "R":
        cycles = np.diff(r.start)
        for zone in blocks:
            length = cycles[source[:, zone]]
            end = start[:, zone[0], None] + np.cumsum(length, axis=1)
            require(np.all(np.abs(end[:, -1] - r.start[zone[-1] + 1]) < 1.e-6), "block endpoint")
            start[:, zone[1:]] = end[:, :-1]
    if law != "U":
        clearance = 0 if law == "nonoverlap" else 480
        fits = np.all(r.length[source[:, :-1]] + clearance <= np.diff(start, axis=1) + 1.e-6, axis=1)
        if law == "R":
            require(fits.all(), "cycle lost its rest")
        source, start = source[fits], start[fits]
    require(len(source) and np.array_equal(source[0], np.arange(len(r.start))), "identity order lost")
    return Calendar(source, start, tuple(map(len, blocks)))


def pair(a, b, ca, cb, ao, bo, difference, cap):
    """For each ordered pair of tag schedules retain all candidate slots as bits.

    A row for one B slot may have multiple A stops. First drop singletons,
    then intersect candidate masks. A true slot stays in the mask until scoring.
    """
    ai = np.repeat(np.arange(len(ca)), len(cb))
    bi = np.tile(np.arange(len(cb)), len(ca))
    bits = 1 << np.arange(len(b.start), dtype=np.int64)
    require(len(bits) < 63, "slot mask width")
    mask = np.full((len(ai), len(bits)), int(bits.sum()), dtype=np.int64)
    kept = np.zeros_like(mask, dtype=np.int16)
    raw = np.zeros(len(ai), dtype=np.int16)
    for k in np.flatnonzero(a.complete):
        donor = ca.source[ai, k]
        start = ca.start[ai, k]
        end = start + a.length[donor]
        use = (a.last[donor] >= 100) & (end + ao >= QUIET)
        if not use.any():
            continue
        aligned = end + difference
        slot = (cb.start[bi] <= aligned[:, None]).sum(axis=1) - 1
        bstart = cb.start[bi, np.maximum(slot, 0)]
        age = np.floor(aligned - bstart).astype(int)
        gap = np.abs((bstart - start) - difference)
        rows = np.flatnonzero(use & (slot >= 0) & (gap >= 180) & (gap < 900)
                              & (age >= 300) & (age <= cap))
        sub = bi[rows]
        moment = cb.start[sub] + age[rows, None]
        viable = b.alive[cb.source[sub], age[rows, None] - 300] & (moment + bo >= QUIET)
        actual = viable[np.arange(len(rows)), slot[rows]]
        raw[rows[actual]] += 1
        good = actual & (viable.sum(axis=1) > 1)
        idx = rows[good]
        kept[idx, slot[idx]] += 1
        mask[idx, slot[idx]] &= viable[good].astype(np.int64) @ bits
    return raw, kept, mask


def analyse(tags, offsets, calendars, shift=0, cap=3600):
    keys = list(tags)
    dims = [len(calendars[t]) for t in keys]
    n = math.prod(dims)
    require(n <= 103680, "unexpected roster")
    lookup = dict(zip(keys, np.unravel_index(np.arange(n), dims)))
    altered = {k: off + (k != keys[0]) * shift for k, off in offsets.items()}
    raw_total = np.zeros(n, int)
    count = np.zeros(n, int)
    hunts = np.zeros(n, int)
    sums = np.zeros((n, 3))
    for b in keys:
        r, cb, ix = tags[b], calendars[b], lookup[b]
        bits = 1 << np.arange(len(r.start), dtype=np.int64)
        kept = np.zeros((n, len(bits)), dtype=np.int16)
        mask = np.full_like(kept, int(bits.sum()), dtype=np.int64)
        for a in keys:
            if a == b:
                continue
            ca = calendars[a]
            raw, cnt, masks = pair(tags[a], r, ca, cb, offsets[a], offsets[b],
                                   altered[a] - altered[b], cap)
            ids = lookup[a] * len(cb) + ix
            raw_total += raw[ids]
            kept += cnt[ids]
            mask &= masks[ids]
        for k in np.flatnonzero(r.complete):
            which = np.flatnonzero(kept[:, k] > 0)
            require(np.all(mask[which, k] & bits[k]), "missing actual slot")
            other_mask = mask[which, k] ^ bits[k]
            use = other_mask != 0
            rows = which[use]
            if not len(rows):
                continue
            comp = (other_mask[use, None] & bits) != 0
            durations = r.length[cb.source[ix[rows]]]
            room = cb.start[ix[rows], k + 1] - cb.start[ix[rows], k] - 480 + 1.e-6
            blocked = comp & (durations > room[:, None])
            diff = (durations[:, k, None] - durations) / 60
            w = kept[rows, k]
            scale = w / comp.sum(axis=1)
            sums[rows, 0] += scale * (comp * diff).sum(axis=1)
            sums[rows, 1] += scale * blocked.sum(axis=1)
            sums[rows, 2] += scale * (blocked * diff).sum(axis=1)
            count[rows] += w
            hunts[rows] += 1
    have = count > 0
    sums[have] /= count[have, None]
    sums[~have] = np.nan
    return sums, raw_total, count, hunts


def toy():
    def profile(segments):
        t = np.concatenate([np.arange(QUIET + x, QUIET + x + y + 1, dtype=float)
                            for x, y in segments])
        return extract(t, np.full(t.size, 300.))
    tags = {"a": profile([(960, 720), (8000, 0)]),
            "b": profile([(1200, 600), (2340, 660), (4020, 1200), (5700, 0)])}
    off = dict(a=0., b=0.)
    masses = {}
    for law in ("F", "R"):
        cal = {t: calendar(r, 0., law) for t, r in tags.items()}
        means, raw, count, hunts = analyse(tags, off, cal)
        require(np.all((raw == 1) & (count == 1) & (hunts == 1)), "toy roster")
        vals = np.rint(means[:, 0] * 60).astype(int)
        require(np.allclose(vals, means[:, 0] * 60), "integer-second toy")
        first = tags["b"].length[cal["b"].source[:, 0]]
        require(np.all(cal["b"].start[:, 0] == QUIET + 1200), "first start")
        require(tags["b"].alive[:3, 480 - 300].all(), "all profiles eligible")
        require(np.array_equal(vals, first - (2460 - first) / 2), "same-age mean")
        masses[law] = Counter(map(int, vals))
    masses["same_age"] = Counter([-330, -240, 570])
    eight = {k: repeated(v, 8) for k, v in masses.items()}
    out = {}
    for truth, tested in [("F", "same_age"), ("R", "same_age"), ("F", "F")]:
        data, reference = eight[truth], eight[tested]
        lower = {x: Fraction(sum(w for y, w in reference.items() if y <= x),
                             sum(reference.values())) for x in data}
        hit = sum(w for x, w in data.items() if lower[x] <= Fraction(1, 20))
        out[truth + "_tested_by_" + tested] = dict(
            rejected=hit, panels=sum(data.values()), rate=str(Fraction(hit, sum(data.values()))),
            max_p=str(max(lower.values())))
    return dict(day_scores_seconds={k: dict(v) for k, v in masses.items()}, panels=out)


def repeated(frequencies, copies):
    result = Counter({0: 1})
    for _ in range(copies):
        nxt = Counter()
        for x, w in result.items():
            for y, v in frequencies.items():
                nxt[x + y] += w * v
        result = nxt
    return result


def statistics(q):
    scores, before, counts, dives = q
    ok = counts > 0
    x = scores[ok, 0]
    require(len(x) > 0, "no support")
    a = scores[0]
    lower, upper = np.quantile(x, [.025, .975], method="inverted_cdf")
    return dict(total=len(ok), supported=int(ok.sum()), before=int(before[0]), stops=int(counts[0]),
                hunts=int(dives[0]), observed=a[0] if ok[0] else None, mean=x.mean(),
                le_observed=int((x <= a[0] + 1.e-8).sum()) if ok[0] else None,
                fraction=float(np.mean(x <= a[0] + 1.e-8)) if ok[0] else None,
                low=lower, high=upper,
                impossible=scores[ok, 1].mean(), contribution=scores[ok, 2].mean(),
                other=(x - scores[ok, 2]).mean(), actual_impossible=a[1] if ok[0] else None,
                actual_contribution=a[2] if ok[0] else None)


def exact(path):
    day, tags, _, _ = next(read_seven(path))
    require(day == 0 and list(tags) == list("abc"), "2002 only")
    offsets, = GROUPS[0]
    def schedules(law):
        return {k: calendar(v, offsets[k], law) for k, v in tags.items()}
    first = schedules("F")
    require(math.prod(map(len, first.values())) == 13824, "fitted count")
    true = {k: Calendar(c.source[:1], c.start[:1], c.blocks) for k, c in first.items()}
    obs = statistics(analyse(tags, offsets, true))
    require(obs["stops"] == 3 and round(obs["observed"], 2) == -9.07, "source gate")
    report = {}
    laws = ["F", "U", "nonoverlap", "R"]
    if any(len(c.blocks) > 1 for c in first.values()):
        laws.append("Fblocks")
    for law in laws:
        cal = schedules(law)
        tests = [("original", 0, 3600)]
        if law in ("F", "R"):
            tests += [("early", -60, 3600), ("late", 60, 3600), ("age45", 0, 2700)]
        for key, shift, cap in tests:
            row = statistics(analyse(tags, offsets, cal, shift=shift, cap=cap))
            if law not in ("F", "Fblocks"):
                for k in ["impossible", "contribution", "other", "actual_impossible", "actual_contribution"]:
                    del row[k]
            report[law + "_" + key] = row
    return dict(blocks={k: v.blocks for k, v in first.items()}, schedules=report)


if __name__ == "__main__":
    print(json.dumps(toy() if sys.argv[1] == "toy" else exact(sys.argv[1]),
                     allow_nan=False, indent=2))
