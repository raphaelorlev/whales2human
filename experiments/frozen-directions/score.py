"""Forecast, truncate, compare. Run from root with python3 -I, see plan.md."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cones import S, MS, TABLES, eligible, nominate, verified, windows


def circle(turns):
    return np.column_stack((np.cos(2 * np.pi * turns), np.sin(2 * np.pi * turns)))


def ridge(x, y, penalty):
    return np.linalg.solve(x.T @ x + np.diag(penalty), x.T @ y)


def predict(a, b, train, past, cut, added=None):
    test, latest = eligible(a, b, np.flatnonzero((b.t >= cut) & (b.t < cut + 28 * S)))
    if not len(test):
        return
    n = len(train)
    i, j = np.r_[train, test], np.r_[past, latest]
    x = np.column_stack((np.ones(len(i)), a.trend[j], b.trend[i]))
    phase = circle((b.t[i] - a.t[j]) / a.pace[j])
    clock = circle((b.t[i] - a.t[0]) / a.med)
    # Training targets close before the cut. Additional columns are unit signals.
    gap = np.diff(b.t[:b.n], append=cut)[train]
    y = np.clip((gap - b.pace[train]) / MS, -50, 50)
    if added is not None:  # target-only sensitivity trial
        y = y + added[train]
    targets = np.column_stack((y, phase[:n]))
    h = x @ ridge(x[:n], targets, [0, 10, 10])
    residual = targets - h[:n]

    def add(z):
        mean = z[:n].mean(axis=0)
        beta = ridge(z[:n] - mean, residual, [50, 50])
        return (z[n:] - mean) @ beta, beta[:, 0], mean

    step, beta, mean = add(phase)
    metro = add(clock)[0][:, 0]
    # H, P and M use only the first column, corresponding to actual gaps.
    signal = phase[n:] - h[n:, 1:]
    unit = (signal**2 - (signal - step[:, 1:])**2).mean(axis=1)
    u = phase[n:] @ beta
    v = phase[n:] @ [beta[1], -beta[0]]
    const = -mean @ beta
    for k, (p, q) in enumerate(zip(test, latest)):
        base = h[n + k, 0]
        yield p, q, (base, base + step[k, 0], base + metro[k], unit[k], u[k], v[k], const)


def check_prefix(marks, cut, a, b, i, j, prediction):
    # Re-run from the direction search, without any marks after this decision.
    prefix = marks.take(slice(None, marks.t.searchsorted(b.t[i], side='right')))
    for aa, bb, train, past in nominate(prefix, cut, Counter()):
        if bb.seed != b.seed or aa.seed != a.seed:
            continue
        for p, q, values in predict(aa, bb, train, past, cut):
            if bb.rows[p] == b.rows[i] and aa.rows[q] == a.rows[j]:
                np.testing.assert_allclose(values, prediction, atol=1e-9, rtol=0)
                return
    raise AssertionError(f'Changed assignment at B row {b.rows[i]}')


def decisions(path, rate, counts):
    for name, start, kind, marks in windows(path, counts):
        cut = start * S
        day = date.fromisoformat(name[:8])
        week = (day - timedelta(days=day.weekday())).isoformat()
        seen = set()
        for a, b, train, past in nominate(marks, cut, counts):
            issued = list(predict(a, b, train, past, cut))
            counts['fit_rows'] += len(train)
            counts['test_marks'] += np.count_nonzero((b.t >= cut) & (b.t < cut + 28 * S))
            counts['no_forecast'] += not issued
            angle = np.degrees(np.arccos(np.clip(a.centre @ b.centre, -1, 1)))
            for i, j, prediction in issued:
                check_prefix(marks, cut, a, b, i, j, prediction)
                counts['prefix_checks'] += 1
                if b.rows[i] in seen:
                    raise AssertionError('Duplicate forecast')
                seen.add(b.rows[i])
                # Only now use later marks.
                nxt = b.t[i + 1] if i + 1 < len(b.t) else cut + 30 * S
                gap = nxt - b.t[i]
                counts['no_next_1.5s'] += gap > 1.5 * S
                deviation = (gap - b.pace[i]) / MS
                clear = abs(deviation) <= 50 and min(abs(nxt - a.t)) > 15 * MS
                h, p, m, unit, u, v, c = prediction
                yield dict(week=week, date=day.isoformat(), site=path.stem[:3],
                           recorder=path.stem, recording=name, khz=rate, kind=kind,
                           T=start, a=a.seed, b=b.seed, train=len(train), A_row=a.rows[j],
                           B_row=b.rows[i], t_us=b.t[i], age_ms=(b.t[i] - a.t[j]) / MS,
                           angle=angle, clear=int(clear), median_ms=b.pace[i] / MS,
                           gap_ms=gap / MS if i + 1 < len(b.t) else '',
                           y=np.clip(deviation, -50, 50), H=h, P=p, M=m,
                           unit=unit, u=u, v=v, c=c,
                           A_six=' '.join(map(str, a.rows[j-5:j+1])),
                           B_six=' '.join(map(str, b.rows[i-5:i+1])),
                           next_row=b.rows[i+1] if i + 1 < len(b.t) else '')


def group(rows, field):
    result = defaultdict(list)
    for k, r in enumerate(rows):
        result[r[field]].append(k)
    return result


def evaluate(rows, show_dates, diagnostic=None):
    weeks = group(rows, 'week')
    sites = group(rows, 'site')
    files = Counter((r['recording'], r['recorder']) for r in rows)
    print('decisions', len(rows), 'recordings', len(files), 'dates', len(group(rows, 'date')),
          'weeks', len(weeks), 'sites', len(sites))
    if not rows:
        print('Insufficient support')
        return
    def col(key):
        return np.array([r[key] for r in rows])

    y, h, p, m = map(col, ('y', 'H', 'P', 'M'))
    loss = (np.column_stack((y, y - h, y - p, y - m)))**2
    gain = loss[:, 1] - loss[:, 2]
    print('improved / worse / equal', (gain > 0).sum(), (gain < 0).sum(), (gain == 0).sum())
    print('subset            n weeks   median        H        P        M     H-P (ms^2)')

    def summary(label, mask):
        idx = np.flatnonzero(mask)
        if not len(idx):
            print(label, 'empty')
            return np.nan
        inside = defaultdict(list)
        for i in idx:
            inside[rows[i]['week']].append(i)
        mse = np.mean([loss[j].mean(axis=0) for j in inside.values()], axis=0)
        saving = mse[1] - mse[2]
        print(f'{label:14s}{len(idx):5d} {len(inside):5d}', *(f'{z:8.3f}' for z in (*mse, saving)))
        return saving

    summary('all', np.ones(len(rows), bool))
    for field in ('site', 'khz', 'week') + (('date',) if show_dates else ()):
        for key in sorted(group(rows, field)):
            summary(str(key), col(field) == key)
    checks = [summary('age >=100ms', col('age_ms') >= 100),
              summary('angle >=30', col('angle') >= 30),
              summary('clear next', col('clear') == 1)]
    summary('sperm days', col('kind') == 'sperm')
    busy = min(files, key=lambda key: (-files[key], key))
    print('busiest', *busy, files[busy])
    checks.append(summary('drop busiest', (col('recording') != busy[0]) | (col('recorder') != busy[1])))
    for site in sorted(sites):
        checks.append(summary('drop ' + site, col('site') != site))

    groups = [weeks[k] for k in sorted(weeks)]
    losses = np.array([loss[idx].mean(axis=0) for idx in groups])
    zero, base, phase, metronome = losses.mean(axis=0)
    savings = losses[:, 1] - losses[:, 2]
    real = savings.mean()
    if len(groups) > 1:
        leave = (savings.sum() - savings) / (len(groups) - 1)
        print('drop one week range', f'{leave.min():.6f}', f'{leave.max():.6f}')
        checks.append(leave.min())
    rng = np.random.default_rng(20261226)
    draws = rng.choice(savings, size=(3999, len(groups))).mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    print(f'saving {real:.6f} bootstrap {lo:.6f} to {hi:.6f}')

    rng = np.random.default_rng(135026)
    rotated = np.zeros(999)
    u, v, c = map(col, ('u', 'v', 'c'))
    for idx in groups:
        angle = rng.uniform(0, 2 * np.pi, (999, 1))
        step = c[idx] + u[idx] * np.cos(angle) + v[idx] * np.sin(angle)
        rotated += ((2 * (y[idx] - h[idx]) - step) * step).mean(axis=1) / len(groups)
    n = np.count_nonzero(rotated >= real)
    print(f'rotations >= observed {n}/999, mean {rotated.mean():.6f}, p95 {np.percentile(rotated, 95):.6f}')
    unit = col('unit')
    clean = np.mean([unit[idx].mean() for idx in groups])
    for size in (2.2, 10):
        print(f'{size} ms signal-only {clean*size**2:.6f} added {real+clean*size**2:.6f}')
    supported = len(rows) >= 1000 and len(groups) >= 10 and len(sites) >= 3 and real + 100*clean >= 1
    passed = (real >= 1 and lo > 0 and phase < min(zero, metronome)
              and n < 50 and all(z > 0 for z in checks))
    print('insufficient support' if not supported else 'candidate' if passed else 'retire')
    if clean * 2.2**2 < 1:
        print('weak small-signal sensitivity')
    if diagnostic is not None:
        diagnostic.extend([zero - phase, lo])
    return real, supported, supported and passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--cases', type=Path, help='local case CSV outside the repository')
    parser.add_argument('--dates', action='store_true')
    args = parser.parse_args()
    paths = verified(args.folder)
    with (TABLES / 'recorders.csv').open() as f:
        rates = {r['recorder']: int(r['samples_per_s']) // 1000 for r in csv.DictReader(f)}
    rows, total = [], Counter()
    for path in paths:
        counts = Counter()
        part = list(decisions(path, rates[path.stem], counts))
        print(path.stem, 'files', counts['files'], 'kept', counts['kept'], 'windows', counts['windows'],
              'nominated', counts['nominations'], 'issued', len(part), flush=True)
        rows.extend(part)
        total.update(counts)
    print('counts', ' '.join(f'{k}={total[k]}' for k in sorted(total)))
    if args.cases and rows:
        with args.cases.open('x', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
    evaluate(rows, args.dates)


if __name__ == '__main__':
    main()
