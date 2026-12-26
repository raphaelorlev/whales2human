"""Independent reconstruction with rational times and exhaustive set partitions."""
from collections import defaultdict
from csv import DictReader
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import median
import sys

STARTS = [(2092, 2377), (2173, 2460)]
TAGS = ('sw090a', 'sw090b')
NEAR, FAR = Q(1, 20), Q(1, 10)
EDGES = list(combinations(range(4), 2))


def canonical(pattern):
    order = list(dict.fromkeys(pattern))
    return ''.join('ABCD'[order.index(v)] for v in pattern)


PATTERNS = sorted({canonical(p) for p in product('ABCD', repeat=4)})
assert len(PATTERNS) == 15


def verified(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(DictReader(f))


def number(value):
    try:
        return Q(value)
    except (TypeError, ValueError):
        return Q(0)


def parse(row):
    time = 1000 * Q(row['TsTo'])
    result = {}
    for i in range(1, int(row['nClicks']) + 1):
        if i > 1:
            gap = number(row.get(f'ICI{i-1}'))
            if gap <= 0:
                break
            time += 1000 * gap
        pulse = number(row.get(f'IPI{i}'))
        result[i] = (time, pulse if pulse > 0 and pulse != 65535 else None)
    return result


def summary(row, drop=(), raw=False, low=False):
    keep = [(t, p) for k, (t, p) in row.items() if k not in drop]
    pulse = [v for t, v in keep if v and (not low or v > Q('2.72'))]
    if not raw:
        pulse = [Q(int(120*v + Q(1, 2)), 120) for v in pulse]
    center = median(pulse) if len(pulse) >= 3 else None
    mad = median(abs(x-center) for x in pulse) if center is not None else None
    return (len(pulse), center, keep[0][0] if keep else None,
            keep[-1][0] if keep else None, mad)


def screens(bytag, pair):
    rows = {n: bytag[tag][n] for tag, n in zip(TAGS, pair)}
    # Mask by ordinal in both views, comparing to all rows on that receiver.
    flags = {}
    for tag, line in zip(TAGS, pair):
        others = [t for n, m in bytag[tag].items() if n != line
                  for t, v in m.values()]
        flags[line] = {k: min(abs(x-t) for x in others) for k, (t, _) in rows[line].items()}
    a, b = [rows[n] for n in pair]
    bad = a.keys() ^ b.keys()
    drift = {k for k in a.keys() & b.keys()
             if abs(a[k][0]-b[k][0]-a[1][0]+b[1][0]) > 1}
    print('lines', *pair, 'missing', sorted(bad), 'timing', sorted(drift))
    for radius in (1, 10):
        near = [{k for k, v in flags[n].items() if v <= radius} for n in pair]
        print('  radius', radius, 'collisions', *map(sorted, near))
        yield bad | drift | near[0] | near[1]


def level(a, b):
    if a is None or b is None:
        return '?'
    if abs(a-b) <= NEAR:
        return '='
    if abs(a-b) <= FAR:
        return '.'
    return '+' if b > a else '-'


def text(v):
    return '-' if v is None else f'{float(v):.7f}'


def compare(rows, pairs, masks=None, raw=False, low=False, verbose=True):
    masks = masks or [()] * 4
    views = [[summary(rows[p[t]], drop, raw, low) for p, drop in zip(pairs, masks)]
             for t in range(2)]
    states = [''.join(level(v[i][1], v[j][1]) for i, j in EDGES) for v in views]
    overlap = {(i, j) for i, j in EDGES if all(
        v[i][2] is not None and v[j][2] is not None and
        v[i][2] < v[j][3] and v[j][2] < v[i][3] and
        v[i][2] < v[i][3] and v[j][2] < v[j][3] for v in views)}
    far = {edge for edge, a, b in zip(EDGES, *states) if a == b and a in '+-'}

    def possible(edges):
        return [p for p in PATTERNS if all(p[i] != p[j] for i, j in edges)]

    def spread(p):
        return max((abs(v[i][1]-v[j][1]) for v in views
                    for i, j in EDGES if p[i] == p[j]), default=Q(0))

    strong = []
    for z in [*states, ''.join(a if a == b else '?' for a, b in zip(*states))]:
        strong.append([p for p in PATTERNS if all(
            (k == '=' if p[i] == p[j] else k in '+-') for (i, j), k in zip(EDGES, z))])
    if verbose:
        for tag, v, z, fits in zip(TAGS, views, states, strong):
            print(' ', tag, 'valid', *(r[0] for r in v), 'median', *(text(r[1]) for r in v),
                  'MAD', *(text(r[4]) for r in v), 'signs', z, 'strong', fits)
        print('  absolute median differences', *(text(abs(a[1]-b[1]))
              if None not in (a[1], b[1]) else '-' for a, b in zip(*views)))
        print('  strong both', strong[2])
        for name, edges in [('signed', far), ('overlap', overlap), ('either', far | overlap)]:
            print(' ', name, sorted(f'{i+1}{j+1}' for i, j in edges), *possible(edges))
        if all(r[1] is not None for v in views for r in v):
            for enforce, e in [(False, set()), (True, overlap)]:
                print('  min max, respect overlap', enforce,
                      *(text(min((spread(p) for p in possible(e) if len(set(p)) == n),
                                 default=None)) for n in range(1, 5)))
    return (*states, ''.join(str(k+1) for k, edge in enumerate(EDGES) if edge in overlap),
            tuple(p for p in strong[2] if p in possible(overlap)))


def run(root):
    table = verified(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                     '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    links = verified(root/'pairs.csv',
                     '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    bytag = {tag: {i: parse(r) for i, r in enumerate(table, 2) if r['Tag'] == tag}
             for tag in TAGS}
    rows = {n: s for m in bytag.values() for n, s in m.items()}
    elsewhere = set()
    for r in links:
        if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(TAGS):
            a, b = int(r['line']), int(r['other_line'])
            elsewhere.add((a, b) if r['tag'] == TAGS[0] else (b, a))
    print('Pairs 12 13 14 23 24 34. = near, . intermediate, +/- second further up/down, ? missing.')
    for start in STARTS:
        pairs = [(start[0]+i, start[1]+i) for i in range(4)]
        extras = []
        for p in pairs:
            elsewhere.remove(p)
            extras.append(list(screens(bytag, p)))
        print('original')
        compare(rows, pairs)
        print('unsnapped')
        compare(rows, pairs, raw=True)
        for radius, drop in zip((1, 10), zip(*extras)):
            print('time screen', radius)
            compare(rows, pairs, drop)
        print('low IPI screen')
        compare(rows, pairs, low=True)
        omitted = defaultdict(list)
        for i, (a, b) in enumerate(pairs):
            for k in sorted(rows[a].keys() | rows[b].keys()):
                discard = [{k} if j == i else set() for j in range(4)]
                omitted[compare(rows, pairs, discard, verbose=False)].append(f'{i+1}.{k}')
        print('Single deletion position.ordinal, signs, overlap edge indices, strong with overlap')
        for key, values in omitted.items():
            print(' ', key, *values)
        print('recorded partitions', *(canonical([table[n-2]['Whale'] for n in ns])
                                        for ns in zip(*pairs)))
    targets = {start+i for block in STARTS for start in block for i in range(4)}
    elsewhere = {p for p in elsewhere if targets.isdisjoint(p)}
    print('non-target links', len(elsewhere))
    diffs = [tuple(summary(rows[n])[1] for n in p) for p in elsewhere]
    print('missing', sum(None in x for x in diffs))
    gaps = [abs(a-b) for a, b in diffs if a is not None and b is not None]
    for label, cond in [('near', lambda x: x <= NEAR), ('middle', lambda x: NEAR < x <= FAR),
                        ('far', lambda x: x > FAR)]:
        g = [x for x in gaps if cond(x)]
        print(label, len(g), text(min(g, default=None)), text(max(g, default=None)))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
