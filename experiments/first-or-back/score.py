"""Test the incremental value of a local number's history older than 7 s."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frame as f


@dataclass(frozen=True)
class Row:
    trial: f.Trial
    date: str
    c: f.Mark
    history: tuple
    lag: object
    kind: str
    rec_kind: str

    @property
    def x(self):
        return self.trial.x

    @property
    def key(self):
        return self.x.tag, self.x.slot, self.x.t

    @property
    def g(self):
        return Q(self.trial.gain(self.trial.y))

    @property
    def lo(self):
        return Q(self.trial.gain(self.trial.low))

    @property
    def ceiling(self):
        return min(Q(1, 2), 4-Q(self.trial.f.clock))


def classify(lag):
    return 'F' if lag is None else 'Bk' if lag >= 7 else 'R'


def reconstruct(source, raw, dates, spans):
    candidates, flow = f.extract(raw, spans)
    kept = f.first_only(candidates)
    marks = sorted(f.parse(raw), key=lambda x: (x.t, x.line))
    blocks = f.by(marks, lambda m: m.block)
    recordings = f.by(marks, lambda m: m.block[:2])
    rows = []
    for r in kept:
        if r.f.arm != 3:
            continue
        x = r.x
        def lag(group):
            last = next((m.t for m in reversed(group) if m.t < x.t and m.slot == x.slot), None)
            return None if last is None else x.t-last
        past = [m for m in blocks[x.block] if x.t-7 < m.t < x.t]
        c = [m for m in past if m.slot not in (1, x.slot)][-1]
        recent = tuple((m.t, m.slot) for m in past)
        gap = lag(blocks[x.block])
        assert r.f.fresh == (gap is None)
        rows.append(Row(r, dates[x.tag], c, recent, gap, classify(gap),
                        classify(lag(recordings[x.block[:2]]))))
    print(source, len(raw), flow, 'eligible, first, threes', len(candidates), len(kept), len(rows))
    assert len({r.key for r in rows}) == len(rows)
    return rows


def fmt(*args):
    return ' '.join(f'{float(a):+.6f}' for a in args)


def groups(rows):
    return {k: [r for r in rows if r.kind == k] for k in ('F', 'Bk', 'R')}


def summary(tag, rows):
    print(tag, 'N', len(rows), 'blocks', len(f.by(rows, lambda r: r.x.block)))
    arms = groups(rows)
    for k, g in list(arms.items()) + [('Bk+R', arms['Bk'] + arms['R'])]:
        if not g:
            print(' ', k, 0)
            continue
        print(' ', k, len(g), sum(r.trial.first for r in g), sum(r.trial.hit for r in g),
              sum(r.trial.y > r.trial.low for r in g), sum(r.trial.f.support > 0 for r in g),
              fmt(mean(r.g for r in g), mean(r.lo for r in g)))
    absent = arms['F']+arms['Bk']
    if absent:
        print('  pooled vs never / vs delay all absent', fmt(*advantages(absent)))


def advantages(rows):
    return (sum((r.g for r in rows if r.kind == 'F'), Q(0))/len(rows),
            -sum((r.g for r in rows if r.kind == 'Bk'), Q(0))/len(rows))


def mixed(rows):
    blocks = f.by((r for r in rows if r.kind != 'R'), lambda r: r.x.block)
    return [g for g in blocks.values() if len({r.kind for r in g}) == 2]


def detail(g):
    a = [r for r in g if r.kind == 'F']
    b = [r for r in g if r.kind == 'Bk']
    n = len(g)
    return (*advantages(g), mean(r.g for r in a)-mean(r.g for r in b),
            sum(r.lo for r in a)/n, -sum(r.lo for r in b)/n,
            sum(r.ceiling for r in a)/n, sum(r.ceiling for r in b)/n)


def average(vectors):
    return tuple(map(mean, zip(*vectors)))


def balanced(blocks, metric=detail):
    dates = f.by(blocks, lambda g: g[0].date)
    return average(average(metric(g) for g in gs) for gs in dates.values())


def report(label, rows, full=False):
    blocks = mixed(rows)
    dates = f.by(blocks, lambda g: g[0].date)
    print(label, 'mixed N / blocks / dates', sum(map(len, blocks)), len(blocks), len(dates),
          fmt(*balanced(blocks)) or "-")
    if full:
        for date, gs in sorted(dates.items()):
            print('  date', date, fmt(*balanced(gs)))
            for g in gs:
                a, b = [groups(g)[k] for k in ('F', 'Bk')]
                pairs = list(product(a, b))
                print('   ', g[0].x.block, len(a), len(b), 'pairs, same X, C, sequence',
                      len(pairs), sum(u.x.slot == v.x.slot for u, v in pairs),
                      sum(u.c.slot == v.c.slot for u, v in pairs),
                      sum([m[1] for m in u.history] == [m[1] for m in v.history]
                          for u, v in pairs), fmt(*detail(g)))
            if len(dates) > 1:
                print('  omit', date, fmt(*balanced([g for g in blocks if g[0].date != date])))
    return blocks


def sweep(rows, label):
    absent = [r for r in rows if r.kind != 'R']
    if not absent:
        return
    blocks = mixed(absent)
    lags = sorted({r.lag for r in absent if r.lag is not None})
    print(' lookback', label, 'distinct lags', len(lags))

    def relabel(g, edge):
        return [replace(r, kind='F' if r.lag is None or edge is None or r.lag > edge
                        else 'Bk') for r in g]

    pooled, fixed = [], []
    for h in [None] + lags:
        p = advantages(relabel(absent, h))
        b = balanced([relabel(g, h) for g in blocks], advantages)
        pooled.append(p)
        if b and (h is None or any(r.lag == h for g in blocks for r in g)):
            fixed.append(b)
        print(' ', 'h=7' if h is None else 'h>'+str(h), 'pooled', fmt(*p), 'fixed', fmt(*b))
    for name, scores in [('pooled', pooled), ('fixed', fixed)]:
        if scores:
            print(' ', name, 'both strictly positive', sum(min(v)>0 for v in scores),
                  'of', len(scores), 'ranges', *(fmt(min(z), max(z)) for z in zip(*scores)))


def rotations(blocks):
    if not blocks:
        return
    values = []
    for g in blocks:
        kinds = [r.kind for r in g]
        values.append([[replace(r, kind=kinds[(i+j) % len(g)]) for i, r in enumerate(g)]
                       for j in range(len(g))])
    obs = balanced(blocks, advantages)
    scores = Counter(balanced(shift, advantages) for shift in product(*values))
    ge = sum(n for (a, b), n in scores.items() if a >= obs[0] and b >= obs[1])
    print('  rotations, distinct, both >= observed', sum(scores.values()), len(scores), ge)


def screens(rows, links):
    def tags(z):
        return links[z.line]
    for group, events in groups(rows).items():
        print('  links N, X, C, common', group, len(events), sum(bool(tags(r.x)) for r in events),
              sum(bool(tags(r.c)) for r in events), sum(bool(tags(r.x) & tags(r.c)) for r in events))
    report('  no X, B, C links', [r for r in rows if not (tags(r.x) | tags(r.c) | tags(r.trial.f.b))])
    report('  no flags', [r for r in rows if not r.trial.shared and not r.trial.f.uncertain])


def view(label, rows, links=None):
    print('\n'+label)
    summary('cases', rows)
    blocks = report('full', rows, True)
    rotations(blocks)
    report('supported', [r for r in rows if r.trial.f.support])
    if links is not None:
        screens(rows, links)
    sweep(rows, label)


def cross(left, right):
    index = {r.key: r for r in right}
    same = [(r, index[r.key]) for r in left if r.key in index]
    print('\nS19A and S01 common / only left / only right', len(same),
          len(left)-len(same), len(right)-len(same))
    for title, pairs in [('matched', same), ('same recent', [(a, b) for a, b in same
                                                            if a.history == b.history])]:
        print(title, len(pairs), dict(Counter((a.kind, b.kind) for a, b in pairs)))
        for a, b in pairs:
            if a.kind != b.kind:
                print(' ', a.x.line, b.x.line, a.kind, b.kind, a.lag, b.lag, fmt(a.g, b.g))
        for who, subset in [('all', pairs), ('outside FORK', [(a, b) for a, b in pairs
                                                              if a.x.tag not in f.FORK])]:
            for swapped in [False, True]:
                sample = [replace(a, kind=b.kind) if swapped else a for a, b in subset]
                summary(who+(' S01 labels' if swapped else ' S19A labels'), sample)
                report('  refind mixed blocks', sample)
    print('History across Bout: class transitions', dict(Counter((r.kind, r.rec_kind) for r in left)))
    swapped = [replace(r, kind=r.rec_kind) for r in left]
    summary('same S19A frame, X history across Bout', swapped)
    report('  mixed', swapped)
    report('  outside FORK', [r for r in swapped if r.x.tag not in f.FORK])


def load_links(root):
    rows = f.read(root/'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
                  normalize=True)
    links = defaultdict(set)
    for m in rows:
        if m['table'] == 'S19A':
            links[int(m['line'])].add(m['other_tag'])
            links[int(m['other_line'])].add(m['tag'])
    return links


def run(root):
    sources, dates, spans = f.inputs(root)
    tables = []
    print('cases: N, next, return, truncated, supported, mean and low gain (s)')
    print('mixed: N, blocks, dates, vs never, vs short, F minus Bk, low vs never,')
    print('       high vs short, design ceilings vs never and vs short (s)')
    for name, raw in sources:
        links = load_links(root) if name == 'S19A' else None
        rr = reconstruct(name, raw, dates, spans)
        tables.append(rr)
        print('X line, date, block, class, last X lag, support, flag, p, Y, g, g low')
        for r in rr:
            if r.kind != 'R' or r.x.tag in f.FORK:
                z = r.trial
                print(r.x.line, r.date, r.x.block, r.kind, r.lag, z.f.support,
                      int(z.shared or z.f.uncertain), fmt(z.f.clock, z.y, r.g, r.lo))
        view(name+' outside FORK', [r for r in rr if r.x.tag not in f.FORK], links)
        view(name+' FORK', [r for r in rr if r.x.tag in f.FORK], links)
        view(name+' all', rr, links)
        view(name+' no March 2', [r for r in rr if r.date != '02-03-2015'], links)
        for date, group in sorted(f.by(rr, lambda r: r.date).items()):
            summary(name+' '+date, group)
    cross(*tables)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
