"""Exact label-informed cutoff frontiers. No threshold is fitted for deployment."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from math import isfinite
from pathlib import Path
import csv
import runpy
import sys


def choices(records):
    # State = outside, correct, wrong, unresolved. At each confidence value
    # the equal-score block is still held by strict exceedance.
    ordered = sorted(records,reverse=True)
    state = [0]*4
    options = [tuple(state)]
    for value,block in groupby(ordered,key=lambda x:x[0]):
        for _,k in block:
            state[k]+=1
        options.append(tuple(state))
    # Direct comparison at every boundary, including the all-issued extreme.
    check = set()
    for cut in [float('-inf')]+[s for s,k in records]:
        c = Counter(k for s,k in records if s>cut)
        check.add(tuple(c[i] for i in range(4)))
    assert check==set(options)
    return options


def solve(groups):
    # Keep every distinct secondary outcome at the best correct count for
    # each exact expenditure. All future fields add disjoint row counts.
    states = {(0,0,0,0)}
    for options in groups:
        combined = {(o+a,c+b,w+d,u+e) for o,c,w,u in states for a,b,d,e in options}
        best = defaultdict(lambda:-1)
        for o,c,w,u in combined:
            best[o] = max(best[o],c)
        states = {s for s in combined if s[1]==best[s[0]]}

    # Reverse the group order and the objective. Minimize outside expenditure
    # for each exact correct count, with no pruning on the forward objective.
    reverse = {0:0}
    for options in reversed(groups):
        next_costs = {}
        for prev,spent in reverse.items():
            for o,c,w,u in options:
                next_costs[prev+c] = min(next_costs.get(prev+c,235),spent+o)
        reverse = next_costs

    for budget in range(45):
        opt = max(c for o,c,w,u in states if o<=budget)
        assert opt==max(c for c,o in reverse.items() if o<=budget)
        tied = [(o,w,121-opt-w,u,o+opt+w+u) for o,c,w,u in states if o<=budget and c==opt]
        record = dict(budget=budget,correct=opt,target=int(opt>=91 and budget<=4))
        for name,values in zip(('outside','wrong','held','unresolved','issued'),zip(*tied)):
            record[name+'_min'] = min(values)
            record[name+'_max'] = max(values)
        yield record


def frontier(rows,metadata,method):
    fields = defaultdict(list)
    assert len(rows)==235
    labels = Counter(r['label'] for r in rows)
    assert (labels['stay']+labels['turn'],labels['outside'],labels['unresolved'])==(121,44,70)
    for r in rows:
        field, = [x for x in metadata[r['encounter']] if x.startswith('field ')]
        records = fields[field]
        score = r['scores'][method]
        if score is None:
            continue
        recent,older = score
        assert isfinite(recent) and isfinite(older)
        decision = 'turn' if recent-older < -1.5 else 'stay'
        assert r['checked']==('older' if decision=='turn' else 'recent') and r['best']==max(score)
        label = r['label']
        k = 0 if label=='outside' else 3 if label=='unresolved' else 1 if decision==label else 2
        records.append((max(recent,older),k))
    pooled = [v for group in fields.values() for v in group]
    for scope,groups in [('global',[pooled]),('field',list(fields.values()))]:
        for stats in solve([choices(g) for g in groups]):
            yield dict(method=method,scope=scope,fields=len(fields),readable=len(pooled),**stats)


if __name__=='__main__':
    tables = Path(sys.argv[1])
    helpers = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    driver = Path(sys.argv[3]) if len(sys.argv)>3 else helpers/'id-bandcopy-agree3137.py'
    if sha256(driver.read_bytes()).hexdigest()!='1478f75fe43400d0f0e066f3a270b27a8125f32d70fd60fb5a291f656bd2a213':
        raise ValueError('Expected #3144 id-bandcopy-agree3137.py')
    m = runpy.run_path(str(driver))
    rows,metadata = m['load'](tables,helpers)
    output = [r for method in ('near','agree') for r in frontier(m['evaluate'](rows,metadata,method),metadata,method)]
    assert len(output)==180
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)
