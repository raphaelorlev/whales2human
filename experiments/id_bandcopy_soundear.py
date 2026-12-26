"""Reapply frozen near thresholds after moving only the query receiver."""
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
sound = runpy.run_path(str(HERE/'id_bandcopy_sound.py'))
DATA, read, write, decode = (sound[k] for k in ('DATA', 'read', 'write', 'decode'))


def decisions(rows):
    near = decode(read(DATA/'near.csv', '971554627355299e2fff600de86c58c3d72a89d99e16e1f24dff6f9a26889143'))
    far = decode(read(DATA/'far.csv', '7cabbeef9cdf65b6b7baeb4d2b4ab57308ef75cada58472be4da6faa6c6f1b9c'))
    ears = {r['encounter']: (r['pair'].split()[0], r['far']) for r in read(
        HERE/'hawaii-codas-encounters.csv', '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66')}
    gates = {(r['method'], r['test']): float(r['threshold']) for r in read(
        HERE/'id-bandcopy-sound-hold-folds.csv', 'c1f1a7b88314e71749ab33e56e22879717c73d9939eca5b7ba5c9fb48ff31320')
        if not r['omitted']}
    for r in rows:
        e, q, m = r['encounter'], r['query'], r['method']
        left, right = ears[e]
        assert left != right
        limit = gates[m, r['date']]
        label = r['label']
        out = dict(method=m, date=r['date'], encounter=e, query=q, near_index=left, far_index=right,
                   category='represented' if label in ('stay', 'turn') else label, label=label,
                   threshold=limit)
        for tag, bank in [('near', near), ('far', far)]:
            if (e, q) not in bank:
                assert tag == 'far'
                out.update(far_score='', far_choice='', far_accept='')
                continue
            x, t = bank[e, q]
            scores = []
            for side in ('recent', 'older'):
                a, b = near[e, r[side]]
                scores.append(sound['corr'](x, a)/.28 + (t @ b)/.08)
            delta = scores[0] - scores[1]
            score = max(scores) if m == 'best' else abs(delta)
            choice = 'older' if delta < -1.5 else 'recent'
            accept = int(score > limit)
            if tag == 'near':
                assert abs(float(r[m])-score) < 1e-10
                assert r['checked'] == choice and int(r['accepted']) == accept
            out[tag+'_score'] = score
            out[tag+'_choice'] = choice
            out[tag+'_accept'] = accept
        yield out


def summary(m, date, category, rows):
    v = [r for r in rows if r['far_accept'] != '']
    result = dict(method=m, date=date, category=category, total=len(rows), common=len(v))
    for k, pair in [('both', (1, 1)), ('near_only', (1, 0)), ('far_only', (0, 1)), ('neither', (0, 0))]:
        result[k] = sum((r['near_accept'], r['far_accept']) == pair for r in v)
    result['flips_both'] = sum(r['near_accept'] and r['far_accept'] and
                               r['near_choice'] != r['far_choice'] for r in v)
    for side in ['near', 'far']:
        result[side+'_represented_correct'] = sum(
            r[side+'_accept'] for r in v if
            (r['label'], r[side+'_choice']) in [('stay', 'recent'), ('turn', 'older')])
    return result


def main():
    rows = read(HERE/'id-bandcopy-sound-hold-queries.csv', '75a68567fc9f6728aad5f6593906a09e34d1377a5a69eeee4977c96d28519d01')
    details = list(decisions(rows))
    results = []
    for m in ['best', 'gap']:
        group = [r for r in details if r['method'] == m]
        assert len(group) == len({(r['encounter'], r['query']) for r in group}) == 235
        assert sum(r['category'] == 'outside' for r in group) == 44
        for day in ['all'] + sorted({r['date'] for r in group}):
            v = [r for r in group if day in ('all', r['date'])]
            for cat in ['all', 'represented', 'outside', 'unresolved']:
                results.append(summary(m, day, cat, [r for r in v if cat in ('all', r['category'])]))
    write('ear-queries', details)
    write('ear-results', results)


if __name__ == '__main__':
    main()
