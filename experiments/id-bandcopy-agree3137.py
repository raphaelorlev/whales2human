"""Compare minimum absolute similarity with single readings on #3144."""
import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DIGEST = {
    'near': '971554627355299e2fff600de86c58c3d72a89d99e16e1f24dff6f9a26889143',
    'far': '7cabbeef9cdf65b6b7baeb4d2b4ab57308ef75cada58472be4da6faa6c6f1b9c',
    'second-near': '091dd2bc23644a7553b6c7cfd2786b4340e6630fe0574bafca561228f92d4659',
    'hawaii-codas-minutes': 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8',
}
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
DIGEST.update({
    'id-bandcopy-sound-hold-queries': '75a68567fc9f6728aad5f6593906a09e34d1377a5a69eeee4977c96d28519d01',
    'hawaii-codas-encounters': '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
})
SINGLE = ('near', 'far', 'second-near')


def read(root, name):
    f = root / (name + '.csv')
    if hashlib.sha256(f.read_bytes()).hexdigest() != DIGEST[name]:
        raise ValueError(f)
    return list(csv.DictReader(f.read_text().splitlines()))


def features(rows):
    out = {}
    for r in rows:
        key = r['encounter'], r['start']
        assert key not in out
        row, code = (np.array(list(map(ALPHABET.index, r[k])), float)
                     for k in ('row', 'tone'))
        tone = (code.reshape(-1, 2) @ [64, 1] - 2048) * .005
        out[key] = row - 32, tone / np.linalg.norm(tone)
    return out


def likeness(q, ref):
    x = q[0][2:-2]
    slices = np.lib.stride_tricks.sliding_window_view(ref[0], len(x))
    assert len(slices) == 5
    return (max((x @ y) / max(np.sqrt((x @ x)*(y @ y)), 1e-9) for y in slices),
            q[1] @ ref[1])


def similarity(q, ref):
    row, tone = likeness(q, ref)
    return float(row/.28 + tone/.08)


def load(tables, helpers):
    vectors = {m: features(read(Path(tables), m)) for m in SINGLE}
    rows = [r for r in read(Path(helpers), 'id-bandcopy-sound-hold-queries')
            if r['method'] == 'best' and r['window'] == '120']
    assert len(rows) == len({(r['encounter'], r['query']) for r in rows}) == 235
    for r in rows:
        keys = [(r['encounter'], r[k]) for k in ('query', 'recent', 'older')]
        s = r['scores'] = {}
        for m, table in vectors.items():
            s[m] = (tuple(similarity(table[keys[0]], table[k]) for k in keys[1:])
                    if all(k in table for k in keys) else None)
        s['agree'] = (tuple(map(min, zip(*s.values()))) if all(s.values()) else None)
        assert abs(max(s['near']) - float(r['best'])) < 1e-12
        assert abs(s['near'][0] - s['near'][1] - float(r['score'])) < 5.1e-9
    fields = {r['encounter']: r['field_encounter']
              for r in read(Path(helpers), 'hawaii-codas-encounters')}
    files = defaultdict(set)
    for r in read(Path(helpers), 'hawaii-codas-minutes'):
        files[r['encounter']].add(r['file'])
    metadata = {}
    for e in {r['encounter'] for r in rows}:
        assert fields[e] and files[e] and '' not in files[e]
        metadata[e] = files[e] | {'field '+fields[e]}
    return rows, metadata


def evaluate(rows, metadata, method, omit=None):
    folds = {}
    for d in sorted({r['date'] for r in rows} - {omit}):
        forbid = set.union(*(metadata[r['encounter']] for r in rows if r['date'] == d))
        train = [r for r in rows if r['date'] not in (omit, d) and r['label'] == 'outside'
                 and not metadata[r['encounter']] & forbid and r['scores'][method]]
        values = sorted(max(r['scores'][method]) for r in train)
        n = len(values)
        cut = values[(9*n+9)//10-1] if n else float('inf')
        assert 10*sum(x > cut for x in values) <= n
        folds[d] = cut, n
    out = []
    for r in rows:
        if r['date'] == omit:
            continue
        cut, n = folds[r['date']]
        s = r['scores'][method]
        best = max(s) if s else None
        checked = ('older' if s[0]-s[1] < -1.5 else 'recent') if s else None
        accepted = best is not None and best > cut
        if method == 'near' and omit is None:
            assert checked == r['checked'] and accepted == bool(int(r['accepted']))
        out.append(dict(r, method=method, cut=cut, train_n=n, best=best,
                        checked=checked, accepted=accepted))
    return out


def summarize(rows, method, test='all', omit=''):
    by_day = test != 'all'
    out = dict(method=method, omitted=omit, test=test, n=len(rows),
               train_n=rows[0]['train_n'] if by_day else '',
               cut=rows[0]['cut'] if by_day else '',
               missing=sum(r['best'] is None for r in rows),
               accepted=sum(r['accepted'] for r in rows))
    for label in ('stay', 'turn', 'outside', 'unresolved'):
        subset = [r for r in rows if r['label'] == label]
        out[label] = len(subset)
        out[label+'_kept'] = sum(r['accepted'] for r in subset)
    out['represented'] = out['stay'] + out['turn']
    kept = out['stay_kept'] + out['turn_kept']
    out['correct'] = sum(r['accepted'] for r in rows if (r['label'], r['checked'])
                         in [('stay', 'recent'), ('turn', 'older')])
    out['wrong'] = kept-out['correct']
    out['held'] = out['represented']-kept
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('tables', type=Path, nargs='?', default=HERE/'who-called')
    parser.add_argument('helpers', type=Path, nargs='?', default=HERE)
    args = parser.parse_args()
    rows, meta = load(args.tables, args.helpers)
    days = sorted({r['date'] for r in rows})
    results = []
    for method in (*SINGLE, 'agree'):
        scored = evaluate(rows, meta, method)
        full = summarize(scored, method)
        assert (full['represented'], full['outside'], full['unresolved']) == (121, 44, 70)
        results.append(full)
        for day in days:
            results.append(summarize([r for r in scored if r['date'] == day], method, day))
            results.append(summarize(evaluate(rows, meta, method, day), method, omit=day))
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=results[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)


if __name__ == '__main__':
    main()
