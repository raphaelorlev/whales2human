"""Exploratory replay of paired-interval-plan.md. Times are tag seconds or ticks."""
from collections import Counter
from itertools import product
from pathlib import Path
import runpy
import sys
from typing import NamedTuple

import numpy as np

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D, tick, window = (ctx[k] for k in ('q', 'D', 'tick', 'window'))
MODELS = 'base primary always opposite rotated fixed motion earlier_base earlier_primary'.split()


class Issue(NamedTuple):
    tag: str
    a: object
    b: object
    t: int
    flag: bool
    history: tuple
    rotated: bool = False


def freeze(tag, data, pairs, means=False, dt=0, spacing=50):
    def history(p, t):
        return tuple(window(p, t-lag, means) for lag in (100, 50, 0))

    kept, losses = [], Counter()
    for a, b in sorted(pairs, key=lambda ab: (tick(ab[1]), ab[1].line)):
        t = tick(b)+dt
        fa, fb = (m.gaps[3] > m.gaps[2] for m in (a, b))
        h = history(data, t)
        if fa != fb:
            reason = 'disagree'
        elif None in h:
            reason = 'history'
        elif window(data, t+50, means) is None:
            reason = 'followup'
        elif kept and t-kept[-1].t < spacing:
            reason = 'spacing'
        else:
            assert h == history(data[:t+1], t)
            kept.append(Issue(tag, a, b, t, fb, h))
            continue
        losses[reason] += 1
        print('excluded B A_line B_line t flags reason', tag, a.line, b.line, t, fa, fb, reason)
    print('B linked losses kept flagged', tag, len(pairs), dict(losses), len(kept),
          sum(i.flag for i in kept))
    return [i._replace(rotated=kept[j-1].flag) for j, i in enumerate(kept)]


def radii(i, add=.10, minimum=.10):
    w, b, c = i.history
    r, prev = max(minimum, abs(c-b)), max(minimum, abs(b-w))
    return np.array([r, r+add*i.flag, r+add, r+add*(not i.flag), r+add*i.rotated,
                     .10, r+add*(abs(c-b) > abs(b-w)), prev, prev+add*i.flag])


def metrics(h, error):
    return np.stack([error <= h, 2*h, 2*h+10*np.maximum(0, error-h)], axis=-1)


def gain(scores):
    return scores[0]-scores[1]


def plant(issues, add, minimum):
    for i in issues:
        h = radii(i, add, minimum)[:2]
        c = i.history[-1]
        for y, factor in ((c, -2), (c+h[0]+.30, 8)):
            actual = gain(metrics(h, abs(y-c))[:, 2])
            np.testing.assert_allclose(actual, factor*add*i.flag, atol=1e-10)
    print('planted centre and beyond passed', len(issues), 'changed', sum(i.flag for i in issues))


class Row(NamedTuple):
    tag: str
    line: int
    flag: bool
    values: np.ndarray

    @property
    def date(self):
        return self.tag[:3]


def later(marks, t):
    return [(m.line, str(m.start), m.role) for m in marks if t < 10*m.start <= t+50]


def score(issues, data, calls, means, add, minimum):
    rows = []
    for i in issues:
        w, b, c = i.history
        h = radii(i, add, minimum)
        y = window(data[i.tag], i.t+50, means)
        error, pre = abs(y-c), abs(c-b)
        values = metrics(h, np.array([error]*7+[pre]*2))
        rows.append(Row(i.tag, i.b.line, i.flag, values))
        print('case B A_line B_line A_start A_end B_start B_end t flag rotated',
              i.tag, i.a.line, i.b.line, i.a.start, i.a.end, i.b.start, i.b.end,
              i.t, i.flag, i.rotated, 'w b c y', w, b, c, y,
              'centre earlier_centre error earlier_error', c, b, error, pre,
              'gain earlier_gain', gain(values[:, 2]), gain(values[-2:, 2]))
        for model, radius, (covered, width, loss) in zip(MODELS, h, values):
            print('forecast B_line model radius covered width score', i.b.line, model,
                  radius, int(covered), width, loss)
        print('later B_line starts(line,seconds,role)', i.b.line, later(calls[i.tag], i.t))
    return rows


def groups(rows, field='date'):
    out = {}
    for r in rows:
        out.setdefault(getattr(r, field), []).append(r)
    return out


def average(rows, balanced=True):
    if balanced:
        return np.mean([average(g, False) for g in groups(rows).values()], axis=0)
    return np.mean([r.values for r in rows], axis=0)


def summary(label, rows, balanced=True):
    values = average(rows, balanced)
    scores = values[:, 2]
    gains = [gain(r.values[:, 2]) for r in rows]
    print(label, 'N flagged W T L', len(rows), sum(r.flag for r in rows),
          sum(x > 0 for x in gains), gains.count(0), sum(x < 0 for x in gains),
          'gain earlier_gain', gain(scores), gain(scores[-2:]))
    for model, v in zip(MODELS, values):
        print(label, model, 'coverage width score', *v)
    return scores


def diagnostics(rows):
    checks = []
    for tag, g in groups(rows, 'tag').items():
        summary(tag, g)
    for date, g in groups(rows).items():
        checks.append(gain(summary(date, g)))
    flips = [sum(x*s for x, s in zip(checks, signs))
             for signs in product((-1, 1), repeat=len(checks))]
    print('date flips >= observed', sum(f >= sum(checks) for f in flips), '/', len(flips))
    for field in ('date', 'line'):
        for key in groups(rows, field):
            sub = [r for r in rows if getattr(r, field) != key]
            delta = gain(average(sub)[:, 2]) if sub else np.nan
            print('omit', field, key, 'gain', delta)
            checks.append(delta)
    return checks


def verdict(rows, scores, checks):
    dates = groups(rows)
    if (len(dates) != 3 or min(map(len, dates.values())) < 2
            or sum(len({r.flag for r in g}) == 2 for g in dates.values()) < 2
            or min(sum(r.flag == f for r in rows) for f in (True, False)) < 10):
        return 'insufficient'
    base, primary, always, opposite, rotated, fixed, motion, old, earlier = scores
    if primary >= min(base, always, opposite, motion):
        return 'retire'
    if (gain(scores) >= .05*base and gain(scores) > old-earlier
            and primary < min(rotated, fixed) and all(x > 0 for x in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    links = {}
    for limit in (.5, .1):
        for x, y, offset in q['PAIRS']:
            print('link tags tolerance', x, y, limit)
            edges = q['links'](calls[x], calls[y], D(offset), D(limit))
            links[limit, y] = [(a, b) for a, b in edges if a.role == 'A']
            links[limit, x] = [(b, a) for a, b in edges if b.role == 'A']

    def replay(name, means=False, dt=0, limit=.5, add=.10, minimum=.10, spacing=50):
        print('scenario', name)
        issues = [i for tag, p in data.items()
                  for i in freeze(tag, p, links[limit, tag], means, dt, spacing)]
        plant(issues, add, minimum)
        rows = score(issues, data, calls, means, add, minimum)
        if rows:
            summary('equal_calls', rows, False)
            return rows, summary('equal_dates', rows)
        return [], np.full(len(MODELS), np.nan)

    rows, scores = replay('main')
    checks = diagnostics(rows)
    original = {r.line for r in rows}
    for key, options in dict(means=[True], dt=[-5, 5], limit=[.1], add=[.05, .20],
                             minimum=[.05, .20], spacing=[100, 0]).items():
        for option in options:
            name = f'{key}={option}'
            other, result = replay(name, **{key: option})
            lines = {r.line for r in other}
            print('rerun', name, 'lost', sorted(original-lines), 'added', sorted(lines-original),
                  'gain', gain(result))
            checks.append(gain(result))
    print('verdict', verdict(rows, scores, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
