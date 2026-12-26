"""Independent integer-time reconstruction and Cholesky regression check."""
from bisect import bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction
from hashlib import sha256
from math import exp, log, log1p, sqrt, sumprod
from pathlib import Path
from statistics import fmean
import sys
from typing import NamedTuple

US = 1_000_000


def table(path, digest, lf=False):
    data = path.read_bytes()
    if lf:
        data = data.replace(b'\r\n', b'\n')
    if sha256(data).hexdigest() != digest:
        raise ValueError(path.name)
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(DictReader(f))


def ticks(seconds):
    z = Fraction(seconds) * US
    assert z.denominator == 1
    return z.numerator


class Anchor(NamedTuple):
    line: int
    day: str
    x: tuple
    y: int
    entry: int
    h: int
    g: int
    lead: int


def rebuild(root, view):
    primary = table(root / 'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    dialogue = table(root / 'S01/sperm-whale-dialogues.csv',
                     '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    catalogue = table(root / 'S01/DominicaCodas.csv',
                      '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    wear = table(Path('experiments/behaviour-labels/deployments.csv'),
                 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee', True)
    dates = {r['codaNUM2018'].removesuffix('.0'): r['Date'].replace('/', '-') for r in catalogue}
    votes = defaultdict(Counter)
    for row in primary:
        key = row['codaNUM2018'].removesuffix('.0')
        if key in dates:
            votes[row['Tag']][dates[key]] += 1
    span = {row['tag']: (ticks(row['on_whale_s']), ticks(row['off_whale_s'])) for row in wear}
    blocks = defaultdict(list)
    counts = Counter()
    for line, row in enumerate({'S19A': primary, 'S01': dialogue}[view], 2):
        tag = row.get('Tag', row['REC'][:6])
        t = ticks(row['TsTo'])
        counts[tag, t] += 1
        blocks[tag, row['REC'], row.get('Bout')].append((t, line, int(row['Whale'])))
    for (tag, _, _), block in blocks.items():
        day = votes[tag].most_common(1)[0][0]
        low, high = span['sw' + day[-2:] + '_' + tag[2:]]
        times, lines, labels = zip(*sorted(block))
        unique = Counter(times)
        for j in range(2, len(times)):
            now = times[j]
            if counts[tag, now] != 1 or now - 7*US < low or now + 4*US >= high:
                continue
            if len(set(labels[:j+1])) != 2 or times[j-2] <= now - 7*US:
                continue
            a, b, c = labels[j-2:j+1]
            if a == b == c or unique[times[j-2]] != 1 or unique[times[j-1]] != 1:
                continue
            g, h = now - times[j-1], times[j-1] - times[j-2]
            n = j + 1 - bisect_right(times, now - 7*US)
            x = (1., log1p(g / US), log1p(j+1), n / 7, float(c != b), float(b != a),
                 float(c == 1), float(1 in (a, b, c)), float(g < h))
            k = j + 1
            y = int(k < len(times) and times[k] <= now + 4*US and unique[times[k]] == 1
                    and labels[k] not in (a, b, c))
            yield Anchor(lines[j], day, x, y, lines[k] if y else 0, h, g, times[k]-now if y else 0)


def solve(matrix, rhs):
    # Lower triangle of positive definite information matrix, overwritten by L.
    for i, row in enumerate(matrix):
        for j in range(i+1):
            z = row[j] - sumprod(row[:j], matrix[j][:j])
            row[j] = sqrt(z) if i == j else z / matrix[j][j]
        rhs[i] = (rhs[i] - sumprod(row[:i], rhs[:i])) / row[i]
    for i in reversed(range(len(rhs))):
        tail = sum(matrix[j][i] * rhs[j] for j in range(i+1, len(rhs)))
        rhs[i] = (rhs[i] - tail) / matrix[i][i]
    return rhs


def predict(x, beta):
    return 1 / (1 + exp(-sumprod(x, beta)))


def fit(train, size):
    hits = sum(r.y for r in train)
    if hits in (0, len(train)):
        raise ValueError('one-class training sample')
    beta = [log(hits / (len(train)-hits))] + [0.] * (size-1)
    xs = [r.x[:size] for r in train]
    cols = list(zip(*xs))
    for _ in range(40):
        p = [predict(x, beta) for x in xs]
        w = [v*(1-v) for v in p]
        residuals = [r.y - v for r, v in zip(train, p)]
        info, score = [], []
        for i, col in enumerate(cols):
            weighted = [a*b for a, b in zip(w, col)]
            info.append([sumprod(weighted, other) for other in cols[:i+1]])
            info[i][i] += int(i > 0)
            score.append(sumprod(col, residuals) - (beta[i] if i else 0))
        step = solve(info, score)
        beta = [a+b for a, b in zip(beta, step)]
        if max(map(abs, step)) < 1e-11:
            return beta
    raise ArithmeticError('iteration limit')


def fold(rows, day):
    train = [r for r in rows if r.day != day]
    a, b = fit(train, 8), fit(train, 9)
    return b[-1], {r.line: (r.y, predict(r.x[:8], a), predict(r.x, b))
                   for r in rows if r.day == day}


def forecasts(root, view):
    rows = list(rebuild(root, view))
    return {line: vals for day in sorted({r.day for r in rows})
            for line, vals in fold(rows, day)[1].items()}


def risks(pred):
    return tuple(fmean((v[0]-v[j])**2 for v in pred.values()) for j in (1, 2))


def evaluate(rows, verbose=False):
    stats = []
    for day in sorted({r.day for r in rows}):
        slope, pred = fold(rows, day)
        a, b = risks(pred)
        stats.append((a, b))
        if verbose:
            print(day, len(pred), sum(v[0] for v in pred.values()),
                  f'{slope:+.8f} {a:.9f} {b:.9f} {a-b:+.9f}')
    return tuple(map(fmean, zip(*stats)))


def report(root, view):
    rows = list(rebuild(root, view))
    positives = sorted((r for r in rows if r.y), key=lambda r: r.line)
    assert len(set(r.entry for r in positives)) == len(positives)
    print(view, 'issued, first third', len(rows), len(positives))
    for short in (True, False):
        group = [r for r in rows if (r.g < r.h) == short]
        print('shorter', short, 'entries / forecasts', sum(r.y for r in group), len(group))
    print('date, issue and entry lines, h, g, lead in microseconds')
    for r in positives:
        print(r.day, r.line, r.entry, r.h, r.g, r.lead)
    print('date, N, entries, shortening slope, base and revised Brier, gain')
    a, b = evaluate(rows, True)
    print(f'equal dates {a:.9f} {b:.9f} {a-b:+.9f}')
    print('whole date removed, refitted equal-date gain')
    for day in sorted({r.day for r in rows}):
        a, b = evaluate([r for r in rows if r.day != day])
        print(day, f'{a-b:+.9f}')


if __name__ == '__main__':
    for name in ('S19A', 'S01'):
        report(Path(sys.argv[1]), name)
