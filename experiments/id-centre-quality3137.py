"""Substitute a nonoverlapping same-encounter near vector at test time only."""
from collections import defaultdict, Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np


def helper(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return runpy.run_path(str(path))


def catalogue(folder, vectors):
    minutes = defaultdict(list)
    calls = defaultdict(list)
    with (folder/'hawaii-codas-minutes.csv').open() as f:
        for r in csv.DictReader(f):
            minutes[r['encounter']].append((D(r['start']), r['file'], D(r['seconds'])))
    with (folder/'hawaii-codas.csv').open() as f:
        for r in csv.DictReader(f):
            calls[r['encounter'], r['start']].append(r)
    result = defaultdict(dict)
    for (e, k), records in calls.items():
        if len(records) != 1 or (e, k) not in vectors:
            continue
        r = records[0]
        names = ('level_db', 'noise_db', 'sharp_db', 'clicks')
        if not all(r[j] for j in (*names, 'end')):
            continue
        start, end = D(k), D(r['end'])
        quality = tuple(D(r[j]) for j in names)
        if not all(x.is_finite() for x in (*quality, start, end)):
            continue
        minute = max((m for m in minutes[e] if m[0] <= start < m[0]+m[2]), default=None)
        if minute and start <= end:
            result[e][k] = (start, end, minute[:2], quality)
    return result


def substitute(r, calls, vectors, similarity):
    e = r['encounter']
    q, a, b = [r[k] for k in ('query', 'recent', 'older')]
    triplet = [calls[k] for k in (q, a, b)]
    t, _, minute, quality = triplet[0]
    assert np.array_equal(r['x'][7:11], np.array(quality, float))
    choices = []
    for key, (start, end, m, values) in calls.items():
        if any(start <= hi and end >= lo for lo, hi, *_ in triplet):
            continue
        d2 = sum((x-y)**2 for x, y in zip(quality, values))
        choices.append((m != minute, d2, start, key))
    if not choices:
        return None
    other, d2, start, key = min(choices)
    assert key not in (q, a, b)

    def scores(k):
        x, y = [similarity(vectors[e, k], vectors[e, ref]) for ref in (a, b)]
        return max(x, y), abs(x-y)

    x = r['x'].copy()
    assert np.max(abs(x[-2:]-scores(q))) < 1e-12
    x[-2:] = scores(key)
    return dict(r, x=x, donor=(e, key), same=not other, later=start > t, dist=float(d2.sqrt()))


def evaluate(tables, folder, driver):
    model = helper(driver, '01a92dce636a9a7418d7849ee7f55b82658d2cc67a180b739849267c6a4c3636')
    audio = helper(folder/'id-bandcopy-agree3137.py',
                   '1478f75fe43400d0f0e066f3a270b27a8125f32d70fd60fb5a291f656bd2a213')
    rows = model['load'](folder)
    vectors = audio['features'](audio['read'](tables, 'near'))
    calls = catalogue(folder, vectors)
    output = []
    for field in sorted({r['field'] for r in rows}):
        train, test = model['split'](rows, field)
        assert train
        decoys = []
        for i, r in enumerate(test):
            alt = substitute(r, calls[r['encounter']], vectors, audio['similarity'])
            if alt:
                decoys.append(dict(alt, original=i))
        p = model['fit'](train, test + decoys)
        for j, r in enumerate(decoys, len(test)):
            i = r['original']
            assert abs(p['quality'][i]-p['quality'][j]) < 1e-12
            output.append(dict(r, quality=p['quality'][i], real=p['sound'][i], decoy=p['sound'][j]))
    return rows, output


def summary(scope, subset, base, pairs):
    matched = [r for r in pairs if subset == 'all' or r['same']]
    scored = [r for r in matched if r['y'] is not None]
    counts = Counter(r['donor'] for r in matched)
    out = dict(scope=scope, subset=subset, queries=len(base),
               resolved=sum(r['y'] is not None for r in base), matched=len(matched),
               donors=len(counts), max_uses=max(counts.values(), default=0),
               later=sum(r['later'] for r in matched), scored=len(scored),
               scored_donors=len({r['donor'] for r in scored}),
               outside=sum(r['y'] for r in scored))
    values = {}
    if scored:
        values['distance'] = np.mean([r['dist'] for r in scored])
        for name in ('quality', 'real', 'decoy'):
            values[name] = np.mean([-np.log(r[name]) if r['y'] else -np.log1p(-r[name])
                                    for r in scored])
        values['gain'] = values['decoy'] - values['real']
    for name in ('distance', 'quality', 'real', 'decoy', 'gain'):
        out[name] = format(values[name], '.6f') if scored else ''
    return out


if __name__ == '__main__':
    folder = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    driver = Path(sys.argv[3]) if len(sys.argv)>3 else folder/'id-bandcopy-quality3137.py'
    rows, pairs = evaluate(Path(sys.argv[1]), folder, driver)
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        fields = sorted({r['field'] for r in rows})
        for subset in ('all', 'same_minute'):
            total = summary('all', subset, rows, pairs)
            if subset == 'all':
                writer = csv.DictWriter(f, fieldnames=total, lineterminator='\n')
                writer.writeheader()
            writer.writerow(total)
            for field in fields:
                for omit in (False, True):
                    scope = ('without_' if omit else '') + field
                    groups = [[r for r in g if (r['field'] == field) != omit] for g in (rows, pairs)]
                    writer.writerow(summary(scope, subset, *groups))
