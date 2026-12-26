"""Held-date gates for the archived fixed-bearing sound panel."""
from collections import defaultdict
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
sound = runpy.run_path(str(HERE/'id_bandcopy_sound.py'))
DATA, read, write = (sound[k] for k in ('DATA', 'read', 'write'))


def panel():
    v = sound['decode'](read(DATA/'near.csv', '971554627355299e2fff600de86c58c3d72a89d99e16e1f24dff6f9a26889143'))
    rows = read(HERE/'id-bandcopy-sound-queries.csv', '744065f10beb8463b29f66a43802d3421369c9584dc99bd3be6f2cb53544013d')
    for r in rows:
        if r['window'] != '120' or not r['sound']:
            continue
        x, t = v[r['encounter'], r['query']]
        scores = []
        for side in ('recent', 'older'):
            a, b = v[r['encounter'], r[side]]
            scores.append(sound['corr'](x, a)/.28 + (t @ b)/.08)
        delta = scores[0] - scores[1]
        assert abs(delta - float(r['score'])) < 5.1e-9
        assert r['sound'] == ('recent' if delta > 0 else 'older')
        assert r['checked'] == ('older' if delta < -1.5 else 'recent')
        yield dict(r, best=max(scores), gap=abs(delta))


def resources(rows):
    fields = {r['encounter']: r['field_encounter'] for r in read(
        HERE/'hawaii-codas-encounters.csv', '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66')}
    files = defaultdict(set)
    for r in read(HERE/'hawaii-codas-minutes.csv', 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8'):
        files[r['encounter']].add(r['file'])
    out = {}
    for e in {r['encounter'] for r in rows}:
        assert fields[e] and files[e] and '' not in files[e]
        out[e] = files[e] | {'field '+fields[e]}
    return out


def evaluate(rows, metadata, method, omit):
    folds, decisions = [], []
    for day in sorted({r['date'] for r in rows} - {omit}):
        test = [r for r in rows if r['date'] == day]
        forbid = set.union(*(metadata[r['encounter']] for r in test))
        candidates = [r for r in rows if r['date'] not in (omit, day) and r['label'] == 'outside']
        train = [r for r in candidates if not metadata[r['encounter']] & forbid]
        assert all(not metadata[r['encounter']] & forbid for r in train)
        scores = sorted(r[method] for r in train)
        threshold = scores[(9*len(scores)+9)//10-1] if scores else float('inf')
        assert 10*sum(s > threshold for s in scores) <= len(scores)
        folds.append(dict(method=method, omitted=omit, test=day,
                          removed=len(candidates)-len(train), n=len(scores),
                          dates=len({r['date'] for r in train}),
                          fields=len({x for r in train for x in metadata[r['encounter']] if x.startswith('field ')}),
                          threshold=threshold))
        for r in test:
            decisions.append(dict(r, method=method, accepted=int(r[method] > threshold)))
    return folds, decisions


def summary(method, group, rows):
    out = dict(method=method, group=group, n=len(rows), accepted=sum(r['accepted'] for r in rows))
    for k in ('stay', 'turn', 'outside', 'unresolved'):
        subset = [r for r in rows if r['label'] == k]
        out[k] = len(subset)
        out[k+'_kept'] = sum(r['accepted'] for r in subset)
    rep = out['stay'] + out['turn']
    kept = out['stay_kept'] + out['turn_kept']
    out['held_represented'] = rep - kept
    for m in ['checked', 'sound']:
        correct = sum(r['accepted'] for r in rows if
                      (r['label'], r[m]) in [('stay', 'recent'), ('turn', 'older')])
        out[m+'_correct'] = correct
        out[m+'_wrong_represented'] = kept - correct
    return out


def main():
    rows = list(panel())
    assert len(rows) == 235
    meta = resources(rows)
    folds, details, results = [], [], []
    for method in ('best', 'gap'):
        for omit in [''] + sorted({r['date'] for r in rows}):
            f, d = evaluate(rows, meta, method, omit)
            folds.extend(f)
            results.append(summary(method, 'omit '+omit if omit else 'all', d))
            if not omit:
                details.extend(d)
                for day in sorted({r['date'] for r in d}):
                    results.append(summary(method, day, [r for r in d if r['date'] == day]))
    write('hold-folds', folds)
    write('hold-queries', details)
    write('hold-results', results)


if __name__ == '__main__':
    main()
