"""Reduce the 64 paired surveys and 64 artificial controls. Standard library only."""
import argparse
import csv
from math import isfinite, sqrt
from pathlib import Path
from statistics import mean, median


def read(path, scenario, first, settings):
    data = {}
    with path.open() as f:
        for r in csv.DictReader(f):
            key = (int(r['seed']), r[scenario], float(r['ms']))
            if key in data:
                raise ValueError(f'Duplicate {key}')
            values = {k: float(r[k]) for k in ('n', 'weeks', 'gain', 'known', 'pairs', 'support', 'pass')}
            if scenario == 'loss':
                values.update({k: float(r[k]) for k in ('median_minus_phase', 'lower')})
            if not all(map(isfinite, values.values())) or not 0 <= values['pass'] <= values['support'] <= 1:
                raise ValueError(f'Malformed result {key}')
            data[key] = values
    seeds = range(first, first+64)
    if set(data) != {(i, arm, x) for i in seeds for arm, x in settings}:
        raise ValueError('Expected every seed and condition exactly once')
    for i in seeds:
        if len({data[i, arm, x]['pairs'] for arm, x in settings}) != 1:
            raise ValueError('Pair count changed within trial')
    return {(arm, x): [data[i, arm, x] for i in seeds] for arm, x in settings}


def wilson(n, count=64, z=1.96):
    m = n + z*z/2
    half = z * sqrt(n * (1-n/count) + z*z/4)
    return f'{max(0, m-half)/(count+z*z):.3f}–{min(count+z*z, m+half)/(count+z*z):.3f}'


def report(data):
    print('condition    ms     n (min/median/max)   weeks   gain   known   >=1 support pass  Wilson95')
    for (arm, x), trials in data.items():
        n = [int(r['n']) for r in trials]
        count = f'{min(n)}/{median(n):g}/{max(n)}'
        weeks = median(r['weeks'] for r in trials)
        avg = mean(r['gain'] for r in trials)
        ideal = mean(r['known'] for r in trials)
        saved = sum(r['gain'] >= 1 for r in trials)
        support, passed = [int(sum(r[k] for r in trials)) for k in ('support', 'pass')]
        print(f'{arm:10} {x:4g} {count:>19} {weeks:7g} {avg:7.2f} {ideal:7.2f} {saved:5} {support:6} {passed:4}  {wilson(passed)}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('surveys', type=Path)
    parser.add_argument('controls', type=Path)
    args = parser.parse_args()
    trials = read(args.surveys, 'mode', 357400, [('zero', 0), ('target', 2.2), ('move', 2.2),
                  ('target', 10), ('move', 10), ('delay', 10), ('mask', 0), ('mask', 10)])
    positive = read(args.controls, 'loss', 357500,
                    [(str(loss), x) for loss in (0, .05, .1, .2) for x in (0, 2.2, 10)])
    pairs = [int(r['pairs']) for r in trials['zero', 0]]
    print('Different-week pairs per survey', min(pairs), 'to', max(pairs))
    report(trials)
    for x in (2.2, 10):
        d = [u['gain']-v['gain'] for u, v in zip(trials['move', x], trials['target', x])]
        print(f'{x} ms moving minus target-only mean {mean(d):+.2f} median {median(d):+.2f}, moving better {sum(v > 0 for v in d)}/64')
    print('Artificial control, condition = probability of mark loss')
    report(positive)
    for loss in (0, .05, .1):
        rows = positive[str(loss), 10]
        print('10 ms with loss', loss, 'failed vs median', sum(r['median_minus_phase'] <= 0 for r in rows),
              'nonpositive lower endpoint', sum(r['lower'] <= 0 for r in rows))


if __name__ == '__main__':
    main()
