"""Recompute #3137 equally old comparisons from public NOAA-derived summaries."""
import argparse
import csv
import hashlib
import itertools
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
DIGEST = {
    'same-age': 'cd4fe2e4a92c15a3ebfa1e7a2cf3920bc1c0566396547de73a2ffa9a96782736',
    'near': '971554627355299e2fff600de86c58c3d72a89d99e16e1f24dff6f9a26889143',
    'far': '7cabbeef9cdf65b6b7baeb4d2b4ab57308ef75cada58472be4da6faa6c6f1b9c',
    'second-near': '091dd2bc23644a7553b6c7cfd2786b4340e6630fe0574bafca561228f92d4659',
    'hawaii-codas-minutes': 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8',
}
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
METHODS = {'near': ('near', 'near'), 'far': ('far', 'far'),
           'query_far': ('far', 'near'), 'second': ('second-near', 'second-near')}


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


def score(q, a, b):
    p, t = likeness(q, a)
    r, u = likeness(q, b)
    return (p-r)/.28 + (t-u)/.08


def records(root, catalogue):
    files = defaultdict(list)
    for r in read(catalogue, 'hawaii-codas-minutes'):
        files[r['encounter']].append((float(r['start']), float(r['seconds']), r['file']))

    def minute(key):
        e, s = key
        start, length, file = max(x for x in files[e] if x[0] <= float(s))
        assert float(s) < start + length
        return file

    tables = {k: features(read(root, k)) for k in ('near', 'far', 'second-near')}
    seen = set()
    for r in read(root, 'same-age'):
        e = r['encounter']
        q, a, b = [(e, r[k]) for k in ('call', 'own_call', 'other_call')]
        assert q not in seen and e != '2017-07-19'
        seen.add(q)
        f, g, h = map(minute, (q, a, b))
        kind = 'shared' if f in (g, h) else 'refs_only' if g == h else 'distinct'
        z = {}
        for m, (v, w) in METHODS.items():
            if q in tables[v] and a in tables[w] and b in tables[w]:
                z[m] = score(tables[v][q], tables[w][a], tables[w][b])
                assert np.isfinite(z[m])
        assert round(float(z['near']), 3) == float(r['score'])
        assert (z['near'] > 0) == int(r['right'])
        yield e[:10], kind, (a, b), z


def summarize(rows, date, kind):
    common = [(d, pair, z) for d, _, pair, z in rows if len(z) == 4]
    out = dict(date=date, files=kind, total=len(rows), common=len(common),
               pairs=len({p for _, p, _ in common}),
               wrong_all=sum(max(z.values()) <= 0 for _, _, z in common))
    for m in METHODS:
        out[m+'_available'] = sum(m in z for *_, z in rows)
        out[m+'_right'] = sum(z[m] > 0 for _, _, z in common)
        out[m+'_ties'] = sum(z[m] == 0 for _, _, z in common)
        for i, unit in enumerate(('date', 'pair')):
            groups = defaultdict(list)
            for record in common:
                groups[record[i]].append(int(record[-1][m] > 0))
            out[m+'_'+unit] = round(mean(map(mean, groups.values())), 6) if groups else ''
    for a, b in itertools.combinations(METHODS, 2):
        for j, k in enumerate(('both_wrong', 'gain', 'loss', 'both_right')):
            out[a+'_'+b+'_'+k] = sum(2*int(z[a] > 0) + int(z[b] > 0) == j
                                      for _, _, z in common)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('tables', type=Path, nargs='?', default=HERE/'who-called')
    parser.add_argument('catalogue', type=Path, nargs='?', default=HERE)
    args = parser.parse_args()
    rows = list(records(args.tables, args.catalogue))
    assert len(rows) == 116 and sum(z['near'] > 0 for *_, z in rows) == 73
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=summarize(rows, 'all', 'all'), lineterminator='\n')
        writer.writeheader()
        for d in ['all'] + sorted({r[0] for r in rows}):
            for k in ('all', 'shared', 'separate', 'refs_only', 'distinct'):
                subset = [r for r in rows if d in ('all', r[0]) and
                          (k in ('all', r[1]) or (k == 'separate' and r[1] != 'shared'))]
                if subset:
                    writer.writerow(summarize(subset, d, k))


if __name__ == '__main__':
    main()
