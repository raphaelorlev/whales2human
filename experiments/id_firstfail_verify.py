"""Recount first failures using the true prefix, without decision updates."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np


def audit(row, t, labels):
    y,p = row['truth'],row['full']
    assert p==row['masked'] and len(p)==len(y)==5
    start = int(row['start'])
    ids = list(dict.fromkeys(labels[:start][::-1]))[:2]
    assert y==''.join(str(ids.index(a)) if a in ids else '6' for a in labels[start:start+5])
    first = next((i for i in range(5) if y[i]!=p[i]),5)
    false = [i for i in range(5) if y[i]=='6' and p[i]!='6']
    counts = Counter(blocks=1,unseeded=y.count('6'),later_false=sum(i>first for i in false))
    if first==5:
        counts['exact'] = 1
        return counts
    counts[f'step{first+1}'] = 1
    j = start+first
    # Until the first error the last two true marks of each seed equal its live history.
    ages = [t[j]-t[np.flatnonzero(labels[:j]==a)[-2:]] for a in ids]
    valid = [all(.05<=v<=2.5 for v in pair) for pair in ages]
    if p[first]!='6':
        assert all(valid)
        reason = 'false_unseeded' if y[first]=='6' else 'wrong'
    elif all(valid):
        reason = 'abstain'
    else:
        target = int(y[first])
        blocked = 1-target if valid[target] else target
        reason = 'target_ineligible' if blocked==target else 'rival_ineligible'
        young,old = min(ages[blocked])<.05,max(ages[blocked])>2.5
        counts[reason.split('_')[0]+'_'+('both' if old and young else 'recent' if young else 'stale')] = 1
    counts[reason] = 1
    return counts


root,log = map(Path,sys.argv[1:3])
files = defaultdict(list)
with log.open() as f:
    for row in csv.DictReader(f):
        if row['k']=='2':
            files[row['site'],row['date'],row['filename']].append(row)
daily = defaultdict(Counter)
for (site,day,name),rows in files.items():
    path = root/'ble-rep'/Path(name).with_suffix('.npz') if site=='repeat' else root/'adeonline-data'/(day+'.npz')
    with np.load(path,allow_pickle=False) as data:
        t,labels = data['times'],data['labels']
    for row in rows:
        counts = audit(row,t,labels)
        daily[site,day].update(counts)
        if site!='repeat':
            daily['original',day].update(counts)
groups = {}
for group in ('BLE','SAV','original','repeat'):
    days = {d:v for (g,d),v in daily.items() if g==group}
    total = sum(days.values(),Counter())
    groups[group,'all'] = total
    print(group,total)
    for day,counts in sorted(days.items()):
        groups[group,day] = counts
        groups[group,'omit-'+day] = total-counts
        if group=='repeat':
            print(day,counts['unseeded'],counts['false_unseeded'],counts['later_false'])

summary = Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).with_name('id-firstfail-summary.csv')
with summary.open() as f:
    for row in csv.DictReader(f):
        key = row.pop('group'),row.pop('subset')
        expected = groups.pop(key)
        expected['eligibility'] = expected['target_ineligible']+expected['rival_ineligible']
        expected['scoring'] = expected['blocks']-expected['exact']-expected['eligibility']
        assert all(int(v)==expected[k] for k,v in row.items()), key
assert not groups
print('All first failure totals, dates and omissions verified.')
