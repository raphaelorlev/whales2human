"""Recalculate #3144 acoustic component gates from the published summaries."""
import argparse
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
BASE = b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
CHANNELS = {
    'near': '971554627355299e2fff600de86c58c3d72a89d99e16e1f24dff6f9a26889143',
    'second-near': '091dd2bc23644a7553b6c7cfd2786b4340e6630fe0574bafca561228f92d4659',
    'far': '7cabbeef9cdf65b6b7baeb4d2b4ab57308ef75cada58472be4da6faa6c6f1b9c',
}


def table(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(path)
    return csv.DictReader(data.decode().splitlines())


def recordings(folder):
    refs = {}
    for rec in table(folder/'hawaii-codas-encounters.csv',
                     '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66'):
        refs[rec['encounter']] = {('field', rec['field_encounter'])}
    for rec in table(folder/'hawaii-codas-minutes.csv',
                     'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8'):
        refs[rec['encounter']].add(('minute', rec['file']))
    return refs


def decode(path, digest):
    mapping = bytes.maketrans(BASE, bytes(range(64)))
    data = {}
    for rec in table(path, digest):
        key = (rec['encounter'], rec['start'])
        assert key not in data
        x, y = [np.frombuffer(rec[k].encode().translate(mapping), np.uint8).astype(float)
                for k in ('row', 'tone')]
        tone = (64*y[0::2]+y[1::2]-2048)/200
        data[key] = (x-32, tone/np.linalg.norm(tone))
    return data


def components(query, previous):
    x, t = query
    y, u = previous
    x = x[2:-2]
    shifts = np.stack([y[i:i+len(x)] for i in range(5)])
    corr = (shifts @ x)/np.maximum(1e-9, np.linalg.norm(shifts, axis=1)*np.linalg.norm(x))
    a, b = np.max(corr)/.28, np.dot(t, u)/.08
    return [a, b, a+b]


def cases(folder, helper):
    data = [decode(folder/(name+'.csv'), digest) for name, digest in CHANNELS.items()]
    resources = recordings(helper)
    for r in table(helper/'id-bandcopy-sound-hold-queries.csv',
                   '75a68567fc9f6728aad5f6593906a09e34d1377a5a69eeee4977c96d28519d01'):
        if (r['method'], r['window']) != ('best', '120'):
            continue
        keys = [(r['encounter'], r[k]) for k in ('query', 'recent', 'older')]
        meta = resources[r['encounter']]
        assert len(meta) >= 2 and all(value for _, value in meta)
        confidence, correct = None, False
        if all(key in src for key in keys for src in data):
            values = np.array([[components(src[keys[0]], src[k]) for k in keys[1:]]
                               for src in data])
            assert np.isfinite(values).all()
            assert abs(float(r['best']) - values[0, :, 2].max()) < 1e-10
            lows = values.min(axis=0)
            prediction = 'turn' if lows[1, 2]-lows[0, 2] > 1.5 else 'stay'
            confidence = lows.max(axis=0)
            correct = prediction == r['label']
        yield r['date'], r['label'], meta, confidence, correct


def evaluate(rows, index, component, omit):
    remaining = [row for row in rows if row[0] != omit]
    total = Counter()
    for day in sorted({r[0] for r in remaining}):
        test = [r for r in remaining if r[0] == day]
        excluded = set().union(*(r[2] for r in test))
        train = sorted(v[index] for d, label, resources, v, _ in remaining
                       if d != day and label == 'outside' and v is not None
                       and excluded.isdisjoint(resources))
        cut = train[-1-len(train)//10] if train else np.inf
        c = Counter(dict(n=len(test), missing=0, represented=0, correct=0,
                         wrong=0, held=0, outside=0, outside_kept=0,
                         unresolved=0, unresolved_kept=0))
        for _, label, _, v, right in test:
            keep = v is not None and v[index] > cut
            c['missing'] += int(v is None)
            if label in ('stay', 'turn'):
                c['represented'] += 1
                c['held' if not keep else 'correct' if right else 'wrong'] += 1
            else:
                c[label] += 1
                c[label+'_kept'] += int(keep)
        total.update(c)
        if not omit:
            yield dict(component=component, omitted='', test=day,
                       training=len(train), cutoff=round(float(cut), 10), **c)
    yield dict(component=component, omitted=omit, test='all', training='', cutoff='', **total)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('tables', type=Path, nargs='?', default=ROOT/'who-called')
    parser.add_argument('helper', type=Path, nargs='?', default=ROOT)
    args = parser.parse_args()
    rows = list(cases(args.tables, args.helper))
    assert Counter(r[1] for r in rows) == dict(stay=96, turn=25, outside=44, unresolved=70)
    output = [record for omitted in ['']+sorted(set(r[0] for r in rows))
              for idx, component in enumerate(('row', 'tone', 'combined'))
              for record in evaluate(rows, idx, component, omitted)]
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)


if __name__ == '__main__':
    main()
