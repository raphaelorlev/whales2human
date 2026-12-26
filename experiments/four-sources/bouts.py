"""Conditional grouping of all linked rows in the two containing bouts."""
from collections import Counter
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import align
import score as s


def largest(graph):
    best = []
    def visit(found, candidates):
        nonlocal best
        if len(found) > len(best):
            best = found
        while len(found)+len(candidates) > len(best):
            i = candidates.pop()
            visit(found+[i], [j for j in candidates if j in graph[i]])
    visit([], sorted(graph, key=lambda i: (len(graph[i]), i)))
    return sorted(best)


def fits(graph, k, fixed=None, skip=None):
    colors = dict(fixed or {})
    if any(colors.get(j) == c for i, c in colors.items() for j in graph[i]):
        return False
    todo = set(graph)-colors.keys()-{skip}

    def visit():
        if not todo:
            return True
        used = {i: {colors[j] for j in graph[i] if j in colors} for i in todo}
        v = max(todo, key=lambda i: (len(used[i]), len(graph[i]), i))
        todo.remove(v)
        for c in range(min(k, max(colors.values(), default=-1)+2)):
            if c not in used[v]:
                colors[v] = c
                if visit():
                    return True
                del colors[v]
        todo.add(v)
        return False

    return visit()


def examine(name, links, edges, focal):
    graph = {i: set() for i in links}
    for i, j in edges:
        graph[i].add(j)
        graph[j].add(i)
    bound = largest(graph)
    assert all(j in graph[i] for i, j in combinations(bound, 2))
    k = len(bound)
    while not fits(graph, k, dict(zip(bound, range(k)))):
        k += 1
    print(' ', name, 'edges', len(edges), 'minimum', k, 'clique', bound)
    if k > 2:
        singles = [i for i in links if fits(graph, 2, skip=i)]
        print('    delete to reach two', singles if singles else 'at least two')
    else:
        allowed = [p for p in s.ALL if len(set(p)) == 2
                   and fits(graph, 2, dict(zip(focal, (int(x == 'B') for x in p))))]
        print('    quartet can extend', allowed)
    return set(bound)


def screen(pairs, focal, seq, mode):
    values = {i: [s.pulse(g, mode) for g in seq[i]] for i in pairs}
    print(mode, 'missing one or more medians',
          sum(None in v for v in values.values()), 'of', len(pairs))
    span, spacing = set(), set()
    for i, j in combinations(pairs, 2):
        if all(s.overlap(x, y) for x, y in zip(seq[i], seq[j])):
            span.add((i, j))
        if None not in values[i]+values[j]:
            a, b = (y-x for x, y in zip(values[i], values[j]))
            if min(a, b) > 12 or max(a, b) < -12:
                spacing.add((i, j))
    shown = set()
    for name, edges in [('overlap', span), ('IPI', spacing), ('both', span | spacing)]:
        shown.update(examine(name, pairs, edges, focal))
    for i in sorted(shown):
        print('   witness', i, *map(s.ms, values[i]))


def run(root):
    rows, times, links = s.inputs(root)
    freq = Counter(i for pair in links for i in pair)
    for focal in s.SETS:
        def block(i):
            return tuple(rows[i][key] for key in ('Tag', 'REC', 'Bout'))
        sides = [{i for i in rows if block(i) == block(a)} for a in focal[0]]
        pairs = sorted((a, b) for a, b in links if a in sides[0] and b in sides[1]
                       and freq[a] == freq[b] == 1)
        assert set(focal) <= set(pairs)
        for side in sides:
            spans = [(times[i][0].t, times[i][-1].t) for i in side]
            peak = max(sum(x <= u < y for x, y in spans) for u, _ in spans)
            print(block(min(side)), 'rows, linked, outside, numbers, duration s, peak',
                  len(side), len(pairs), len(side)-len(pairs),
                  len({rows[i]['Whale'] for i in side}),
                  max(y for x, y in spans)-min(x for x, y in spans), peak)
        screen(pairs, focal, {p: tuple(times[i] for i in p) for p in pairs}, 'raw')
        for rad in [1, 10]:
            bad = s.collisions(rows, times, D(rad)/1000)
            seq = {p: align.align(p, times, bad, False) for p in pairs}
            screen(pairs, focal, seq, f'clean{rad}')
            if rad == 1:
                screen(pairs, focal, seq, 'low')


if __name__ == '__main__':
    run(Path(sys.argv[1]))
