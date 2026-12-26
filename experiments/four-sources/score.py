"""Two views of four marked series. No role inputs to the partition test."""
from collections import Counter
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import median
import sys

DAY = ('sw090a', 'sw090b')
SETS = [[(a+i, b+i) for i in range(4)] for a, b in [(2092, 2377), (2173, 2460)]]
PAIRS = list(combinations(range(4), 2))
ALL = ['A'+''.join(x) for x in product('ABCD', repeat=3)
       if all(ord(v) <= ord(max(('A',)+x[:i]))+1 for i, v in enumerate(x))]
assert len(ALL) == 15


def read(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(DictReader(f))


@dataclass(frozen=True)
class Click:
    t: D
    raw: object

    def pulse(self, mode):
        if self.raw is None or (mode == 'low' and self.raw <= D('2.72')):
            return None
        if mode == 'decimal':
            return self.raw*120
        return (self.raw*120).to_integral_value(rounding=ROUND_HALF_UP)


def marks(row):
    t = D(row['TsTo'])
    for k in range(1, 1+int(row['nClicks'])):
        if k > 1:
            d = D(row.get(f'ICI{k-1}') or 0)
            if not d.is_finite() or d <= 0:
                break
            t += d
        x = D(row.get(f'IPI{k}') or 0)
        yield Click(t, x if x.is_finite() and x > 0 and x != 65535 else None)


def inputs(root):
    table = read(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                 '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    linked = read(root/'pairs.csv',
                  '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rows = {i: r for i, r in enumerate(table, 2) if r['Tag'] in DAY}
    times = {i: tuple(marks(r)) for i, r in rows.items()}
    links = []
    for r in linked:
        if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(DAY):
            pair = int(r['line']), int(r['other_line'])
            links.append(pair if r['tag'] == DAY[0] else pair[::-1])
    assert set(SETS[0]+SETS[1]) <= set(links)
    assert len(set(links)) == len(links)
    return rows, times, links


def collisions(rows, times, radius):
    bad = set()
    for tag in DAY:
        events = sorted((c.t, i, j) for i, g in times.items() if rows[i]['Tag'] == tag
                        for j, c in enumerate(g))
        for k, (t, i, j) in enumerate(events):
            n = k+1
            while n < len(events) and events[n][0]-t <= radius:
                _, u, v = events[n]
                if u != i:
                    bad.update([(i, j), (u, v)])
                n += 1
    return bad


def audit_indices(ids, times, bad):
    a, b = ids
    u, v = times[a], times[b]
    flags = set()
    for j in range(max(len(u), len(v))):
        if j >= min(len(u), len(v)):
            flags.add(j)
        elif abs((u[j].t-u[0].t)-(v[j].t-v[0].t)) > D('.001'):
            flags.add(j)
    shared = {i: [j+1 for j in range(len(times[i])) if (i, j) in bad] for i in ids}
    return flags, shared


def filt(ids, times, bad):
    flags, shared = audit_indices(ids, times, bad)
    remove = flags | {k-1 for seq in shared.values() for k in seq}
    return tuple(tuple(z for j, z in enumerate(times[i]) if j not in remove) for i in ids)


def pulse(seq, mode='ticks'):
    values = [v for c in seq if (v := c.pulse(mode)) is not None]
    return median(values) if len(values) >= 3 else None


def ms(x):
    return '-' if x is None else f'{x/120:.7f}'


def overlap(a, b):
    return bool(a and b and min(a[-1].t, b[-1].t) > max(a[0].t, b[0].t))


def partition(series, mode='ticks'):
    values = [[pulse(g, mode) for g in z] for z in series]
    full = all(x is not None for r in values for x in r)
    duration, far, close = set(), set(), set()
    diff = {}
    for i, j in PAIRS:
        if all(overlap(g, h) for g, h in zip(series[i], series[j])):
            duration.add((i, j))
        delta = [y-x if x is not None and y is not None else None
                 for x, y in zip(values[i], values[j])]
        diff[i, j] = delta
        if None in delta:
            continue
        if min(delta) > 12 or max(delta) < -12:
            far.add((i, j))
        if max(map(abs, delta)) <= 6:
            close.add((i, j))
    strong = []
    views = [[], []]
    weak = [[], [], []]
    best = {}
    for p in ALL:
        same = {(i, j) for i, j in PAIRS if p[i] == p[j]}
        other = set(PAIRS)-same
        if full and same <= close and other <= far:
            strong.append(p)
        for k, forbid in enumerate((far, duration, far | duration)):
            if not same & forbid:
                weak[k].append(p)
        for side in range(2):
            if all(d[side] is not None and (abs(d[side]) <= 6 if ij in same
                                            else abs(d[side]) > 12)
                   for ij, d in diff.items()):
                views[side].append(p)
        if full:
            err = max((abs(x) for ij in same for x in diff[ij]), default=D(0))
            for use_overlap in [False, True]:
                if use_overlap and duration & same:
                    continue
                key = use_overlap, len(set(p))
                if key not in best or best[key][0] > err:
                    best[key] = err, [p]
                elif best[key][0] == err:
                    best[key][1].append(p)
    return values, diff, duration, far, close, strong, views, weak, best


def edges(xs):
    return ','.join(f'{i+1}{j+1}' for i, j in sorted(xs)) or '-'


def report(name, series):
    v, diff, span, far, close, strong, singles, weak, best = partition(series, name)
    print(name, 'medians in ms', ' '.join('/'.join(map(ms, row)) for row in v))
    print('  overlap', edges(span), 'separate', edges(far), 'close', edges(close))
    print('  strong', strong, 'on each', singles)
    for test, choices in zip(('spacing', 'overlap', 'both'), weak):
        print(' ', test, ' '.join(choices))
    if best:
        for use in (False, True):
            print('  maximum spread minimized, enforce overlap', use,
                  ' '.join(f'{n}={ms(x)}:{",".join(w)}'
                           for (k, n), (x, w) in sorted(best.items()) if k == use))
    if name == 'ticks':
        for (i, j), d in diff.items():
            print('  change', i+1, j+1, *map(ms, d))


def controls(times, links):
    targets = {n for g in SETS for pair in g for n in pair}
    keep = [(i, j) for i, j in links if not {i, j} & targets]
    gaps = [abs(pulse(times[i])-pulse(times[j])) for i, j in keep
            if pulse(times[i]) is not None and pulse(times[j]) is not None]
    print('same-event links, nontarget, missing, <=.05, (.05,.10], >.10', len(links),
          len(keep), len(keep)-len(gaps), sum(g <= 6 for g in gaps),
          sum(6 < g <= 12 for g in gaps), sum(g > 12 for g in gaps))
    print('  abs difference min median max', *map(ms, (min(gaps), median(gaps), max(gaps))))


def run(root):
    rows, times, links = inputs(root)
    bad = collisions(rows, times, D('.001'))
    wide = collisions(rows, times, D('.010'))
    controls(times, links)
    for ix, pairs in enumerate(SETS, 1):
        print('quartet', ix)
        seq = [(times[i], times[j]) for i, j in pairs]
        for ids in pairs:
            flags, shared = audit_indices(ids, times, bad)
            print('  timing/missing', sorted(k+1 for k in flags), 'collisions', shared)
            for i in ids:
                g = times[i]
                vals = [c.pulse('ticks') for c in g if c.raw is not None]
                print('  line, n, good, min/median/max', i, len(g), len(vals),
                      *map(ms, (min(vals), pulse(g), max(vals))))
        for name in ('ticks', 'decimal', 'low'):
            report(name, seq)
        for label, screen in [('clean1', bad), ('clean10', wide)]:
            cleaned = [filt(ids, times, screen) for ids in pairs]
            print('retained', [len(z[0]) for z in cleaned])
            report(label, cleaned)
        omit = Counter()
        for k, pair in enumerate(seq):
            for j in range(max(map(len, pair))):
                changed = seq.copy()
                changed[k] = tuple(g[:j]+g[j+1:] for g in pair)
                _, _, span, far, _, strong, _, weak, _ = partition(changed)
                omit[edges(span), edges(far), tuple(strong), tuple(weak[2])] += 1
        print('leave one position out: overlap, far, strong, both, number of runs')
        for key, n in sorted(omit.items()):
            print(' ', *key, n)
        print('annotation check after scoring',
              [''.join(rows[i]['Whale'] for i in side) for side in zip(*pairs)])


if __name__ == '__main__':
    run(Path(sys.argv[1]))
