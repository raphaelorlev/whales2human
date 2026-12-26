"""Paired comparisons from counts.csv. NumPy only."""
from collections import Counter
import csv
from pathlib import Path

import numpy as np


def summarize(rows, sites, need):
    assert [r['site'] for r in rows] == sites*(len(rows)//len(sites))
    n = len(rows)
    numbers = {k: np.array([int(r[k]) for r in rows])
               for k in rows[0] if k not in ('site', 'level_expected')}
    assert np.all(numbers['k'] <= numbers['pool'])
    expected = sum(float(r['level_expected']) for r in rows)
    sums = Counter({k: sum(a) for k, a in numbers.items()})
    print('pairs', n, 'candidates', sums['pool'], 'selected', sums['k'])
    print('histories', sums['histories'], 'baseline intact', sums['baseline'], 'clean', sums['clean'])
    print('method      backed  unsupported  intact  restored  spoiled   net')
    for key in ('recent', 'loud', 'agreement', 'all'):
        m = sums['pool' if key=='all' else 'k']
        kept, lost = sums[key+'_restored'], sums[key+'_spoiled']
        assert 0 <= sums[key] <= m and 0 <= lost <= sums['clean']
        print(f"{key:10} {sums[key]:7} {m-sums[key]:12} {sums[key+'_found']:7} {kept:9} {lost:8} {kept-lost:+5}")
    diff = numbers['recent'] - numbers['loud']
    print('delta by pair', *diff)
    print('wins ties losses', sum(diff>0), sum(diff==0), sum(diff<0))
    rng = np.random.default_rng(361526)
    draws = np.zeros(19999)
    active, means = [], []
    for i,name in enumerate(sites):
        d = diff[i::len(sites)]
        means.append(d.mean())
        active.append(np.count_nonzero(numbers['k'][i::len(sites)]))
        draws += rng.choice(d, size=(len(draws),len(d))).mean(axis=1)/len(sites)
        print(name, 'active', active[-1], 'mean', f'{d.mean():+.6f}')
    lower, upper = np.percentile(draws, [2.5,97.5])
    leave = (diff.sum()-diff)/(n-1)
    unmatched = 1-sums['recent']/sums['k'] if sums['k'] else 1.
    print(f'delta {diff.mean():+.6f} 95% {lower:+.6f} to {upper:+.6f}',
          f'omit one {leave.min():+.6f} to {leave.max():+.6f}')
    print(f'within-level expectation {expected:.6f}, unsupported share {unmatched:.6f}')
    supported = sums['k'] >= need and min(active) >= 5
    success = (diff.mean() >= 1 and lower > 0 and sums['recent'] > expected and
               min(means) > 0 and unmatched <= .25 and (n != 9 or sum(diff>0) >= 6))
    return supported, success


if __name__ == '__main__':
    with Path(__file__).with_name('counts.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert [int(r['id']) for r in rows] == list(range(1,28))
    a, b = summarize(rows[:18], ['JAX','WIL','VAC'], 100)
    c, d = summarize(rows[18:], ['HAT'], 50)
    print('insufficient' if not (a and c) else 'supported' if b and d else 'failed')
