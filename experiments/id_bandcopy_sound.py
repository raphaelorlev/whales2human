"""Retrospective fixed-gallery check of #3137 on public derived tables."""
import csv
import sys
import hashlib
from collections import defaultdict
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = Path(sys.argv[1])


def read(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with path.open() as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (HERE / f'id-bandcopy-sound-{name}.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def key(r):
    return r['encounter'], r['start']


def gap(q, a):
    return float(q['start']) - float(a['end'])


def distance(a, b):
    return abs(float(a['delay_ms']) - float(b['delay_ms']))


def repeats(t, older):
    for u in reversed(older):
        if t[0] - u[0] > 8:
            break
        delta = t[None, :] - u[:, None]
        need = max(4, min(len(t), len(u)) - 1)
        if any((abs(delta - lag).min(axis=1) <= .003).sum() >= need
               for lag in delta[delta > .02]):
            return True
    return False


def eligible(rows):
    by = defaultdict(list)
    for r in rows:
        by[r['encounter']].append(r)
    likely = [r for r in rows if 'double' not in r['flags'].split()
              and float(r['likely'] or 0) >= .5]
    db = np.percentile([float(r['sharp_db']) for r in likely], 10)
    ms = np.percentile([float(r['delay_sd_ms']) for r in likely], 90)
    for e, v in by.items():
        past, use = [], []
        for r in sorted(v, key=lambda x: float(x['start'])):
            t = float(r['start']) + np.r_[0, np.cumsum(list(map(float, r['gaps_ms'].split())))] / 1000
            flags = set(r['flags'].split())
            clear = float(r['sharp_db'] or 0) >= db and float(r['delay_sd_ms']) <= ms
            if (not flags.intersection({'endfire', 'double', 'turning'})
                    and (clear or float(r['likely'] or 0) >= .5) and not repeats(t, past)):
                use.append(r)
            past.append(t)
        if use and e != '2017-07-19':
            yield e, use


def decode(rows):
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
    out = {}
    for r in rows:
        row = np.array([alphabet.index(c) - 32. for c in r['row']])
        b = np.array([alphabet.index(c) for c in r['tone']])
        t = (b[::2] * 64 + b[1::2] - 2048) * .005
        assert key(r) not in out
        out[key(r)] = row, t / np.linalg.norm(t)
    return out


def corr(x, y):
    x = x[2:-2]
    return max(x @ a / max(np.sqrt((x @ x) * (a @ a)), 1e-9)
               for a in (y[i:i+len(x)] for i in range(5)))


def score(sounds, q, a, b):
    if any(key(x) not in sounds for x in (q, a, b)):
        return None
    (x, t), (y, u), (z, v) = (sounds[key(r)] for r in (q, a, b))
    return corr(x, y) - corr(x, z), t @ u - t @ v


def combined(pair):
    return pair[0] / .28 + pair[1] / .08


def history(v, start, window):
    return sorted((r for r in v if 0 < start - float(r['end']) <= window),
                  key=lambda r: -float(r['end']))


def validate(by, sounds, cases):
    archive = {(r['encounter'], r['call']): r for r in cases}
    n = 0
    for v in by.values():
        for q in v:
            h = history(v, float(q['start']), 300)
            a = next((r for r in h if distance(q, r) <= .3 and gap(q, r) <= 120), None)
            b = next((r for r in h if distance(q, r) >= 1), None)
            if a and b:
                r = archive.pop(key(q))
                assert (a['start'], b['start']) == (r['own_call'], r['other_call'])
                d = score(sounds, q, a, b)
                if d is None:
                    assert not r['score']
                else:
                    n += 1
                    assert [round(d[0], 4), round(d[1], 4), round(combined(d), 3)] == [
                        float(r[k]) for k in ('row', 'tone', 'score')]
    assert not archive and len(cases) == 246 and n == 240


def audit(v, q, sounds, window):
    h = history(v, float(q['start']), window)
    a = h[0] if h else None
    b = next((r for r in h[1:] if distance(a, r) >= 1), None)
    row = dict(window=window, encounter=q['encounter'], date=q['encounter'][:10],
               query=q['start'], recent=a['start'] if a else '', older=b['start'] if b else '',
               label='one' if a else 'none', missing='', score='', sound='', checked='')
    if not b:
        return row
    d = score(sounds, q, a, b)
    if d is None:
        row['missing'] = ' '.join(k for k, r in zip(['query', 'recent', 'older'], (q, a, b))
                                  if key(r) not in sounds)
    else:
        z = combined(d)
        row.update(score=round(z, 8), sound='older' if z < 0 else 'recent' if z > 0 else 'tie',
                   checked='older' if z < -1.5 else 'recent')
    x, y = distance(q, a), distance(q, b)
    row['label'] = ('stay' if x <= .3 and y >= 1 else 'turn' if y <= .3 and x >= 1
                    else 'outside' if min(x, y) >= 1 else 'unresolved')
    return row


def summary(window, group, rows):
    out = dict(window=window, group=group, calls=len(rows))
    for k in ('none', 'one', 'stay', 'turn', 'outside', 'unresolved'):
        out[k] = sum(r['label'] == k for r in rows)
    offered = [r for r in rows if r['sound']]
    out['offers'] = len(offered)
    for k in ('stay', 'turn', 'outside', 'unresolved'):
        subset = [r for r in offered if r['label'] == k]
        out[k+'_offers'] = len(subset)
        for method in ('sound', 'checked'):
            out[k+'_'+method+'_older'] = sum((r[method] == 'older') + .5*(r[method] == 'tie')
                                             for r in subset)
    for method in ('sound', 'checked'):
        out[method+'_correct'] = (out['stay_offers'] - out['stay_'+method+'_older']
                                  + out['turn_'+method+'_older'])
    return out


def main():
    rows = read(HERE/'hawaii-codas.csv', '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0')
    sounds = decode(read(DATA/'near.csv', '971554627355299e2fff600de86c58c3d72a89d99e16e1f24dff6f9a26889143'))
    cases = read(DATA/'every-case.csv', 'a692a83c59cdc6f1c050e1012c920a56d76bae3218a75fbb2fcaa21715c55434')
    by = dict(eligible(rows))
    assert len(by) == 16 and sum(map(len, by.values())) == 744
    validate(by, sounds, cases)
    records, results = [], []
    for window in (120, 300):
        panel = [audit(v, q, sounds, window) for v in by.values() for q in v]
        records.extend(panel)
        results.append(summary(window, 'all', panel))
        for kind in ('encounter', 'date'):
            for value in sorted({r[kind] for r in panel}):
                results.append(summary(window, kind+' '+value, [r for r in panel if r[kind] == value]))
                if kind == 'date':
                    results.append(summary(window, 'omit '+value, [r for r in panel if r[kind] != value]))
    write('queries', records)
    write('results', results)


if __name__ == '__main__':
    main()
