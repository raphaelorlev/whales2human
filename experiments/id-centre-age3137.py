"""Exact disjoint triple counts and paired bounds for the #3137 same-age table."""
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import prod
from pathlib import Path
import csv
import sys


def solve(rows):
    triples = [frozenset(r[:3]) for r in rows]
    assert all(len(t)==3 for t in triples)
    adjacency = [{j for j,u in enumerate(triples) if t & u} for t in triples]
    components = []
    left = set(range(len(rows)))
    while left:
        comp = {left.pop()}
        todo = comp.copy()
        while todo:
            new = left & adjacency[todo.pop()]
            todo.update(new)
            left.difference_update(new)
            comp.update(new)
        components.append(comp)

    def evaluate(indices):
        a,b = (sum(rows[i][col] for i in indices) for col in (3,4))
        return len(indices),a,b,a-b

    def maximum(comp):
        # Exhaustive increasing-index enumeration, retaining the score histogram
        # only for largest feasible subsets. Scores never prune a branch.
        size = 0
        histogram = Counter()
        def visit(available,selected):
            nonlocal size
            if len(selected)>size:
                size = len(selected)
                histogram.clear()
            if len(selected)==size:
                histogram[evaluate(selected)[1:]]+=1
            while available and len(available)+len(selected)>=size:
                i = min(available)
                available.remove(i)
                visit(available-adjacency[i],selected+[i])
        visit(comp.copy(),[])

        # Independent check: branch on the most reused call. Either omit all
        # triples containing it or include exactly one. Compute counts and
        # score extrema by recurrence without enumerating solution subsets.
        @lru_cache(None)
        def verify(active):
            if not active:
                return 0,1,(0,0,0),(0,0,0)
            marks = Counter(x for i in active for x in triples[i])
            x = max(marks,key=marks.get)
            incident = {i for i in active if x in triples[i]}
            options = [verify(active-incident)]
            for i in incident:
                n,count,lo,hi = verify(active-adjacency[i])
                shift = evaluate([i])[1:]
                options.append((n+1,count,tuple(a+b for a,b in zip(lo,shift)),
                                tuple(a+b for a,b in zip(hi,shift))))
            n = max(o[0] for o in options)
            best = [o for o in options if o[0]==n]
            return (n,sum(o[1] for o in best),tuple(min(o[2][k] for o in best) for k in range(3)),
                    tuple(max(o[3][k] for o in best) for k in range(3)))

        lo = tuple(map(min,zip(*histogram)))
        hi = tuple(map(max,zip(*histogram)))
        result = size,sum(histogram.values()),lo,hi
        assert result==verify(frozenset(comp))
        return result

    queries = {r[0] for r in rows}
    refs = {x for r in rows for x in r[1:3]}
    usage = Counter(x for t in triples for x in t)
    assert len(queries)==len(rows)
    stats = Counter(rows=len(rows),vertices=len(usage),repeated=sum(n>1 for n in usage.values()),
                    max_use=max(usage.values()),reference_pairs=len({r[1:3] for r in rows}),
                    queries_as_refs=len(queries&refs),components=len(components),
                    overlap_edges=sum(bool(a&b) for a,b in combinations(triples,2)),
                    age_ties=sum(r[5] for r in rows))
    used,greedy = set(),[]
    for i in sorted(range(len(rows)),key=lambda i:rows[i][0]):
        if not (triples[i]&used):
            greedy.append(i)
            used.update(triples[i])
    assert len(used)==3*len(greedy)
    for name,ids in [('full',range(len(rows))),('greedy',greedy)]:
        for key,val in zip(('n','sound','recent','difference'),evaluate(ids)):
            stats[name+'_'+key] = val
    stats['packs'] = 1
    for comp in components:
        n,count,lo,hi = maximum(comp)
        stats['maximum'] += n
        stats['packs'] *= count
        for key,a,b in zip(('sound','recent','difference'),lo,hi):
            stats[key+'_min']+=a
            stats[key+'_max']+=b
    return stats


def main(directory):
    path = directory/'same-age.csv'
    if sha256(path.read_bytes()).hexdigest()!='cd4fe2e4a92c15a3ebfa1e7a2cf3920bc1c0566396547de73a2ffa9a96782736':
        raise ValueError('Expected #3137 same-age.csv at 53852a7')
    groups = defaultdict(list)
    with path.open(newline='') as f:
        for row in csv.DictReader(f):
            a,b = Decimal(row['own_s']),Decimal(row['other_s'])
            vertices = tuple(Decimal(row[k]) for k in ('call','own_call','other_call'))
            assert vertices[0]>max(vertices[1:])
            groups[row['encounter']].append((*vertices,int(row['right']),int(a<b),int(a==b)))
    results = {e:solve(rows) for e,rows in sorted(groups.items())}
    def combine(keep):
        items = [v for k,v in results.items() if keep(k)]
        stats = Counter()
        for v in items:
            stats.update(v)
        stats['packs'] = prod(v['packs'] for v in items)
        stats['max_use'] = max(v['max_use'] for v in items)
        return stats
    total = combine(lambda e:True)
    assert [total[k] for k in ('rows','full_sound','full_recent','reference_pairs')]==[116,73,58,63]
    output = [dict(scope=e,**s) for e,s in results.items()]+[dict(scope='all',**total)]
    for date in sorted({e[:10] for e in results}):
        output.append(dict(scope='without_'+date,**combine(lambda e:e[:10]!=date)))
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)


if __name__=='__main__':
    main(Path(sys.argv[1]))
