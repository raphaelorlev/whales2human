"""Classify first errors without fitting Weight or reading audio."""
from collections import Counter
import csv
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
DIGEST = '65e6c83655666da0347c2b04871548e677fde332fe8581146a5758bc65224f6e'
CATEGORIES = ('target_ineligible', 'rival_ineligible', 'abstain', 'wrong', 'false_unseeded')
AGES = ('recent', 'stale', 'both')
STEPS = tuple(f'step{i}' for i in range(1, 6))


@lru_cache(None)
def load(path):
    with np.load(path, allow_pickle=False) as data:
        q = data['q']
        starts = {row[-1]: row[:-1].reshape(2, 2).tolist() for row in q}
        assert len(starts) == len(q)
        return data['times'], data['labels'], starts


def invalid(t, j, history):
    ages = [t[j] - t[i] for i in history]
    recent, stale = min(ages) < .05, max(ages) > 2.5
    return 'both' if recent and stale else 'recent' if recent else 'stale' if stale else ''


def classify(root, row):
    if row['site'] == 'repeat':
        path = root/'ble-rep'/(Path(row['filename']).stem+'.npz')
    else:
        path = root/'adeonline-data'/(row['date']+'.npz')
    t, labels, starts = load(path)
    start = int(row['start'])
    history = starts[start].copy()
    ids = [labels[h[0]] for h in history]
    assert ids[0] != ids[1] and all(labels[h[0]] == labels[h[1]] for h in history)
    assert row['masked'] == row['full'] and len(row['truth']) == 5
    counts = Counter(blocks=1, exact=1)
    for step, (target, call) in enumerate(zip(map(int, row['truth']), map(int, row['full']),
                                              strict=True)):
        j = start + step
        assert target == (ids.index(labels[j]) if labels[j] in ids else 6)
        bad = [invalid(t, j, h) for h in history]
        assert step or not any(bad)
        assert call == 6 or (call in (0, 1) and not any(bad))
        counts['unseeded'] += target == 6
        if target != call and counts['exact']:
            counts['exact'] = 0
            counts[STEPS[step]] = 1
            if target == 6:
                category = 'false_unseeded'
            elif bad[target]:
                category = 'target_ineligible'
                counts['target_' + bad[target]] = 1
            elif bad[1-target]:
                category = 'rival_ineligible'
                counts['rival_' + bad[1-target]] = 1
            else:
                category = 'abstain' if call == 6 else 'wrong'
            counts[category] = 1
        elif target == 6 and call != 6:
            counts['later_false'] += 1
        if call != 6:
            history[call] = [j, history[call][0]]
    return counts


def summarize(group, subset, counts):
    fields = ('blocks', 'exact', *CATEGORIES, 'unseeded', 'later_false', *STEPS,
              *(arm+'_'+age for arm in ('target', 'rival') for age in AGES))
    row = dict(group=group, subset=subset, **{k: counts[k] for k in fields})
    row['eligibility'] = sum(counts[k] for k in CATEGORIES[:2])
    row['scoring'] = sum(counts[k] for k in CATEGORIES[2:])
    assert row['eligibility'] + row['scoring'] == sum(counts[k] for k in STEPS)
    assert row['eligibility'] + row['scoring'] + row['exact'] == row['blocks']
    return row


def run(root):
    path = root/'seedmask-blocks.csv'
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Check the local seed-mask replay')
    with path.open() as f:
        rows = list(csv.DictReader(f))
    with (HERE/'id-seedmask-summary.csv').open() as f:
        prior = {r['group']: r for r in csv.DictReader(f) if r['subset'] == 'two'}
    daily = {(r['site'], r['date']): Counter() for r in rows}
    for r in rows:
        if r['k'] == '2':
            daily[r['site'], r['date']].update(classify(root, r))
    for group in ('BLE', 'SAV', 'original', 'repeat'):
        batch = {d: v for (s, d), v in daily.items()
                 if s == group or (group == 'original' and s != 'repeat')}
        total = sum(batch.values(), Counter())
        old = prior[group]
        assert (total['blocks'], total['exact'], total['unseeded'],
                total['false_unseeded'] + total['later_false']) == tuple(
            int(old[k]) for k in ('blocks', 'full_exact', 'unseeded', 'full_false'))
        yield summarize(group, 'all', total)
        for day, c in sorted(batch.items()):
            yield summarize(group, day, c)
            yield summarize(group, 'omit-'+day, total-c)


if __name__ == '__main__':
    out = list(run(Path(sys.argv[1])))
    with (HERE/'id-firstfail-summary.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=out[0], lineterminator='\n')
        w.writeheader()
        w.writerows(out)
