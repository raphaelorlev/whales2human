"""Independent reconstruction on rational seconds, adapting the reader from T-3222."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import mean, median
import sys
from typing import NamedTuple

FORK = {'sw078a', 'sw085a', 'sw090b'}


def read(path, digest, lf=False):
    data = path.read_bytes()
    if lf:
        data = data.replace(b'\r\n', b'\n')
    if sha256(data).hexdigest() != digest:
        raise ValueError(path.name)
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(DictReader(f))


def inputs(root):
    maor = read(root / 'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    ceti = read(root / 'S01/sperm-whale-dialogues.csv',
                '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    catalog = read(root / 'S01/DominicaCodas.csv',
                   '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    attachment = read(Path('experiments/behaviour-labels/deployments.csv'),
                      'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee', True)
    dates = {r['codaNUM2018'].removesuffix('.0'): r['Date'].replace('/', '-') for r in catalog}
    votes = defaultdict(Counter)
    for r in maor:
        d = dates.get(r['codaNUM2018'].removesuffix('.0'))
        if d:
            votes[r['Tag']][d] += 1
    days = {tag: v.most_common(1)[0][0] for tag, v in votes.items()}
    bounds = {r['tag']: (F(r['on_whale_s']), F(r['off_whale_s'])) for r in attachment}
    spans = {tag: bounds['sw'+d[-2:]+'_'+tag[2:]] for tag, d in days.items()}
    return maor, ceti, days, spans


class Mark(NamedTuple):
    t: F
    line: int
    slot: int
    key: tuple
    blank: bool
    clicks: tuple

    @property
    def tag(self):
        return self.key[0]


def parse(rows):
    for line, r in enumerate(rows, 2):
        rec = r['REC']
        key = (r.get('Tag', rec[:6]), rec, int(r.get('Bout', -1)))
        times = [F(r['TsTo'])]
        for i in range(1, int(r['nClicks'])):
            delta = F(r.get('ICI'+str(i)) or 0)
            if delta <= 0:
                break
            times.append(times[-1]+delta)
        yield Mark(times[0], line, int(r['Whale']), key, r.get('Focal') == '', tuple(times))


def group(rows, key):
    out = defaultdict(list)
    for row in rows:
        out[key(row)].append(row)
    return out


class Trial(NamedTuple):
    x: Mark
    b: Mark
    c: Mark
    history: tuple
    lag: object
    support: int
    p: F
    y: F
    lo: F
    returned: bool
    win: bool
    flag: bool

    @property
    def cls(self):
        return 'F' if self.lag is None else 'Bk' if self.lag >= 7 else 'R'

    def gain(self, y):
        return abs(y-self.p)-abs(y-min(4, self.p+F(1, 2)))


def recover(source, spans):
    marks = sorted(parse(source))
    multiples = Counter((m.tag, m.t) for m in marks)
    pool, eligible, kept = [], 0, set()
    for key, seq in group(marks, lambda z: z.key).items():
        times = Counter(m.t for m in seq)
        on, off = spans[key[0]]
        for i, x in enumerate(seq):
            t = x.t
            if x.slot == 1 or multiples[x.tag, t] > 1 or t-7 < on or t+4 >= off:
                continue
            past = seq[:i]
            recent = [m for m in past if t-7 < m.t < t]
            other = {}
            for m in reversed(recent):
                if m.slot != x.slot:
                    other.setdefault(m.slot, m)
            if 1 not in other or len(other) > 2 or any(times[m.t] > 1 for m in other.values()):
                continue
            eligible += 1
            b = other.pop(1)
            if b.line in kept:
                continue
            kept.add(b.line)
            if not other:
                continue
            c, = other.values()
            hist = tuple((m.t, m.slot) for m in recent)
            lag = next((t-m.t for m in reversed(past) if m.slot == x.slot), None)
            prior = [m.t for m in past if m.slot == 1 and m.t >= on]
            age = t-b.t
            gaps = [v-u for u, v in pairwise(prior[-6:]) if v-u > age]
            p = min(F(4), median(gaps)-age) if gaps else F(2)
            after = [m for m in seq[i+1:] if m.t <= t+4]
            target = next((m for m in after if m.slot == 1), None)
            win = bool(target and after[0] == target and times[target.t] == 1)
            y = target.t-t if target else F(4)
            blank = x.blank or any(m.blank for m in recent)
            clash = any(abs(u-v) <= F(1, 1000) for m in (b, target) if m
                        for u in m.clicks for v in x.clicks)
            pool.append(Trial(x, b, c, hist, lag, len(gaps), p, y, min(y, seq[-1].t-t),
                              bool(target), win, blank or clash))
    return sorted(pool), eligible, len(kept)


def effects(rows, assign):
    # Gains against never delaying and against always delaying.
    n = len(rows)
    f = [r for r in rows if assign(r)]
    b = [r for r in rows if not assign(r)]
    gains = [sum((r.gain(r.y) for r in f), F(0))/n, -sum((r.gain(r.y) for r in b), F(0))/n]
    low = [sum((r.gain(r.lo) for r in f), F(0))/n, gains[1]]
    top = [sum((min(4-r.p, F(1, 2)) for r in g), F(0))/n for g in [f, b]]
    return (*gains, *low, *top)


def mixed(rows, days):
    strata = group([r for r in rows if r.cls != 'R'], lambda r: r.x.key)
    return group([v for v in strata.values() if len({r.cls for r in v}) == 2],
                 lambda g: days[g[0].x.tag])


def combine(vectors):
    return tuple(mean(v) for v in zip(*vectors))


def balanced(strata, fn):
    return combine(combine(fn(g) for g in groups) for groups in strata.values())


def fresh(r):
    return r.cls == 'F'


def fmt(scores):
    return ' '.join(f'{float(v):+.7f}' for v in scores) or '-'


def stats(title, rows, days):
    strata = mixed(rows, days)
    print(title, 'F Bk R, mixed days/blocks, advantage vs never/always, lower, ceilings')
    print(*(sum(r.cls == k for r in rows) for k in ['F', 'Bk', 'R']), len(strata),
          sum(map(len, strata.values())), fmt(balanced(strata, lambda g: effects(g, fresh))))
    if strata:
        difference = balanced(strata, lambda g: [mean(r.gain(r.y) for r in g if fresh(r))
                                              -mean(r.gain(r.y) for r in g if not fresh(r))])
        print('  mixed mean F minus Bk', fmt(difference))


def horizons(rows, days):
    blocks = mixed(rows, days)
    labels = [r for r in rows if r.cls != 'R']
    for name, cases in [('pooled', labels),
                        ('paired', [r for v in blocks.values() for g in v for r in g])]:
        if not cases:
            continue
        cuts = [F(7)] + sorted({r.lag for r in cases if r.lag is not None})
        curve = []
        for i, h in enumerate(cuts):
            def selected(r):
                return r.lag is None or not i or r.lag > h
            pair = effects(cases, selected) if name == 'pooled' else balanced(
                blocks, lambda g: effects(g, selected))
            curve.append(pair[:2])
        print(name, 'states, both positive, min/max vs never, min/max vs always',
              len(curve), sum(min(p) > 0 for p in curve),
              fmt(v for col in zip(*curve) for v in (min(col), max(col))))


def inspect(rows, days):
    for label in ['F', 'Bk', 'R', 'Bk+R']:
        subset = [r for r in rows if r.cls in label.split('+')]
        if subset:
            print(' ', label, 'N, next, return, truncated, supported, mean gain',
                  len(subset), sum(r.win for r in subset), sum(r.returned for r in subset),
                  sum(r.lo < r.y for r in subset), sum(bool(r.support) for r in subset),
                  fmt([mean(r.gain(r.y) for r in subset)]))
    eligible = [r for r in rows if r.cls != 'R']
    if eligible:
        print(' pooled', fmt(effects(eligible, fresh)))
    blocks = mixed(rows, days)
    for day, groups in sorted(blocks.items()):
        print(day, 'F and Bk lines', [([r.x.line for r in g if fresh(r)],
                                      [r.x.line for r in g if not fresh(r)]) for g in groups],
              fmt(combine(effects(g, fresh) for g in groups)))
    for k, fn in [('same X', lambda r: r.x.slot), ('same C', lambda r: r.c.slot),
                  ('history', lambda r: tuple(s for _, s in r.history))]:
        pairs = [v for v in group(eligible, lambda r: (r.x.key, fn(r))).values()
                 if len({r.cls for r in v}) == 2]
        print(' ', k, 'strata, F, Bk', len(pairs), sum(fresh(r) for g in pairs for r in g),
              sum(not fresh(r) for g in pairs for r in g))
    horizons(rows, days)


def rotations(rows, days):
    groups = mixed(rows, days)
    case_lists = [g for day in groups.values() for g in day]
    if not case_lists:
        return
    weights = [F(1, len(day)*len(groups)) for day in groups.values() for _ in day]
    base = balanced(groups, lambda g: effects(g, fresh))[:2]
    states = Counter({(F(0), F(0)): 1})
    for g, w in zip(case_lists, weights):
        steps = []
        for d in range(len(g)):
            shifted = {z.x.line for j,z in enumerate(g) if fresh(g[j-d])}
            a,b = effects(g, lambda r: r.x.line in shifted)[:2]
            steps.append((a*w,b*w))
        out = Counter()
        for (u,v), n in states.items():
            for a,b in steps:
                out[u+a,v+b] += n
        states = out
    print(' shifts, distinct, at least as good', sum(states.values()), len(states),
          sum(n for (u,v), n in states.items() if u >= base[0] and v >= base[1]))


def compare(aa, bb, maor, days):
    def match(r):
        return r.x.tag, r.x.slot, r.x.t
    other = group(bb, match)
    pairs = [(r, other[match(r)][0]) for r in aa if len(other[match(r)]) == 1]
    assert len(pairs) == len({match(r) for r, z in pairs})
    print('matched all/equal history, changes all/equal history', len(pairs),
          sum(r.history == z.history for r,z in pairs),
          sum(r.cls != z.cls for r,z in pairs),
          sum(r.cls != z.cls and r.history == z.history for r,z in pairs))
    print('changed paired lines S19A, S01, from, to, same history',
          [(r.x.line, z.x.line, r.cls, z.cls, r.history == z.history)
           for r,z in pairs if r.cls != z.cls])
    rec = group(sorted(parse(maor)), lambda m: m.key[:2])
    wide = [r._replace(lag=next((r.x.t-z.t for z in reversed(rec[r.x.key[:2]])
                                if z.t < r.x.t and z.slot == r.x.slot), None)) for r in aa]
    print('REC-only changed S19A lines', [r.x.line for r,z in zip(aa, wide) if r.cls != z.cls])
    for name, selected in [('paired', [r for r,z in pairs]),
                           ('swap X history only', [r._replace(lag=z.lag) for r,z in pairs]),
                           ('REC only', wide)]:
        stats(name, selected, days)
        stats(name+' non-FORK', [r for r in selected if r.x.tag not in FORK], days)


def links(root, rows, days):
    edges = read(root / 'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    mapped = defaultdict(set)
    for edge in edges:
        if edge['table'] == 'S19A':
            mapped[int(edge['line'])].add(edge['other_tag'])
            mapped[int(edge['other_line'])].add(edge['tag'])
    for label in ['F','Bk','R']:
        v = [r for r in rows if r.cls == label]
        print('links N X C same', label, len(v), sum(bool(mapped[r.x.line]) for r in v),
              sum(bool(mapped[r.c.line]) for r in v),
              sum(bool(mapped[r.x.line] & mapped[r.c.line]) for r in v))
    clean = [r for r in rows if not any(mapped[m.line] for m in (r.x,r.b,r.c))]
    stats('unlinked all tags', clean, days)
    stats('unlinked non-FORK', [r for r in clean if r.x.tag not in FORK], days)


def run(root):
    a,b,days,spans = inputs(root)
    aa,n,m = recover(a, spans)
    bb,u,v = recover(b, spans)
    for name,rows,n,m in [('S19A',aa,n,m), ('S01',bb,u,v)]:
        print(name, 'eligible, retained, three slots', n, m, len(rows))
        for title,subset in [('non-FORK',[r for r in rows if r.x.tag not in FORK]),
                             ('FORK',[r for r in rows if r.x.tag in FORK]),
                             ('all',rows),
                             ('no 2 March',[r for r in rows if days[r.x.tag] != '02-03-2015'])]:
            stats(title, subset, days)
            inspect(subset, days)
            rotations(subset, days)
            stats('supported', [r for r in subset if r.support], days)
            if name == 'S19A':
                stats('unflagged', [r for r in subset if not r.flag], days)
    compare(aa, bb, a, days)
    links(root, aa, days)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
