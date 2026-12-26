"""Paired effects, keeping all overlapping histories together by recording pair."""
import argparse
from collections import defaultdict
import csv
from math import comb, isclose
from pathlib import Path

import numpy as np

SITES = ('JAX', 'WIL', 'VAC')
COUNTS = ('marks', 'solo', 'used', 'kept', 'histories', 'intact')


def load(path):
    data = defaultdict(lambda: defaultdict(list))
    with path.open() as f:
        for r in csv.DictReader(f):
            for k in COUNTS:
                r[k] = int(r[k])
            for k in ('uniform', 'level', 'block', 'both'):
                r[k] = float(r[k])
            if not (r['marks'] >= r['solo'] >= r['used'] >= r['kept'] >= 0
                    and r['histories'] >= r['intact'] >= 0):
                raise ValueError(r)
            if r['histories']:
                expected = r['histories'] * comb(r['kept'], 6) / comb(r['used'], 6)
                if not isclose(expected, r['uniform'], abs_tol=1e-9):
                    raise ValueError('Uniform count does not reproduce')
            data[r['mode']][int(r['pair'])].append(r)
    if set(data) != {'main', 'equal', 'time', 'far'}:
        raise ValueError('Missing control')
    for pairs in data.values():
        if set(pairs) != set(range(1, 19)) or any(len(pair) != 2 for pair in pairs.values()):
            raise ValueError('Wrong pair count')
    return data


def compare(data, mode, rule='uniform'):
    pairs = data[mode]
    effects, rates, informative = {}, [], 0
    for i, pair in sorted(pairs.items()):
        if not all(r['histories'] for r in pair):
            continue
        observed, reference = [np.mean([100 * r[k]/r['histories'] for r in pair])
                               for k in ('intact', rule)]
        rates.append((observed, reference))
        informative += any(0 < r['kept'] < r['used'] for r in pair)
        site = pair[0]['recorder'][:3]
        effects[i] = (site, observed - reference)
        if mode == 'main' and rule == 'uniform':
            print(f'{i:2} {site} {observed:8.3f} {reference:8.3f} {observed-reference:+8.3f}')
    totals = [sum(r[k] for p in pairs.values() for r in p) for k in COUNTS]
    if not rates:
        print(mode, rule, 'no complete pair')
        return False
    obs, exp = np.mean(rates, axis=0)
    v = np.array([x[1] for x in effects.values()])
    by_site = {s: np.array([x for place, x in effects.values() if place == s]) for s in SITES}
    print(f'{mode:6} {rule:7} n={len(effects)} varied={informative} totals', *totals)
    print(f'  observed {obs:.4f} expected {exp:.4f} excess {obs-exp:+.4f} pp',
          'positive/negative/tie', sum(v > 1e-8), sum(v < -1e-8), sum(abs(v) <= 1e-8))
    if len(effects) != 18:
        return False
    rng = np.random.default_rng(357426)
    estimates = np.zeros(19999)
    for group in by_site.values():
        if len(group) != 6:
            raise ValueError('Check stations')
        estimates += rng.choice(group, size=(19999, 6)).mean(axis=1) / 3
    lo, hi = np.percentile(estimates, [2.5, 97.5])
    sites = np.array([g.mean() for g in by_site.values()])
    leave = (v.sum() - v) / 17
    drop = (sites.sum() - sites) / 2
    print(f'  95% {lo:+.4f} to {hi:+.4f}, omit pair {leave.min():+.4f} to {leave.max():+.4f}')
    print('  JAX WIL VAC', *(f'{x:+.4f}' for x in sites), 'omit each', *(f'{x:+.4f}' for x in drop))
    return (totals[0] == 4829 and totals[1] >= .95*4829 and informative >= 12,
            obs-exp >= 5 and lo > 0 and min(sites) > 0 and min(leave) > 0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('path', type=Path, nargs='?', default=Path(__file__).with_name('counts.csv'))
    data = load(p.parse_args().path)
    print('pair site observed uniform excess (percentages and percentage points)')
    print('totals: all marks, confirmed solo, contributing, kept, histories, intact')
    result = compare(data, 'main')
    print('Insufficient' if not result or not result[0] else 'Supported' if result[1] else 'Failed')
    for key in ('level', 'block', 'both'):
        compare(data, 'main', key)
    for mode in ('equal', 'time', 'far'):
        compare(data, mode)


if __name__ == '__main__':
    main()
