"""Support for a stay and turn with the same exact prior calls."""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys


def load(data,digest):
    assert sha256(data).hexdigest()==digest
    return list(csv.DictReader(data.decode().splitlines()))


calls = load((Path(__file__).parent/'hawaii-codas.csv').read_bytes(),
             '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0')
original = load(Path(sys.argv[1]).read_bytes(),'a692a83c59cdc6f1c050e1012c920a56d76bae3218a75fbb2fcaa21715c55434')
fixed = load(Path(sys.argv[2]).read_bytes(),'744065f10beb8463b29f66a43802d3421369c9584dc99bd3be6f2cb53544013d')
ends = defaultdict(list)
for r in calls:
    ends[r['encounter'],r['start']].append(Decimal(r['end']))


def end(e,q):
    value, = ends[e,q]
    return value


def group(source,scored):
    pairs = defaultdict(list)
    seen = set()
    for r in source:
        if scored and not r['score']:
            continue
        e = r['encounter']
        if 'own_call' in r:
            q = r['call']
            a,b = sorted((r['own_call'],r['other_call']),key=lambda j:-end(e,j))
            turn = a!=r['own_call']
            assert int(turn)==int(r['turn'])
        else:
            if r['window']!='120' or r['label'] not in ('stay','turn'):
                continue
            q,a,b = r['query'],r['recent'],r['older']
            turn = r['label']=='turn'
        assert (e,q) not in seen and end(e,b)<end(e,a)<Decimal(q)
        seen.add((e,q))
        pairs[e,a,b].append((q,turn))
    return pairs


def summarize(name,stage,date,pairs):
    groups = {k:v for k,v in pairs.items() if date=='all' or k[0][:10]==date}
    repeated = [v for v in groups.values() if len(v)>1]
    opposite = [v for v in repeated if len({t for q,t in v})==2]
    overlap = []
    for (e,a,b),values in groups.items():
        for (q,_),(s,_) in combinations(sorted(values,key=lambda x:Decimal(x[0])),2):
            assert Decimal(q)-end(e,b)-(Decimal(q)-end(e,a))==end(e,a)-end(e,b)
            overlap.append(end(e,q)>Decimal(s))
    return dict(panel=name,stage=stage,date=date,queries=sum(map(len,groups.values())),
                turns=sum(t for v in groups.values() for _,t in v),pairs=len(groups),
                repeated=len(repeated),repeat_stays=sum(not any(t for _,t in v) for v in repeated),
                repeat_turns=sum(all(t for _,t in v) for v in repeated),
                two_queries=len(overlap),overlapping=sum(overlap),mixed=len(opposite),
                comparisons=sum(a!=b for v in opposite for (_,a),(_,b) in combinations(v,2)))


def rank(name,source,pairs):
    scores = {}
    for r in source:
        if not r['score']:
            continue
        if name=='original':
            scores[r['encounter'],r['call']] = Decimal(r['score'])*(1-2*int(r['turn']))
        elif r['window']=='120' and r['label'] in ('stay','turn'):
            scores[r['encounter'],r['query']] = Decimal(r['score'])
    for (e,a,b),values in sorted(pairs.items()):
        for q,t in values:
            for s,u in values:
                if t or not u:
                    continue
                x,y = scores[e,q],scores[e,s]
                gap = end(e,a)-end(e,b)
                for j in (q,s):
                    assert Decimal(j)-end(e,b)-(Decimal(j)-end(e,a))==gap
                yield dict(panel=name,date=e[:10],encounter=e,recent=a,older=b,stay=q,turn=s,
                           overlap_s=max(0,min(end(e,q),end(e,s))-max(Decimal(q),Decimal(s))),
                           age_difference_s=gap,stay_score=x,turn_score=y,
                           sound_credit=(x>y)+.5*(x==y),time_credit=.5)


out = []
ranks = []
for name,source,n in [('original',original,240),('fixed',fixed,121)]:
    for scored in (False,True):
        pairs = group(source,scored)
        stage = 'scored' if scored else 'labelled'
        rows = [summarize(name,stage,d,pairs) for d in ['all',*sorted({k[0][:10] for k in pairs})]]
        if scored:
            assert rows[0]['queries']==n
            if rows[0]['mixed']>=3 and sum(r['mixed']>0 for r in rows[1:])>=3:
                ranks.extend(rank(name,source,pairs))
        out.extend(rows)
for suffix,data in [('',out),('-rank',ranks)]:
    with Path(__file__).with_name('id-bandnull-opposite'+suffix+'.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
        w.writeheader()
        w.writerows(data)
