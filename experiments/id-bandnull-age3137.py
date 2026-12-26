"""Audit call reuse across three published #3137 tables, without rescoring audio."""
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import csv
import sys


def read(name,digest,total,scored):
    p = Path(sys.argv[1])/name
    if sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Expected {name} at 53852a7')
    with p.open(newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==total and sum(bool(r['right']) for r in rows)==scored
    assert all(bool(r['score'])==bool(r['right']) for r in rows)
    return rows


def key(r):
    return r['encounter'],r['call']


def refs(r):
    return r['own_call'],r['other_call']


def vertices(r):
    return {(r['encounter'],x) for x in (r['call'],*refs(r))}


def classify(current,previous):
    index = defaultdict(list)
    used = set()
    for r in previous:
        index[key(r)].append(r)
        used.update(vertices(r))
    result = []
    for r in current:
        old = index[key(r)]
        same = [p for p in old if set(refs(p))==set(refs(r))]
        ordered = [p for p in same if refs(p)==refs(r)]
        overlap = set(refs(r)) & {x for p in old for x in refs(p)}
        if same:
            category = 'identical'
        elif not old:
            category = 'unseen_query'
        else:
            category = ('zero_shared','one_shared','both_separate')[len(overlap)]
        flags = {'all',category}
        if not same:
            flags.add('changed')
        if not vertices(r)&used:
            flags.add('disjoint')
            assert not old
        # Per prior row checks (the same triple can occur in both tables).
        checks = dict(ordered=len(ordered),reversed_roles=len(same)-len(ordered),
                      ordered_unscored=sum(not p['right'] for p in ordered),
                      verdict_changes=sum(bool(p['right']) and p['right']!=r['right'] for p in ordered),
                      score_changes=sum(bool(p['score']) and Decimal(p['score'])!=Decimal(r['score']) for p in ordered))
        result.append((r,flags,checks))
    return result


def summarize(rows):
    a = [Decimal(r['own_s']) for r,_,_ in rows]
    b = [Decimal(r['other_s']) for r,_,_ in rows]
    sound = sum(int(r['right']) for r,_,_ in rows)
    recent = sum(int(i<j)+0.5*(i==j) for i,j in zip(a,b))
    return dict(n=len(rows),sound=sound,recent=recent,age_ties=sum(i==j for i,j in zip(a,b)),
                gain=sound-recent,criterion=('' if not rows else int(2*sound>len(rows) and sound>recent)),
                **{k:sum(c[k] for r,f,c in rows) for k in ('ordered','reversed_roles','ordered_unscored',
                                                       'verdict_changes','score_changes')})


current = read('same-age.csv','cd4fe2e4a92c15a3ebfa1e7a2cf3920bc1c0566396547de73a2ffa9a96782736',116,116)
first = read('every-case.csv','a692a83c59cdc6f1c050e1012c920a56d76bae3218a75fbb2fcaa21715c55434',246,240)
clock = read('clock-every-case.csv','d65aff42d08d79a4e257a978a8335192e2bb7e2e8a9d0389d5225fee43553cc7',128,123)
assert len({key(r) for r in current})==116
days = sorted({r['encounter'][:10] for r in current})
output = []
for name,previous in [('first',first),('clock',clock),('union',first+clock)]:
    for mode in ('scored','including_unscored'):
        old = [r for r in previous if r['right'] or mode=='including_unscored']
        items = classify(current,old)
        for scope in ['all',*days,*['without_'+d for d in days]]:
            selected = [z for z in items if scope in ('all',z[0]['encounter'][:10]) or
                        (scope.startswith('without_') and z[0]['encounter'][:10]!=scope[8:])]
            groups = ['identical','both_separate','one_shared','zero_shared','unseen_query']
            assert all(len(set(groups)&f)==1 for r,f,c in selected)
            for group in ['all',*groups,'changed','disjoint']:
                counts = summarize([z for z in selected if group in z[1]])
                output.append(dict(panel=name,previous=mode,prior_rows=len(old),scope=scope,group=group,**counts))
assert output[0]['sound']==73 and output[0]['recent']==58
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=output[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(output)
