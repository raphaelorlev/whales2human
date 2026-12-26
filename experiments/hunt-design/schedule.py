"""Whole-tag schedules, shared recipient hunts and date statistics.

For speed, separate fixed opportunities from the many possible assignments.
An opportunity records an A slot, an A duration at that slot, a B slot and
the mask of qualifying B hunts in each B slot. No outcome is sampled here.
"""
from collections import defaultdict
from dataclasses import dataclass
from itertools import permutations

import numpy as np

from records import require

SIZE = 32768


def identity(template):
    return {tag: np.arange(len(r.start))[None, :] for tag, r in template.tags.items()}


def choices(start, length, free, u):
    """Row by row, deal longest movable run first. All starts consume space."""
    n = len(u)
    pos = np.arange(n)
    order = np.tile(np.arange(len(start)), (n, 1))
    room = np.diff(start)[free] - 480 + 1e-6
    unused = np.ones((n, len(free)), dtype=bool)
    for j, source in enumerate(free[np.argsort(-length[free], kind="stable")]):
        valid = unused & (length[source] <= room)
        slots = valid.sum(axis=1)
        require(np.all(slots > 0), "no room for current run")
        choice = (slots * u[:, j]).astype(int)
        selected = np.argmax(valid.cumsum(axis=1) > choice[:, None], axis=1)
        unused[pos, selected] = False
        order[pos, free[selected]] = source
    require(np.all(np.sort(order, axis=1) == np.arange(len(start))), "lost donor")
    require(np.all(length[order[:, :-1]] <= np.diff(start) - 480 + 1e-6), "bad clearance")
    return order


def scheduled(template, bank, n=SIZE):
    answer = {}
    for t, tag in enumerate(sorted(template.tags)):
        r = template.tags[tag]
        free = template.movable[tag]
        gen = np.random.default_rng([1229480, 0, bank, template.day, t])
        answer[tag] = choices(r.start, r.length, free, gen.random((n, len(free))))
    return answer


def allowed_runs(template, b, group, age):
    """B slot by B donor. The donor supplies the depth profile and end flag."""
    r = template.tags[b]
    sc = template.screen[group, b]
    k = age - 300
    slot = sc.clear[:, k] & (r.start >= sc.low)
    donor = template.sure[b] & r.alive[:, k]
    return (slot[:, None] & donor[None, :]
            & (r.start[:, None] + r.length[None, :] <= sc.high))


@dataclass
class Event:
    a: str
    slot: int
    source: int
    actual: np.ndarray
    other: np.ndarray


def opportunities(template, variant):
    """Separate lookups for each actual B hunt and band (0 M, 1 C)."""
    events = defaultdict(list)
    last_age = 2700 if variant == 1 else 3600
    change = {0: 0, 1: 0, 2: 1, 3: -1}[variant] * (60 if template.day == 0 else 2)
    for group, offsets in enumerate(template.groups):
        anchor = next(iter(offsets))
        shifted = {t: off + change * (t != anchor) for t, off in offsets.items()}
        for a, b in permutations(offsets, 2):
            ar, br = template.tags[a], template.tags[b]
            shift = shifted[a] - shifted[b]
            rule = template.screen[group, a]
            free = template.movable[a]
            for i in free:
                if ar.start[i] < rule.low:
                    continue
                limit = ar.start[i+1] - ar.start[i] - 480 + 1e-6
                for s in free:
                    if ar.length[s] > limit or not template.sure[a][s] or not ar.last[s] >= 100:
                        continue
                    stop = ar.start[i] + ar.length[s]
                    if not rule.quiet <= stop <= rule.high:
                        continue
                    t = stop + shift
                    d = np.searchsorted(br.start, t, side="right") - 1
                    if d < 0 or not br.complete[d]:
                        continue
                    age = int(np.floor(t - br.start[d]))
                    if not 300 <= age <= last_age:
                        continue
                    gap = abs((br.start[d] - ar.start[i]) - shift)
                    band = int(not 180 <= gap < 900)
                    same = allowed_runs(template, b, group, age)
                    actual = same[d].copy()
                    if not actual.any():
                        continue
                    for h, tags in enumerate(template.groups):
                        if b in tags and h != group:
                            same |= allowed_runs(template, b, h, age)
                    same[d] = False
                    events[b, d, band].append(Event(a, i, s, actual, same))
    return events


@dataclass
class Scores:
    possible: np.ndarray
    stops: np.ndarray
    hunts: np.ndarray
    means: np.ndarray


def score(template, events, order):
    """Intersect other hunts for all retained stops on each B hunt in its band."""
    nr = len(next(iter(order.values())))
    possible = np.zeros((nr, 2), int)
    stops, hunts = np.zeros_like(possible), np.zeros_like(possible)
    total = np.zeros((nr, 2), float)
    for (b, d, band), items in events.items():
        r = template.tags[b]
        placed = order[b]
        slot_ids = np.arange(len(r.start))
        common = np.ones_like(placed, bool)
        multiplicity = np.zeros(nr, int)
        for ev in items:
            use = (order[ev.a][:, ev.slot] == ev.source) & ev.actual[placed[:, d]]
            rows = np.flatnonzero(use)
            possible[rows, band] += 1
            ok = ev.other[slot_ids, placed[rows]]
            present = ok.any(axis=1)
            supported = rows[present]
            common[supported] &= ok[present]
            multiplicity[supported] += 1
        count = common.sum(axis=1)
        rows = np.flatnonzero((multiplicity > 0) & (count > 0))
        require(not common[rows, d].any(), "self comparison")
        lengths = r.length[placed[rows]]
        others = (common[rows] * lengths).sum(axis=1) / count[rows]
        diff = (lengths[:, d] - others) / 60
        total[rows, band] += diff * multiplicity[rows]
        stops[rows, band] += multiplicity[rows]
        hunts[rows, band] += 1
    val = np.full_like(total, np.nan)
    np.divide(total, stops, out=val, where=stops > 0)
    return Scores(possible, stops, hunts, val)
