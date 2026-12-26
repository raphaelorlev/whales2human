"""Reused from T-3222 score.py (f9abf53, @weals-theater). No change to selection."""
from collections import Counter, defaultdict, deque
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import median
import sys

FORK = {'sw078a', 'sw085a', 'sw090b'}
PAIR = FORK - {'sw090b'}
HALF = D('.5')
H = D(4)


def read(path, ref, normalize=False):
    raw = path.read_bytes()
    if normalize:
        raw = raw.replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != ref:
        raise ValueError(f'Unexpected version of {path.name}')
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(DictReader(f))


def inputs(root):
    table = read(root / 'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                 '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    other = read(root / 'S01/sperm-whale-dialogues.csv',
                 '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    cat = read(root / 'S01/DominicaCodas.csv',
               '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    wear = read(Path('experiments/behaviour-labels/deployments.csv'),
                'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee', True)
    by_id = {r['codaNUM2018'].removesuffix('.0'): r['Date'].replace('/', '-') for r in cat}
    votes = defaultdict(Counter)
    owner = {}
    for r in table:
        tag = r['Tag']
        date = by_id.get(r['codaNUM2018'].removesuffix('.0'))
        if date:
            votes[tag][date] += 1
        if r['Whale'] == '1':
            assert D(r['Focal']) == 1
            assert owner.setdefault(tag, r['IDN']) == r['IDN']
    assert FORK == {tag for tag, code in owner.items() if int(code) == 5151}
    day = {k: v.most_common(1)[0][0] for k, v in votes.items()}
    span = {r['tag']: (D(r['on_whale_s']), D(r['off_whale_s'])) for r in wear}
    limits = {tag: span['sw' + date[-2:] + '_' + tag[2:]] for tag, date in day.items()}
    return [('S19A', table), ('S01', other)], day, limits


@dataclass(frozen=True)
class Mark:
    line: int
    block: tuple
    t: D
    slot: int
    unknown: bool
    clicks: tuple

    @property
    def tag(self):
        return self.block[0]


def parse(rows):
    for line, r in enumerate(rows, 2):
        t = D(r['TsTo'])
        clicks = [t]
        for i in range(1, int(r['nClicks'])):
            gap = D(r.get(f'ICI{i}') or 0)
            if gap <= 0:
                break
            clicks.append(clicks[-1] + gap)
        rec = r['REC']
        key = (r.get('Tag', rec[:6]), rec, int(r.get('Bout', -1)))
        yield Mark(line, key, t, int(r['Whale']), r.get('Focal') == '', tuple(clicks))


@dataclass(frozen=True)
class Forecast:
    b: Mark
    arm: int
    fresh: bool
    count: int
    age: D
    support: int
    clock: D
    latest: D
    uncertain: bool


def issue(x, recent, starts, seen, on, off, ties):
    """Only the start and number of X enter the clock and roster."""
    if x.slot == 1:
        return 'B'
    if ties:
        return 'tie'
    if x.t-7 < on or x.t+H >= off:
        return 'bounds'
    other = {r.slot: r for r in recent if r.slot != x.slot}
    if 1 not in other:
        return 'no B'
    if len(other) > 2:
        return 'crowd'
    times = Counter(r.t for r in recent)
    if any(times[z.t] > 1 for z in other.values()):
        return 'tied prior'
    b = other[1]
    age = x.t-b.t
    assert starts[-1] == b.t
    left = [v-u-age for u, v in pairwise(starts) if v-u > age]
    return Forecast(b, 1+len(other), x.slot not in seen,
                    sum(r.slot != 1 for r in recent), age, len(left),
                    min(H, median(left)) if left else D(2),
                    min(H, left[-1]) if left else D(2),
                    x.unknown or any(r.unknown for r in recent))


@dataclass(frozen=True)
class Trial:
    x: Mark
    f: Forecast
    y: D
    low: D
    hit: bool
    first: bool
    shared: bool

    def gain(self, y):
        p = self.f.clock
        return abs(y-p) - abs(y-min(H, p+HALF))


def close(x, z):
    return any(abs(a-b) <= D('.001') for a in x.clicks for b in z.clicks)


def label(x, f, after, end):
    events = [z for z in after if z.t <= x.t+H]
    b = next((r for r in events if r.slot == 1), None)
    y = b.t-x.t if b else H
    low = y if b else min(H, end-x.t)
    first = b is not None and sum(r.t <= b.t for r in events) == 1
    shared = close(x, f.b) or (b is not None and close(x, b))
    return Trial(x, f, y, low, b is not None, first, shared)


def by(trials, key):
    groups = defaultdict(list)
    for r in trials:
        groups[key(r)].append(r)
    return groups


def extract(raw, limits):
    blocks = by(parse(raw), lambda r: r.block)
    counts = Counter((r.tag, r.t) for g in blocks.values() for r in g)
    flow, out = Counter(), []
    for key, group in blocks.items():
        on, off = limits[key[0]]
        group.sort(key=lambda r: (r.t, r.line))
        recent, seen, starts = deque(), set(), deque(maxlen=6)
        for i, x in enumerate(group):
            while recent and recent[0].t <= x.t-7:
                recent.popleft()
            f = issue(x, recent, starts, seen, on, off, counts[x.tag, x.t] > 1)
            if isinstance(f, str):
                flow[f] += 1
            else:
                # Rebuild each issued forecast on a truncated block.
                past = group[:i]
                prev = [z for z in past if x.t-7 < z.t < x.t]
                times = [z.t for z in past if z.slot == 1 and on <= z.t][-6:]
                assert f == issue(x, prev, times, {z.slot for z in past}, on, off, False)
                out.append(label(x, f, group[i+1:], group[-1].t))
            seen.add(x.slot)
            recent.append(x)
            if x.slot == 1 and x.t >= on:
                starts.append(x.t)
    assert len(raw) == sum(flow.values()) + len(out)
    return out, dict(flow)


def intervals(trials):
    return by(trials, lambda r: r.f.b.line)


def first_only(trials):
    return [g[0] for g in intervals(trials).values()]
