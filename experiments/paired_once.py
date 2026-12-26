"""Exploratory replay of paired-once-plan.md."""
from collections import Counter, defaultdict
from itertools import product
from math import copysign
from pathlib import Path
import runpy
from statistics import fmean
import sys
from typing import NamedTuple

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D, tick, window = (ctx[k] for k in ('q', 'D', 'tick', 'window'))


class Case(NamedTuple):
    tag: str
    a: int
    b_line: int
    t: int
    flag: bool
    w: float
    b: float
    c: float
    y: float
    shifted: bool = False

    @property
    def date(self):
        return self.tag[:3]

    @property
    def key(self):
        return self.tag, self.a, self.b_line


def history(depth, t, means):
    return tuple(window(depth, t-lag, means) for lag in (100, 50, 0))


def retain(tag, pairs, depth, spacing=50, dt=0, means=False):
    kept, losses = [], Counter()
    for u, v in sorted(pairs, key=lambda p: (tick(p[1]), p[1].line)):
        t = tick(v)+dt
        fa, fb = (m.gaps[3] > m.gaps[2] for m in (u, v))
        print('link B A_line B_line A_start A_end B_start B_end t flags',
              tag, u.line, v.line, u.start, u.end, v.start, v.end, t, fa, fb)
        h = history(depth, t, means)
        y = window(depth, t+50, means)
        if fa != fb:
            reason = 'disagree'
        elif None in h:
            reason = 'history'
        elif y is None:
            reason = 'followup'
        elif 0 in h[1:]:
            reason = 'zero'
        elif kept and t-kept[-1].t < spacing:
            reason = 'spacing'
        else:
            assert history(depth[:t+1], t, means) == h
            kept.append(Case(tag, u.line, v.line, t, fb, *h, y))
            continue
        losses[reason] += 1
        print('excluded', tag, u.line, v.line, reason, h)
    print('B linked losses retained', tag, len(pairs), dict(losses), len(kept))
    return [r._replace(shifted=kept[i-1].flag) for i, r in enumerate(kept)]


def cohort(calls, data, limit=.5, **options):
    rows = []
    for x, y, offset in q['PAIRS']:
        print('tags', x, y)
        links = q['links'](calls[x], calls[y], D(offset), D(limit))
        for tag in (x, y):
            pairs = [(u, v) if tag == y else (v, u) for u, v in links]
            rows.extend(retain(tag, [(u, v) for u, v in pairs if u.role == 'A'],
                               data[tag], **options))
    return rows


def predict(r, step=.10, trend=.5, earlier=False):
    b, c = (r.w, r.b) if earlier else (r.b, r.c)
    h = c+trend*(c-b)
    d = copysign(step, c)
    return dict(H=h, primary=h-d*r.flag, persistence=c, always=h-d,
                opposite=h-d*(not r.flag), reversed=h+d*r.flag, shifted=h-d*r.shifted)


def errors(pred, target):
    err = {k: abs(p-target) for k, p in pred.items()}
    return dict(err, gain=err['H']-err['primary'])


def groups(rows, attr):
    out = defaultdict(list)
    for r in rows:
        out[getattr(r, attr)].append(r)
    return out


def average(rows, value):
    return fmean(fmean(value(r) for r in group) for group in groups(rows, 'date').values())


def planted(rows):
    bound = .10*average(rows, lambda r: r.flag)
    for label, expected in [('H', -bound), ('primary', bound)]:
        gain = average(rows, lambda r: errors(predict(r), predict(r)[label])['gain'])
        print('planted', label, 'gain', gain, 'expected', expected)
        if abs(gain-expected) > 1e-10:
            raise ValueError('planted endpoint failed')


def score(rows, calls, **options):
    scores = {}
    later_count = 0
    for r in rows:
        err = {}
        for early, target in [(False, r.y), (True, r.c)]:
            pred = predict(r, earlier=early, **options)
            e = errors(pred, target)
            print('earlier' if early else 'case', r, 'forecast', pred, 'target', target, 'errors', e)
            err.update({('early_' if early else '')+k: v for k, v in e.items()})
        scores[r] = err
        later = [(m.line, str(m.start)) for m in calls[r.tag] if r.t < 10*m.start <= r.t+50]
        later_count += bool(later)
        print('later B A_line B_line starts', *r.key, later)
    print('cases with later starts', later_count)
    return scores


def summary(label, scores):
    gains = [e['gain'] for e in scores.values()]
    result = {k: average(scores, lambda r: scores[r][k]) for k in next(iter(scores.values()))}
    print(label, 'N flag W T L', len(scores), sum(r.flag for r in scores),
          sum(g > 0 for g in gains), gains.count(0), sum(g < 0 for g in gains), result)
    return result


def diagnostics(scores):
    dates = groups(scores, 'date')
    checks = []
    for attr in ('tag', 'date'):
        for name, group in groups(scores, attr).items():
            s = summary(name, {r: scores[r] for r in group})
            if attr == 'date':
                checks.append(s['gain'])
    observed = fmean(checks)
    flips = [fmean(g*s for g, s in zip(checks, signs))
             for signs in product((-1, 1), repeat=len(dates))]
    print('one-sided date flips >= observed', sum(f >= observed for f in flips), '/', len(flips))
    for omit in [*dates, *scores]:
        subset = [r for r in scores if r != omit and r.date != omit]
        gain = average(subset, lambda r: scores[r]['gain']) if subset else float('nan')
        print('omit', omit.key if isinstance(omit, Case) else omit, 'gain', gain)
        checks.append(gain)
    for d in (.10, .20):
        gain = average(scores, lambda r: errors(predict(r), r.y-copysign(d, r.c)*r.flag)['gain'])
        print('target shift', d, 'gain', gain)
    return checks


def verdict(rows, s, checks):
    dates = groups(rows, 'date')
    if (len(dates) != 3 or min(map(len, dates.values())) < 2
            or min(sum(r.flag == f for r in rows) for f in (False, True)) < 10
            or sum(len({r.flag for r in g}) == 2 for g in dates.values()) < 2):
        return 'insufficient'
    if s['gain'] <= 0 or s['primary'] >= min(s['persistence'], s['always'], s['opposite']):
        return 'retire'
    if (s['gain'] >= s['H']/20 and s['primary'] < min(s['reversed'], s['shifted'])
            and s['gain'] > s['early_gain'] and all(g > 0 for g in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    print('verified ticks', {k: len(v) for k, v in data.items()})
    rows = cohort(calls, data)
    if not rows:
        print('verdict insufficient')
        return
    planted(rows)
    scores = score(rows, calls)
    overall = summary('main', scores)
    checks = diagnostics(scores)
    keys = {r.key for r in rows}
    for k, values in dict(means=[True], dt=[-5, 5], limit=[.10], step=[.05, .20],
                          trend=[0, 1], spacing=[100, 0]).items():
        for v in values:
            print('rerun', k, v)
            model = k in ('trend', 'step')
            other = cohort(calls, data, **({} if model else {k: v}))
            new = {r.key for r in other}
            print('lost', sorted(keys-new), 'added', sorted(new-keys))
            result = score(other, calls, **({k: v} if model else {}))
            checks.append(summary((k, v), result)['gain'] if result else float('nan'))
    print('verdict', verdict(rows, overall, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
