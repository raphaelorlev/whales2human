"""Exploratory replay of paired-range-plan.md on pinned flat inputs."""
from collections import Counter
from itertools import product
from math import ceil, fsum
from pathlib import Path
import runpy
import sys
from typing import NamedTuple

import numpy as np

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D = ctx['q'], ctx['D']
MODELS = 'baseline primary always opposite expansion rotated recent pre_base pre_primary'.split()


class Case(NamedTuple):
    tag: str
    mark: object
    t: int
    flag: bool
    history: tuple


def complete(data, k):
    return 49 <= k < len(data) and np.isfinite(data[k-49:k+1]).all()


def span(data, k, means=False, endpoint=False):
    if endpoint:
        return abs(ctx['window'](data, k, means))
    blocks = data[k-49:k+1].reshape(5, 10)
    return float(np.ptp((np.mean if means else np.median)(blocks, axis=1)))


def freeze(tag, pairs, data, dt=0, spacing=50, **method):
    kept, losses = [], Counter()
    for a, b in sorted(pairs, key=lambda p: (ctx['tick'](p[1]), p[1].line)):
        t = ctx['tick'](b)+dt
        j = ceil(10*b.start)-1
        ends = j-50, j, t
        flags = tuple(m.gaps[3] > m.gaps[2] for m in (a, b))
        print('link B A_line B_line A_start A_end B_start B_end j t flags',
              tag, a.line, b.line, a.start, a.end, b.start, b.end, j, t, *flags)
        missing = [name for name, k in zip(('w', 'x', 'recent', 'future'), (*ends, t+50))
                   if not complete(data, k)]
        if flags[0] != flags[1]:
            reason = 'disagree'
        elif missing:
            reason = 'missing_' + '_'.join(missing)
        elif kept and t-kept[-1].t < spacing:
            reason = 'spacing'
        else:
            h = tuple(span(data, k, **method) for k in ends)
            assert h == tuple(span(data[:t+1], k, **method) for k in ends)
            kept.append(Case(tag, b, t, flags[1], h))
            continue
        losses[reason] += 1
        print('excluded', tag, b.line, reason)
    print('B linked exclusions kept stretched', tag, len(pairs), dict(losses),
          len(kept), sum(c.flag for c in kept))
    return kept


def forecasts(c, rotated, factor):
    w, x, recent = c.history
    return np.array([x, factor*x if c.flag else x, factor*x, x if c.flag else factor*x,
                     1.25*x if c.flag else x, factor*x if rotated else x, recent,
                     w, factor*w if c.flag else w])


def errors(pred, y, x):
    return np.abs(pred - np.array([y]*7+[x]*2))


def gain(e):
    return e[0]-e[1]


def plant(pred):
    bound = abs(pred[0]-pred[1])
    for target, expected in zip(pred, (-bound, bound)):
        assert gain(errors(pred, target, pred[0])) == expected
    return bound


def later(marks, t):
    return [(m.line, str(m.start), m.role) for m in marks if t < 10*m.start <= t+50]


def score(groups, data, calls, factor=.75, **method):
    frozen = [(c, group[i-1].flag, forecasts(c, group[i-1].flag, factor))
              for group in groups for i, c in enumerate(group)]
    bounds = [plant(p) for _, _, p in frozen]
    print('planted both passed N sum_bound', len(bounds), fsum(bounds), flush=True)
    print('case B B_line t flag rotated w x recent y endpoint',
          *('pred_'+n for n in MODELS), *('err_'+n for n in MODELS), 'gain pre_gain later')
    rows = {}
    extra = 0
    for (c, rotated, p), bound in zip(frozen, bounds):
        B = data[c.tag]
        y = span(B, c.t+50, **method)
        end = abs(ctx['window'](B, c.t+50, method.get('means', False)))
        extra += y-end > 1e-10
        e = errors(p, y, c.history[1])
        assert abs(gain(e)) <= bound+1e-12
        rows[c.mark.line] = (c, e)
        print('case', c.tag, c.mark.line, c.t, c.flag, rotated, *c.history, y, end,
              *p, *e, gain(e), e[-2]-e[-1], later(calls[c.tag], c.t))
    print('future above endpoint', extra, 'of', len(rows))
    return rows


def dates(rows):
    return {d: [r for r in rows if r[0].tag[:3] == d] for d in sorted(
        {c.tag[:3] for c, _ in rows})}


def average(rows, equal_dates=True):
    if not rows:
        return np.full(len(MODELS), np.nan)
    if equal_dates:
        return np.mean([average(group, False) for group in dates(rows).values()], axis=0)
    return np.mean([e for _, e in rows], axis=0)


def summary(label, rows, weighted=True):
    e = average(rows, weighted)
    signs = Counter(np.sign(gain(err)) for _, err in rows)
    print(label, len(rows), sum(c.flag for c, _ in rows), signs[1], signs[0], signs[-1],
          *e, gain(e), e[-2]-e[-1])
    return gain(e)


def diagnostics(rows):
    checks = []
    for tag in ctx['INTERVALS']:
        summary(tag, [r for r in rows if r[0].tag == tag])
    for flag in (False, True):
        summary(f'flag={flag}', [r for r in rows if r[0].flag == flag])
    for d, group in dates(rows).items():
        checks.append(summary(d, group))
    flips = [fsum(g*s for g, s in zip(checks, signs))
             for signs in product((-1, 1), repeat=len(checks))]
    print('date flips >= observed', sum(v >= fsum(checks) for v in flips), '/', len(flips))
    for d in dates(rows):
        checks.append(summary('omit_date_'+d, [r for r in rows if r[0].tag[:3] != d]))
    for i, (c, _) in enumerate(rows):
        checks.append(summary(f'omit_line_{c.mark.line}', rows[:i]+rows[i+1:]))
    return checks


def verdict(rows, checks):
    groups = dates(rows)
    if (len(groups) != 3 or min(map(len, groups.values())) < 2
            or sum(len({c.flag for c, _ in g}) == 2 for g in groups.values()) < 2
            or any(sum(c.flag == f for c, _ in rows) < 10 for f in (False, True))):
        return 'insufficient'
    base, cue, always, opposite, expansion, rotated, recent, pre, prior = average(rows)
    if cue >= min(base, always, opposite, recent):
        return 'retire'
    if (base-cue >= .05*base and base-cue > pre-prior and cue < min(rotated, expansion)
            and all(v > 0 for v in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    for name, dt, spacing, limit, factor in [
            ('main', 0, 50, .5, .75), ('means', 0, 50, .5, .75),
            ('early', -5, 50, .5, .75), ('late', 5, 50, .5, .75),
            ('tight', 0, 50, .1, .75), ('half', 0, 50, .5, .5),
            ('mild', 0, 50, .5, .9), ('wide', 0, 100, .5, .75),
            ('all', 0, 0, .5, .75), ('endpoint', 0, 50, .5, .75)]:
        print('scenario dt spacing limit factor', name, dt, spacing, limit, factor)
        method = dict(means=name == 'means', endpoint=name == 'endpoint')
        groups = []
        for x, y, offset in q['PAIRS']:
            print('tags', x, y)
            links = q['links'](calls[x], calls[y], D(offset), D(limit))
            for tag in (x, y):
                pairs = [(a, b) if tag == y else (b, a) for a, b in links]
                groups.append(freeze(tag, [(a, b) for a, b in pairs if b.role == 'B'],
                                     data[tag], dt, spacing, **method))
        scored = score(groups, data, calls, factor, **method)
        rows = list(scored.values())
        print('summary N stretched W T L', *MODELS, 'gain pre_gain')
        g = summary('equal_date', rows)
        summary('equal_call', rows, False)
        if name == 'main':
            original, nominal = scored, rows
            checks = diagnostics(rows)
        else:
            print('lost', sorted(original.keys()-scored.keys()),
                  'added', sorted(scored.keys()-original.keys()))
            if name != 'endpoint':
                checks.append(g)
    print('verdict', verdict(nominal, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
