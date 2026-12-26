"""Transport existing leave-date-out functions. Never fit a new-gallery example."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import runpy
import numpy as np


def pinned(file,digest):
    x = (here/file).read_bytes()
    assert sha256(x).hexdigest()==digest
    return x


here = Path(__file__).parent
file = here/'id_bandnull_nuisance.py'
pinned(file.name,'4ecf0181c533e7196dd972abcfd537be7932dece5ae269eddbe3e0f74d2c34b2')
prior = runpy.run_path(str(file))
panel = pinned('id-bandcopy-sound-queries.csv','744065f10beb8463b29f66a43802d3421369c9584dc99bd3be6f2cb53544013d')
primary = prior['primary']
original = prior['local']('every-case.csv','a692a83c59cdc6f1c050e1012c920a56d76bae3218a75fbb2fcaa21715c55434')
indexed = {(r['encounter'],r['call']):p for r,p in zip([r for r in original if r['score']],primary,strict=True)}
assert len(indexed)==240
calls = set.union(*(r['runs'] for r in primary))


def call(key):
    r, = prior['runs'][key]
    return r


def files(keys):
    return {max((t,f) for t,f in prior['mins'][e] if t<=float(start))[1] for e,start in keys}


groups = defaultdict(list)
for r in csv.DictReader(panel.decode().splitlines()):
    if r['window']!='120' or r['label'] not in ('stay','turn') or not r['score']:
        continue
    e = r['encounter']
    q,a,b = [(e,r[k]) for k in ('query','recent','older')]
    assert float(call(a)['end'])>float(call(b)['end'])
    y = int(r['label']=='stay')
    margin = prior['acoustics'](q,a,b)
    assert margin==round(float(r['score']),3)
    assert (r['checked']=='older')==(float(r['score'])< -1.5)
    own,other = (a,b) if y else (b,a)
    def age(key):
        return round(float(q[1])-float(call(key)['end']),2)
    row = prior['triple'](dict(encounter=e,call=q[1],own_call=own[1],other_call=other[1],
                        own_s=age(own),other_s=age(other),turn=1-y,score=margin*(2*y-1),
                        right=int(margin*(2*y-1)>0)))
    previous = indexed.get(q)
    kind = ('absent' if not previous else
            'same' if previous['runs']==row['runs'] else 'replaced')
    if kind=='replaced':
        assert y and previous['y'] and a in previous['runs'] and b not in previous['runs']
    if kind=='same':
        assert previous['x']==row['x'] and previous['y']==row['y']
    row.update(kind=kind,query=q,seen=q in calls,old_refs=len({a,b}&calls),
               checked=int((r['checked']=='recent')==bool(y)))
    groups[row['day']].append(row)

allrows = []
for day,test in sorted(groups.items()):
    prior_test = [r for r in primary if r['day']==day]
    field = {r['field'] for r in prior_test}
    dates = set.union(*(r['dates'] for r in prior_test))
    ids = set.union(*(r['runs'] for r in prior_test))
    train = [r for r in primary if r['day']!=day and r['field'] not in field
             and not r['dates']&dates and not r['runs']&ids]
    for k in ['dates','runs']:
        assert not set.union(*(r[k] for r in test)) & set.union(*(r[k] for r in train))
    assert not files(set.union(*(r['runs'] for r in test))) & files(set.union(*(r['runs'] for r in train)))
    assert not {r['field'] for r in test} & {r['field'] for r in train}
    for model,k in [('base',8),('plus',9)]:
        for r,v in zip(test,prior['fit'](train,test,k),strict=True):
            r[model] = v
            if r['kind']=='same':
                assert abs(v-indexed[r['query']][model])<1e-10
    allrows.extend(test)
assert len(allrows)==len({r['query'] for r in allrows})==121
assert set(r['query'] for r in allrows)<=indexed.keys()
assert sum(r['checked'] for r in allrows)==104 and sum(r['y'] for r in allrows)==96
report = []
for name in ('all','same','changed','replaced','absent'):
    x = [r for r in allrows if name in ('all',r['kind']) or (name=='changed' and r['kind']!='same')]
    for d in ['all',*sorted(groups)]:
        z = [r for r in x if d in ('all',r['day'])]
        if not z:
            continue
        vals = prior['summary'](name,d,z)
        h = np.array([r['checked'] for r in z])
        p = np.array([0.5+0.5*np.sign(r['plus']*(2*r['y']-1)) for r in z])
        report.append(dict(**vals,checked=h.sum(),checked_turns=sum(r['checked'] for r in z if not r['y']),
                       gain_over_checked=np.maximum(p-h,0).sum(),loss_vs_checked=np.maximum(h-p,0).sum(),
                       query_seen=sum(r['seen'] for r in z),refs_seen=sum(r['old_refs'] for r in z)))
with (here/'id-bandnull-transport.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=report[0],lineterminator='\n')
    w.writeheader()
    w.writerows(report)
