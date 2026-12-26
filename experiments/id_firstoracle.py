"""Two-seed perfect-block ceiling. Only read cached timing and label arrays."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent


def check(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected file version: {path.name}')


def table(path, digest):
    check(path, digest)
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def ceiling(t, labels, row):
    start = int(row['start'])
    truth, observed = row['truth'], row['full']
    assert observed == row['masked'] and len(observed) == len(truth) == 5
    past = defaultdict(list)
    for i, label in enumerate(labels[:start]):
        past[label].append(i)
    seeds = sorted(((ii[-1], ii[-2], key) for key, ii in past.items()
                    if len(ii) >= 2 and t[start]-t[ii[-1]] >= .05
                    and t[start]-t[ii[-2]] <= 2.5), reverse=True)
    assert len(seeds) == 2
    ids = {key: str(i) for i, (_, _, key) in enumerate(seeds)}
    assert ''.join(ids.get(k, '6') for k in labels[start:start+5]) == truth
    history = [[a, b] for a, b, _ in seeds]
    error = next((i for i in range(5) if observed[i] != truth[i]), 5)
    counts = Counter(blocks=1, exact=int(error == 5))
    for step, y in enumerate(truth):
        j = start + step
        valid = [all(.05 <= t[j]-t[h] <= 2.5 for h in track) for track in history]
        if y == '6':
            counts['optional_hold' if all(valid) else 'forced_hold'] += 1
        elif all(valid):
            history[int(y)] = [j, history[int(y)][0]]
        else:
            assert error <= step
            counts['rival' if valid[int(y)] else 'target'] += 1
            counts['earlier_error'] += int(error < step)
            counts['blocked'] += 1
            break
    else:
        counts['feasible'] += 1
        # Post-result split by the observed first mistake on feasible blocks.
        if error < 5:
            counts['feasible_hold_error' if observed[error] == '6'
                   else 'feasible_issue_error'] += 1
        counts['holds_only'] += int(truth == '66666')
        counts['with_hold'] += int('6' in truth)
        counts['exact_with_hold'] += int('6' in truth and error == 5)
    return counts


def audit(root):
    cache = {r['name']: r['sha256'] for r in table(HERE/'id-bandcopy-adeondays-cache.csv',
        'b53e635e18e32a9e8f66bad2667fc6f1c1b4b4c2216c908b2a6bcb5df7358583')}
    inventory = {r['day']: r for r in table(HERE/'id-bandcopy-adeondays-inventory.csv',
        '71297d5906f1af86cb84c261df96d4dabd4036456280e6963fc426fc68a8dea2')}
    rows = table(root/'seedmask-blocks.csv',
        '65e6c83655666da0347c2b04871548e677fde332fe8581146a5758bc65224f6e')
    groups = defaultdict(list)
    for row in rows:
        if row['k'] == '2':
            groups[row['site'], row['date'], row['filename']].append(row)
    by_day = defaultdict(Counter)
    for (site, day, filename), batch in groups.items():
        folder, name = ('ble-rep', Path(filename).stem) if site == 'repeat' else ('adeonline-data', day)
        path = root/folder/(name+'.npz')
        check(path, cache[name])
        with np.load(path, allow_pickle=False) as data:
            t, labels = data['times'], data['labels']
        by_day[site, day]['files'] += 1
        for row in batch:
            by_day[site, day].update(ceiling(t, labels, row))

    def result(panel, subset, sample):
        total = sum(sample.values(), Counter())
        assert total['blocks'] == total['feasible'] + total['blocked']
        assert total['feasible'] == (total['exact'] + total['feasible_hold_error'] +
                                     total['feasible_issue_error'])
        misses = total['blocks'] - total['exact']
        fields = ('files blocks exact feasible blocked target rival earlier_error '
                  'forced_hold optional_hold with_hold exact_with_hold holds_only '
                  'feasible_hold_error feasible_issue_error').split()
        return dict(panel=panel, subset=subset, dates=len(sample),
                    **{k: total[k] for k in fields},
                    blocked_pct=f"{100*total['blocked']/misses:.4f}" if misses else '')

    def removed(day):
        meta = inventory[day]
        return meta['other'] == '1' or meta['geometry'] == 'flag'

    for panel in ('BLE', 'SAV', 'original', 'repeat'):
        pool = {day: c for (site, day), c in by_day.items()
                if site == panel or (panel == 'original' and site != 'repeat')}
        yield result(panel, 'all', pool)
        if panel != 'original':
            for day in sorted(pool):
                yield result(panel, ('drop-' if removed(day) else 'keep-')+day, {day: pool[day]})
        kept = {d: c for d, c in pool.items() if not removed(d)}
        yield result(panel, 'retained', kept)
        for day in sorted(kept):
            yield result(panel, 'retained-omit-'+day, {d: c for d, c in kept.items() if d != day})


if __name__ == '__main__':
    out = list(audit(Path(sys.argv[1])))
    with (HERE/'id-firstoracle.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
