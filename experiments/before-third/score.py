"""Issue immediately from the prefix. Only then label the next mark."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal as D
from itertools import combinations
from math import exp, log, log1p, sumprod
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import views


def group(items, key):
    buckets = defaultdict(list)
    for z in items:
        buckets[key(z)].append(z)
    return dict(sorted(buckets.items()))


def prefix(seq, unique, on, off):
    """Only onset times and labels through the issuing clock."""
    z = seq[-1]
    if not unique:
        return 'tie'
    if z.t-7 < on or z.t+4 >= off:
        return 'bounds'
    pair = {r.slot for r in seq}
    if len(pair) != 2:
        return 'one' if len(pair) == 1 else 'past pair'
    if len(seq) < 3:
        return 'short'
    a, b, c = seq[-3:]
    if a.t == b.t or (len(seq) > 3 and seq[-4].t == a.t):
        return 'tied past'
    if a.t <= c.t-7:
        return 'old'
    if a.slot == b.slot == c.slot:
        return 'inactive'
    g, h = c.t-b.t, b.t-a.t
    active = sum(r.t > c.t-7 for r in seq)
    return (1., log1p(g), log1p(len(seq)), active/7, c.slot != b.slot,
            b.slot != a.slot, c.slot == 1, 1 in pair, int(g < h))


def flag(rows):
    return any(r.unknown for r in rows) or any(
        abs(s-t) <= D('.001') for a, b in combinations(rows, 2)
        if a.slot != b.slot for s in a.clicks for t in b.clicks)


@dataclass(frozen=True)
class Case:
    day: str
    last: tuple
    x: tuple
    outcome: str
    target: object
    expands: bool
    flagged: bool

    @property
    def y(self):
        return int(self.outcome == 'new')

    @property
    def r(self):
        return self.last[-1]


def issue(marks, day, limits, verbose=True):
    marks = list(marks)
    freq = Counter((r.tag, r.t) for r in marks)
    blocks = group(marks, lambda r: r.block)
    skipped, cases = Counter(), []
    for key, seq in blocks.items():
        seq.sort(key=lambda r: (r.t, r.line))
        expands = len({r.slot for r in seq}) > 2
        for i, r in enumerate(seq):
            x = prefix(seq[:i+1], freq[r.tag, r.t] == 1, *limits[r.tag])
            if isinstance(x, str):
                skipped[x] += 1
                continue
            assert x == prefix([m for m in seq if m.t <= r.t],
                               sum(m.tag == r.tag and m.t == r.t for m in marks
                                   if m.t <= r.t) == 1, *limits[r.tag])
            last = tuple(seq[i-2:i+1])
            target = None
            if i+1 == len(seq):
                label = 'terminal'
            elif seq[i+1].t > r.t+4:
                label = 'later'
            elif i+2 < len(seq) and seq[i+2].t == seq[i+1].t:
                label = 'tie'
            else:
                target = seq[i+1]
                label = 'old' if target.slot in {q.slot for q in last} else 'new'
            cases.append(Case(day[r.tag], last, x, label, target, expands,
                              flag(last + ((target,) if target else ()))))
    assert len({c.r.block for c in cases if c.y}) == sum(c.y for c in cases)
    assert len(cases) + sum(skipped.values()) == len(marks)
    if verbose:
        print('rows, blocks, tags, dates', len(marks), len(blocks),
              len({r.tag for r in marks}), len({day[r.tag] for r in marks}))
        print('exclusions', dict(sorted(skipped.items())))
        print('issued, blocks, tags, dates', len(cases), len({c.r.block for c in cases}),
              len({c.r.tag for c in cases}), len({c.day for c in cases}))
    return cases


def logistic(u):
    return 1/(1+exp(-u)) if u >= 0 else exp(u)/(1+exp(u))


def solve(a, b):
    # Positive definite Hessian, intercept not penalized.
    for i, row in enumerate(a):
        assert row[i] > 0
        for j in range(i+1, len(a)):
            q = a[j][i]/row[i]
            b[j] -= q*b[i]
            for k in range(i, len(a)):
                a[j][k] -= q*row[k]
    for i in reversed(range(len(a))):
        b[i] = (b[i]-sumprod(a[i][i+1:], b[i+1:]))/a[i][i]
    return b


def fit(data):
    n = len(data[0][0])
    k = sum(y for x, y in data)
    if not 0 < k < len(data):
        return None
    w = [log(k/(len(data)-k))]+[0.]*(n-1)
    rows = [tuple(map(float, x)) for x, y in data]
    cols = list(zip(*rows))
    for _ in range(60):
        probs = [logistic(sumprod(w, x)) for x in rows]
        residual = [p-y for p, (x, y) in zip(probs, data)]
        variance = [p*(1-p) for p in probs]
        grad = [sumprod(c, residual)+(w[i] if i else 0) for i, c in enumerate(cols)]
        h = [[0.]*n for _ in range(n)]
        for i, c in enumerate(cols):
            v = [u*s for u, s in zip(variance, c)]
            for j in range(i+1):
                h[i][j] = h[j][i] = sumprod(v, cols[j]) + int(i == j and i > 0)
        step = solve(h, grad)
        if max(map(abs, step)) < 1e-11:
            return w
        scale = max(1., max(abs(sumprod(step, x)) for x in rows)/2)
        w = [a-b/scale for a, b in zip(w, step)]
    raise ArithmeticError('No convergence')


@dataclass(frozen=True)
class Score:
    case: Case
    y: int
    p: float
    q: float

    def gain(self, y=None):
        if y is None:
            y = self.y
        return (self.p-y)**2 - (self.q-y)**2


def held(cases, any_mark=False, skip=None, cache=None):
    if cache is None:
        cache = {}
    byday = group(cases, lambda c: c.day)
    answers, coefs = {}, {}

    def outcome(c):
        return int(c.outcome not in ('later', 'terminal')) if any_mark else c.y

    for day in byday:
        if day == skip:
            continue
        key = tuple(sorted({skip, day} - {None}))
        if key not in cache:
            rows = [(c.x, outcome(c)) for c in cases if c.day not in key]
            if not rows:
                return {}, {}
            cache[key] = fit([(x[:-1], y) for x, y in rows]), fit(rows)
        a, b = cache[key]
        if a is None or b is None:
            return {}, {}
        answers[day] = [Score(c, outcome(c), logistic(sumprod(c.x[:-1], a)),
                              logistic(sumprod(c.x, b))) for c in byday[day]]
        coefs[day] = b[-1]
    return answers, coefs


def fmt(*values):
    return ' '.join(f'{v:+.9f}' for v in values)


def losses(g):
    a = mean((z.p-z.y)**2 for z in g)
    b = mean((z.q-z.y)**2 for z in g)
    return a, b, a-b


def average(days):
    return tuple(map(mean, zip(*(losses(g) for g in days.values()))))


def rates(cases, any_mark=False):
    def count(g):
        k = sum(c.outcome not in ('later', 'terminal') if any_mark else c.y for c in g)
        return f'{k}/{len(g)}'
    return ' '.join(count([c for c in cases if c.x[-1] == i]) for i in (1, 0))


def report(title, cases, any_mark=False, full=False):
    print(title, 'short vs rest', rates(cases, any_mark),
          dict(sorted(Counter(c.outcome for c in cases).items())))
    cache = {}
    ds, coef = held(cases, any_mark, cache=cache)
    if not ds:
        print('no fit')
        return
    flat = sum(ds.values(), [])
    print('  dates, positive dates, Brier base, extended, gain, positive slopes',
          len(ds), sum(any(z.y for z in g) for g in ds.values()),
          fmt(*average(ds)), sum(v > 0 for v in coef.values()))
    if not full:
        return
    print('  pooled', fmt(*losses(flat)))
    for y, g in group(flat, lambda z: z.y).items():
        print('  outcome', y, len(g), fmt(*losses(g)))
    print('  date, blocks, short vs rest, losses, gain, slope, gain after deleting date')
    deletions = []
    for date, g in ds.items():
        other, _ = held(cases, skip=date, cache=cache)
        gain = average(other)[2] if other else None
        if gain is not None:
            deletions.append(gain)
        print(' ', date, len({z.case.r.block for z in g}), rates([z.case for z in g]),
              fmt(*losses(g), coef[date]), fmt(gain) if gain is not None else 'no fit')
    if deletions:
        print('  deletion range', fmt(min(deletions), max(deletions)))
    bounds = []
    for fun in (min, max):
        bounds.append(mean(mean(fun(z.gain(0), z.gain(1)) if z.case.outcome == 'terminal'
                                else z.gain() for z in g) for g in ds.values()))
    print('  fixed forecast terminal range', fmt(*bounds))
    return flat


def hits(flat, links):
    print('hits: tag, issue, entry, h, g, lead, clicks through 3 before, last before,'
          ' flag, second tag link, p, q, gain')
    for z in flat:
        if not z.y:
            continue
        c = z.case
        a, b, r = c.last
        e = c.target
        print(r.tag, r.line, e.line, b.t-a.t, r.t-b.t, e.t-r.t,
              sum(t < e.t for t in r.clicks[:3]), int(r.clicks[-1] < e.t),
              int(c.flagged), '-' if links is None else int(e.line in links),
              fmt(z.p, z.q, z.gain()))


def rotations(cases, observed):
    blocks = group(cases, lambda c: c.r.block)
    gains = []
    for k in range(1, 21):
        rows = [replace(c, x=c.x[:-1]+(g[(i-k) % len(g)].x[-1],))
                for g in blocks.values() for i, c in enumerate(g)]
        score, _ = held(rows)
        gains.append(average(score)[2])
    print('rotations 1..20', fmt(*gains))
    print('beats', sum(observed > g for g in gains), 'of', len(gains))


def paired(primary, alternate):
    def key(c):
        return c.r.tag, c.r.t, c.r.slot
    p, q = ({key(c): c for c in v} for v in (primary, alternate))
    assert len(p) == len(primary) and len(q) == len(alternate)
    common = sorted(p.keys() & q.keys())
    print('common', len(common), 'indicators change', sum(p[k].x[-1] != q[k].x[-1] for k in common))
    print('paired labels', sorted(Counter((p[k].y, q[k].y) for k in common).items()))
    for a, b in ((p, q), (q, p)):
        print('only this export, N and positive anchors', len(a)-len(common),
              sorted(a[k].r.line for k in a.keys()-b.keys() if a[k].y))
    print('change, primary and alternate lines and labels')
    for k in common:
        if p[k].y != q[k].y:
            print(p[k].r.line, q[k].r.line, p[k].y, q[k].y)


def run(root):
    data, day, limits = views.inputs(root)
    both = []
    for title, table in data:
        print(title)
        cases = issue(views.parse(table), day, limits)
        both.append(cases)
        flat = report(title, cases, full=True)
        hits(flat, views.links(root) if title == 'S19A' else None)
        report('eventually three', [c for c in cases if c.expands])
        report('unique next by four', [c for c in cases if c.target])
        report('pair includes 1', [c for c in cases if c.x[7]])
        report('omit sw061b00', [c for c in cases if c.r.block[1] != 'sw061b00'])
        report('any next by four', cases, any_mark=True)
        report('no flags', [c for c in cases if not c.flagged])
        rotations(cases, average(group(flat, lambda z: z.case.day))[2])
        if title == 'S01':
            print('remove nClicks=1 before selection')
            marks = [m for m, r in zip(views.parse(table), table) if int(r['nClicks']) != 1]
            report('no singleton', issue(marks, day, limits))
    paired(*both)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
