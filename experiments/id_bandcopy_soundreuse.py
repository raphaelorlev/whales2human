"""Count dependence between fixed triples through nominal near-receiver samples."""
import runpy
import sys
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = Path(sys.argv[1])
s = runpy.run_path(str(HERE/'id_bandcopy_sound.py'))
read, write = s['read'], s['write']


def archive(name, digest):
    path = HERE/name
    return read(path if path.exists() else DATA/name, digest)


catalog = archive('hawaii-codas.csv', '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0')
index = {s['key'](r): r for r in catalog}
ears = {r['encounter']: r['pair'].split()[0] for r in archive(
    'hawaii-codas-encounters.csv', '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66')}
minutes = defaultdict(list)
for r in archive('hawaii-codas-minutes.csv', 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8'):
    minutes[r['encounter']].append((float(r['start']), r['file']))
near = s['decode'](read(DATA/'near.csv', '971554627355299e2fff600de86c58c3d72a89d99e16e1f24dff6f9a26889143'))


@lru_cache(None)
def location(key):
    e, start = key
    t = float(start)
    a, f = max(m for m in minutes[e] if m[0] <= t)
    times = t - a + np.r_[0, np.cumsum([float(g) for g in index[key]['gaps_ms'].split()])] / 1e3
    return f, ears[e], tuple(round((u - .03)*500000) for u in times)


@lru_cache(None)
def relation(x, y):
    f, ear, a = location(x)
    g, other, b = location(y)
    if f != g:
        return frozenset()
    flags = {'file'}
    if ear == other:
        if x == y:
            flags.add('repeat')
        gap = min(abs(i-j) for i in a for j in b)
        if gap < 25000:
            flags.add('window')
            if x != y:
                flags.add('distinct_window')
                if gap <= 1000:
                    flags.add('close')
                if gap == 0:
                    flags.add('equal')
    return frozenset(flags)


def triple(i, keys, truth, score):
    q, a, b = (index[k] for k in keys)
    delta = s['combined'](s['score'](near, q, a, b))
    assert abs(delta-score) < .000501
    flags = set().union(*(relation(x, y) for x, y in combinations(keys, 2)))
    return dict(i=i, keys=keys, day=keys[0][0][:10], t=float(keys[0][1]), internal=flags,
                same=any('file' in relation(keys[0], k) for k in keys[1:]),
                last=int(truth), checked=int((delta >= -1.5) == truth))


def panels():
    rows = read(DATA/'every-case.csv', 'a692a83c59cdc6f1c050e1012c920a56d76bae3218a75fbb2fcaa21715c55434')
    original = []
    for i, r in enumerate(rows):
        if r['score']:
            stay = r['turn'] == '0'
            cols = ['own_call', 'other_call'] if stay else ['other_call', 'own_call']
            keys = tuple((r['encounter'], r[k]) for k in ['call'] + cols)
            original.append(triple(i, keys, stay, float(r['score'])*(1 if stay else -1)))
    rows = read(HERE/'id-bandcopy-sound-queries.csv', '744065f10beb8463b29f66a43802d3421369c9584dc99bd3be6f2cb53544013d')
    fixed = []
    for i, r in enumerate(rows):
        if r['window'] == '120' and r['label'] in ('stay', 'turn') and r['checked']:
            keys = tuple((r['encounter'], r[k]) for k in ('query', 'recent', 'older'))
            fixed.append(triple(i, keys, r['label'] == 'stay', float(r['score'])))
    assert (len(original), len(fixed)) == (240, 121)
    return [('original', original), ('fixed', fixed)]


def components(rows, edges, kind):
    remaining = {r['i']: r for r in rows}
    links = defaultdict(set)
    for (i, j), flags in edges.items():
        if kind in flags and i in remaining and j in remaining:
            links[i].add(j)
            links[j].add(i)
    while remaining:
        queue = {next(iter(remaining))}
        group = []
        while queue:
            i = queue.pop()
            group.append(remaining.pop(i))
            queue.update(links[i] & remaining.keys())
        assert len({r['day'] for r in group}) == 1
        yield sorted(group, key=lambda r: (r['t'], r['keys'][0][0], r['i']))


def summary(panel, subset, method, label, groups):
    entries = [r for g in groups for r in g]
    dates = sorted({r['day'] for r in entries})
    out = dict(panel=panel, subset=subset, method=method, sample=label, n=len(entries),
               days=len(dates), components=len(groups), largest=max(map(len, groups), default=0),
               wins=sum(r['checked'] > r['last'] for r in entries),
               losses=sum(r['checked'] < r['last'] for r in entries))
    for k in ('last', 'checked'):
        out[k] = sum(r[k] for r in entries)
        out[k+'_balanced'] = mean(mean(mean(r[k] for r in g) for g in groups if g[0]['day'] == d)
                                  for d in dates) if dates else ''
    out['gain'] = out['checked_balanced'] - out['last_balanced'] if dates else ''
    return out


def main():
    audit, counts, members = [], [], []
    for panel, rows in panels():
        edges = {(a['i'], b['i']): set().union(*(relation(x, y) for x, y in product(a['keys'], b['keys'])))
                 for a, b in combinations(rows, 2)}
        for flag in ('repeat', 'equal', 'close', 'distinct_window', 'window', 'file'):
            pairs = [k for k, v in edges.items() if flag in v]
            audit.append(dict(panel=panel, flag=flag, internal=sum(flag in r['internal'] for r in rows),
                              between_pairs=len(pairs), involved=len(set().union(*pairs))))
        clean = [r for r in rows if 'window' not in r['internal']]
        for subset, data in [('all', rows), ('clean', clean), ('same', [r for r in clean if r['same']]),
                             ('different', [r for r in clean if not r['same']])]:
            grouped = list(components(data, edges, 'window'))
            for g in grouped:
                for r in g:
                    members.append(dict(panel=panel, subset=subset, component=g[0]['i'], row=r['i'],
                                        encounter=r['keys'][0][0], query=r['keys'][0][1],
                                        internal=' '.join(sorted(r['internal'])), same_file=int(r['same']),
                                        recent_file=int(location(r["keys"][0])[0] == location(r["keys"][1])[0]),
                                        older_file=int(location(r["keys"][0])[0] == location(r["keys"][2])[0]),
                                        last=r['last'], checked=r['checked']))
            for method, groups in [('window', grouped), ('first', [g[:1] for g in grouped]),
                                   ('isolated', [g for g in grouped if len(g) == 1]),
                                   ('file', list(components(data, edges, 'file')))]:
                counts.append(summary(panel, subset, method, 'all', groups))
                for day in sorted({r['day'] for r in data}):
                    for omit in (False, True):
                        selected = [g for g in groups if (g[0]['day'] == day) != omit]
                        counts.append(summary(panel, subset, method, ('omit ' if omit else '')+day, selected))
    write('reuse-audit', audit)
    write('reuse-results', counts)
    write('reuse-members', members)


if __name__ == '__main__':
    main()
