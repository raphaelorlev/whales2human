"""Post hoc arithmetic and counterexamples, as specified in extra.md."""
from dataclasses import replace
from fractions import Fraction as Q
from itertools import pairwise, product
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import frame as f
import score as s


def verify(rows, alt):
    index = {z.x.line: z for z in alt}
    assert len(index) == len(alt) == len(rows)
    for r in rows:
        z = index.pop(r.x.line)
        a = r.trial
        assert (r.key, a.f.b.line, r.c.line, r.history, r.lag, r.kind, a.f.support,
                a.f.clock, a.y, a.low, a.hit, a.first, a.shared or a.f.uncertain,
                r.g, r.lo) == (
                    (z.x.tag, z.x.slot, z.x.t), z.b.line, z.c.line, z.history,
                    z.lag, z.cls, z.support, z.p, z.y, z.lo, z.returned, z.win,
                    z.flag, z.gain(z.y), z.gain(z.lo))
    print('identical anchors, histories, classes, predictions, outcomes and flags', len(rows))


def main_blocks(rows):
    return s.mixed([r for r in rows if r.x.tag not in f.FORK])


def own_age(title, blocks):
    rows = [r for g in blocks for r in g]
    active = [r for r in rows if r.trial.f.clock < 4]
    lower = max((r.trial.f.age for r in active if r.kind == 'F'), default=float('-inf'))
    upper = min((r.trial.f.age for r in active if r.kind == 'Bk'), default=float('inf'))
    print(title, 'N, uncapped', len(rows), len(active), 'exact k lower-exclusive upper-inclusive',
          (str(lower), str(upper)) if lower < upper else 'none')
    def age_rule(g):
        return s.advantages([replace(r, kind='F' if r.trial.f.age < 4 else 'Bk') for r in g])
    diff = [r.x.line for r in active if (r.trial.f.age < 4) != (r.kind == 'F')]
    print('  predictions changed at k=4', len(diff), diff)
    print('  F-only vs controls', s.fmt(*s.balanced(blocks, s.advantages)),
          'age-only vs controls', s.fmt(*s.balanced(blocks, age_rule)))


def joint(rows):
    for allow in (True, False):
        subset = [r for r in rows if allow or not (r.trial.shared or r.trial.f.uncertain)]
        hits = []
        for g in s.mixed(subset):
            arms = s.groups(g)
            for u, v in product(arms['F'], arms['Bk']):
                def key(r):
                    return r.x.slot, r.c.slot, tuple(z[1] for z in r.history)
                if key(u) == key(v):
                    hits.append((u.x.line, v.x.line, key(u), s.fmt(u.g, v.g)))
        print('same X, C and slot history', 'all' if allow else 'without flags', hits)


def envelope(title, blocks):
    # Exact advantages over no correction and the short rule.
    points = {Q(0), Q(4)}
    for g in blocks:
        for r in g:
            a = r.trial
            p, y = Q(a.f.clock), Q(a.y)
            points.update((4-p, max(Q(0), y-p)))

    def values(d):
        def block_scores(g):
            def gain(r):
                a = r.trial
                p, y = Q(a.f.clock), Q(a.y)
                return abs(y-p)-abs(y-min(4, p+d))
            return (sum((gain(r) for r in g if r.kind == 'F'), Q(0))/len(g),
                    -sum((gain(r) for r in g if r.kind == 'Bk'), Q(0))/len(g))
        return s.balanced(blocks, block_scores)

    assert values(Q(1, 2)) == s.balanced(blocks, s.advantages)
    candidates = set(points)
    for left, right in pairwise(sorted(points)):
        a, b = values(left)
        c, d = values(right)
        assert values((left+right)/2) == ((a+c)/2, (b+d)/2)
        if (a-b)*(c-d) < 0:
            cut = left+(right-left)*(a-b)/(a-b-c+d)
            x, y = values(cut)
            assert x == y
            candidates.add(cut)
    scores = {d: values(d) for d in sorted(candidates)}
    short = [v[1] for v in scores.values()]
    best = max(min(v) for v in scores.values())
    print(title, 'vs short min/max, best smaller advantage, first maximizing d',
          s.fmt(min(short), max(short), best,
                min(d for d, v in scores.items() if min(v) == best)))
    for d, (x, y) in scores.items():
        print('  d, vs never, vs short', s.fmt(d, x, y))


def credits(raw, rows, target):
    r, = [z for z in rows if z.key == target]
    x = r.x
    later = sorted((m for m in f.parse(raw)
                    if m.block == x.block and m.slot == 1 and m.t > x.t),
                   key=lambda m: (m.t, m.line))
    b = later[0]
    assert b.t-x.t == r.trial.y
    clashes = [(i, j) for i, u in enumerate(x.clicks) for j, v in enumerate(b.clicks)
               if abs(u-v) <= f.D('.001')]
    print('X, B', x.line, b.line, 'clashes', len(clashes))
    for i, j in clashes:
        print('  X and B click indices, signed B-X us, IPI in ms', i+1, j+1,
              (b.clicks[j]-x.clicks[i])*1000000,
              raw[x.line-2].get(f'IPI{i+1}', '-'), raw[b.line-2].get(f'IPI{j+1}', '-'))
    for assignment in product('XB', repeat=len(clashes)):
        drop_x = {i for (i, j), keep in zip(clashes, assignment) if keep == 'B'}
        drop_b = {j for (i, j), keep in zip(clashes, assignment) if keep == 'X'}
        if 0 in drop_x or len(drop_b) == len(b.clicks):
            print('  ineligible', assignment)
            continue
        retained = [v for j, v in enumerate(b.clicks) if j not in drop_b]
        wait = min(f.H, min(retained+[m.t for m in later[1:]])-x.t)
        revised = [replace(z, trial=replace(z.trial, y=wait)) if z == r else z for z in rows]
        print(' ', ''.join(assignment), 'Y, g, vs never, vs short',
              s.fmt(wait, r.trial.gain(wait), *s.balanced(main_blocks(revised), s.advantages)))
    p = r.trial.f.clock
    print('  wait to break even under half-second shift, increase required',
          s.fmt((p+min(4, p+f.HALF))/2, (p+min(4, p+f.HALF))/2-r.trial.y))


def decompose(a, b, raw_a, raw_b, spans):
    index = {z.key: z for z in b}
    for u in a:
        if u.x.line not in (823, 829, 861, 922, 931):
            continue
        v = index[u.key]
        print('same recent history', u.history == v.history)
        for r, source in ((u, raw_a), (v, raw_b)):
            past = sorted((m for m in f.parse(source)
                           if m.block == r.x.block and m.t < r.x.t),
                          key=lambda m: (m.t, m.line))
            prior = [m for m in past if m.slot == r.x.slot]
            starts = [m for m in past if m.slot == 1 and m.t >= spans[m.tag][0]][-6:]
            support = [(z.line, w.line) for z, w in pairwise(starts)
                       if w.t-z.t > r.trial.f.age]
            assert len(support) == r.trial.f.support
            print(' ', r.x.line, r.kind, 'earlier X', prior[-1].line if prior else '-',
                  'lag', r.lag, 'B intervals used', support, 'age p Y g',
                  s.fmt(r.trial.f.age, r.trial.f.clock, r.trial.y, r.g))
        # Error against the S19A wait including the F-only delay decision.
        def loss(clock, decision):
            p = clock.trial.f.clock
            if decision.kind == 'F':
                p = min(4, p+f.HALF)
            return abs(u.trial.y-p)
        print('  error original, swap decision, clock, both',
              s.fmt(loss(u, u), loss(u, v), loss(v, u), loss(v, v)))


def singletons(raw, dates, spans):
    # Keep original locators through deletion. All other operations use
    # the independent reconstruct function on the reduced input.
    assert raw[866-2]['nClicks'] == '1'
    for name, omitted in [('none', set()), ('866', {866}),
                          ('all', {i for i, r in enumerate(raw, 2) if int(r['nClicks']) == 1})]:
        lines = [i for i in range(2, len(raw)+2) if i not in omitted]
        source = [raw[i-2] for i in lines]
        trials, n, k = check.recover(source, spans)
        subset = [r for r in trials if r.x.tag not in f.FORK]
        case = [(r.cls, float(r.lag) if r.lag is not None else None)
                for r in trials if lines[r.x.line-2] == 869]
        print('omit', name, 'removed, eligible, retained, three, original 869',
              len(omitted), n, k, len(trials), case)
        blocks = check.mixed(subset, dates)
        print('  original lines in mixed blocks',
              [[lines[r.x.line-2] for r in g] for gs in blocks.values() for g in gs])
        check.stats('  outside FORK', subset, dates)


def run(root):
    sources, dates, spans = f.inputs(root)
    a, b, days, bounds = check.inputs(root)
    assert dates == days and spans == bounds
    tables = []
    for (name, raw), other in zip(sources, (a, b), strict=True):
        rows = s.reconstruct(name, raw, dates, spans)
        tables.append(rows)
        alt, _, _ = check.recover(other, bounds)
        verify(rows, alt)
        outside = [r for r in rows if r.x.tag not in f.FORK and r.kind != 'R']
        fork = [r for r in rows if r.x.tag in f.FORK and r.kind != 'R']
        main = main_blocks(rows)
        own_age('outside FORK, mixed', main)
        own_age('outside FORK, pooled', [outside])
        own_age('FORK, mixed', s.mixed(fork))
        own_age('FORK, pooled', [fork])
        joint(rows)
        for g in main:
            envelope('block '+str(g[0].x.block), [g])
        envelope('outside FORK, mixed', main)
        envelope('FORK, mixed', s.mixed(fork))
        envelope('FORK, pooled', [fork])
        first = [r for r in fork if r.kind == 'F']
        for r in first:
            if r.trial.low < r.trial.y:
                print('truncated first, line, Y low Y, g low g',
                      r.x.line, s.fmt(r.trial.low, r.trial.y, r.lo, r.g))
        print('FORK first mean gain bounds', s.fmt(mean(r.lo for r in first),
                                                  mean(r.g for r in first)))
    left, right = tables
    target, = [r.key for r in left if r.x.line == 931]
    credits(a, left, target)
    credits(b, right, target)
    decompose(left, right, a, b, spans)
    singletons(b, dates, spans)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
