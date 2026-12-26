"""T-3148. Run on the S19A CSV. Optional --rows prints every prediction."""
from collections import Counter, defaultdict
from itertools import pairwise
from math import log
from pathlib import Path
from statistics import mean
import runpy
import sys

parent = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'omnibus_form.py'))
records = parent['read'](sys.argv[1])
parent['mark_disputed'](records)


def select(margin):
    counts = Counter()
    sample = []
    for (tag, rec), calls in records.items():
        if tag not in parent['DEV']:
            continue
        counts['records'] += 1
        counts['rows'] += len(calls)
        focal = [c for c in calls if c['focal']]
        counts['focal'] += len(focal)
        group = []
        for p, b in pairwise(focal):
            gap = b['start'] - p['end']
            if not 0 < gap <= 30:
                counts['gap'] += 1
                continue
            if p['disputed'] or b['disputed']:
                counts['dispute'] += 1
                continue
            prefix = b['ici'][:4]
            if len(prefix) < 4 or min(prefix) <= 0:
                counts['prefix'] += 1
                continue
            a = max((c for c in calls if not c['focal'] and
                     p['end'] < c['start'] and c['end'] < b['start']),
                    key=lambda c: (c['end'], c['row']), default=None)
            if not a or b['start'] - a['end'] < margin:
                counts['margin' if a else 'no_A'] += 1
                continue
            x = [log(v) for v in prefix + [gap]] + [p['n'] >= 6]
            group.append(dict(group=(tag, rec), day=b['date'], row=b['row'], a=a['row'],
                              x=x, cue=int(a['n'] >= 6), y=int(b['n'] >= 6)))
        for i, case in enumerate(group):
            case['control'] = group[i-1]['cue']
            counts['changed'] += case['cue'] != case['control']
        counts['used_records'] += bool(group)
        sample.extend(group)
    print(margin, counts, len(sample))
    return sample


def score(sample, omit=None):
    losses = defaultdict(list)
    errors = Counter()
    for b in sample:
        if b['day'] == omit:
            continue
        pool = [(sum((u-v)**2 for u, v in zip(b['x'], t['x'])), t)
                for t in sample if t['day'] not in (omit, b['day'])]
        probs = [0]
        for key in (None, 'cue', 'control'):
            ranked = sorted((d + (key is not None and b[key] != t[key]),
                             t['row'], t['y']) for d, t in pool)
            probs.append(mean(y for _, _, y in ranked[:15]))
        losses[b['day']].append([(p-b['y'])**2 for p in probs])
        if not omit:
            errors.update(i for i, p in enumerate(probs) if (p >= .5) != b['y'])
            if '--rows' in sys.argv:
                print(b['day'], b['row'], b['a'], b['cue'], b['control'],
                      b['y'], *probs, 'miss' if (probs[2] >= .5) != b['y'] else 'hit')
    dates = []
    for day, rows in sorted(losses.items()):
        dates.append(list(map(mean, zip(*rows))))
        if not omit:
            print(day, len(rows), sum(r[0] for r in rows),
                  *[round(v, 6) for v in dates[-1]])
    avg = list(map(mean, zip(*dates)))
    if not omit:
        print('mean', avg, 'misses', errors)
    return avg[1]-avg[2]


if __name__ == "__main__":
    for margin in (0, .5):
        cases = select(margin)
        print(Counter((b['cue'], b['y']) for b in cases))
        print('gain', score(cases))
        for day in sorted({b['day'] for b in cases}):
            print('without', day, score(cases, day))
