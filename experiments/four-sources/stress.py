"""Stress the conditional two-group boundary, per stress.md."""
from collections import Counter, defaultdict, deque
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from statistics import median
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import align
import score as s


def two(edges):
    adj = defaultdict(list)
    for i, j in edges:
        adj[i].append(j)
        adj[j].append(i)
    colors = {}
    for start in adj:
        if start not in colors:
            colors[start] = 0
            queue = deque([start])
            while queue:
                i = queue.popleft()
                for j in adj[i]:
                    if j not in colors:
                        colors[j] = 1-colors[i]
                        queue.append(j)
                    elif colors[j] == colors[i]:
                        return False
    return True


def strength(a, b):
    if None in a+b:
        return D(0)
    u, v = [x-y for x, y in zip(a, b)]
    return min(abs(u), abs(v)) if u*v > 0 else D(0)


def med(seq):
    return [s.pulse(g, 'low') for g in seq]


def graph(values, spans):
    weight = {(a, b): strength(values[a], values[b]) for a, b in combinations(values, 2)}
    def at(t):
        return spans | {e for e, w in weight.items() if w > t}
    ts = sorted({D(0), *weight.values()})
    first = next(t for t in ts if two(at(t)))
    print('minimum for two, ms and signed difference from .10', s.ms(first), s.ms(first-12))
    return at(12)


def run(root):
    rows, times, links = s.inputs(root)
    freq = Counter(i for p in links for i in p)
    bad = s.collisions(rows, times, D('.001'))
    special = (2184, 2471)
    for focus in s.SETS:
        def inside(i, j):
            return (rows[i]['Tag'], rows[i]['REC'], rows[i]['Bout']) == (
                rows[j]['Tag'], rows[j]['REC'], rows[j]['Bout'])
        seq = {p: align.align(p, times, bad, False) for p in sorted(links)
               if all(freq[i] == 1 and inside(i, j) for i, j in zip(p, focus[0]))}
        v = {k: med(sides) for k, sides in seq.items()}
        span = {(i, j) for i, j in combinations(seq, 2)
                if all(s.overlap(a, b) for a, b in zip(seq[i], seq[j]))}
        print('block', focus[0], len(v))
        edges = graph(v, span)
        complete = {i: vv for i, vv in v.items() if None not in vv}
        gaps = [abs(a-b) for a, b in complete.values()]
        print('complete rows, median and max cross-tag discrepancy', len(gaps),
              s.ms(median(gaps)), s.ms(max(gaps)))
        graph(complete, {(i, j) for i, j in span if i in complete and j in complete})
        triples = [t for t in combinations(seq, 3) if set(combinations(t, 2)) <= edges]
        print('triangles, with 2184', len(triples), sum(special in t for t in triples))
        original = two(edges)
        drops = [k for k in v if two({e for e in edges if k not in e})]
        print('two possible', original, 'deletions permitting two', drops if not original else '-')
        count = kept = flipped = 0
        for key, sides in seq.items():
            if key == special:
                align.align(key, times, bad, True)
                for side in sides:
                    vals = [z.pulse('low') for z in side if z.pulse('low') is not None]
                    print('  usable, min median max', len(vals),
                          *map(s.ms, (min(vals), median(vals), max(vals))))
            no_key = {e for e in edges if key not in e} | span
            for j in range(len(sides[0])):
                count += 1
                u = med([g[:j]+g[j+1:] for g in sides])
                changed = no_key | {(key, k) for k in v if k != key and strength(u, v[k]) > 12}
                if two(changed) != original:
                    print('  flip', key, 'retained index', j+1, 'new medians', *map(s.ms, u))
                    flipped += 1
                    kept += int(None not in u)
        print('omissions, changes, changes with two medians', count, flipped, kept)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
