"""Post hoc cross-receiver agreement check, after stress.py."""
from collections import Counter
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import align
import bouts
import score as s
import stress


def run(root):
    rows, times, links = s.inputs(root)
    freq = Counter(i for p in links for i in p)
    bad = s.collisions(rows, times, D('.001'))
    for focus in s.SETS:
        def block(i):
            return tuple(rows[i][key] for key in ('Tag', 'REC', 'Bout'))
        pairs = sorted(p for p in links if all(freq[i] == 1 and block(i) == block(j)
                                               for i, j in zip(p, focus[0])))
        seq = {p: align.align(p, times, bad, False) for p in pairs}
        v = {p: stress.med(seq[p]) for p in pairs}
        gap = {p: abs(a-b) for p, (a, b) in v.items() if None not in (a, b)}
        span = {(i, j) for i, j in combinations(pairs, 2)
                if all(s.overlap(a, b) for a, b in zip(seq[i], seq[j]))}

        def graph(limit):
            use = [p for p in gap if gap[p] <= limit]
            ipi = {(i, j) for i, j in combinations(use, 2) if stress.strength(v[i], v[j]) > 12}
            return use, span | ipi

        print('quartet', focus[0], 'linked', len(pairs), 'both medians', len(gap))
        for t in [12, 6]:
            keep, edges = graph(t)
            triangles = [z for z in combinations(pairs, 3) if set(combinations(z, 2)) <= edges]
            print(' limit ms, retained, missing, triangles', s.ms(t), len(keep),
                  len(pairs)-len(keep), len(triangles))
            bouts.examine('both', pairs, edges, focus)
            if not stress.two(edges):
                assert triangles
                for z in triangles:
                    print('   triangle', z)
                for p in sorted(set().union(*triangles)):
                    print('   lines, seconds from quartet on first tag, medians ms', p,
                          times[p[0]][0].t-times[focus[0][0]][0].t, *map(s.ms, v[p]))
        first = next((t for t in sorted(set(gap.values())) if not stress.two(graph(t)[1])), None)
        print(' first limit defeating two, ms', s.ms(first))
        special = (2184, 2471)
        if special in pairs:
            print(' special relative starts s',
                  *(times[i][0].t-times[j][0].t for i, j in zip(special, focus[0])))
            a, b = [[z.pulse('low') for z in g] for g in seq[special]]
            print(' five measurements each, ranges ms',
                  *map(s.ms, (min(a), max(a), min(b), max(b))))
            print(' second larger for', sum(x < y for x, y in zip(a, b)), 'pairs')
            print(' largest between-recorder difference ms', s.ms(max(gap.values())),
                  'at', max(gap, key=gap.get))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
