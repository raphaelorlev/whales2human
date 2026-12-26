"""Retrieve matching four-onset patterns without using slot or linked-pair data."""
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import replace
from decimal import Decimal as D
from itertools import combinations, product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import score as s
import views

EPS = D('.001')


def lags(rows):
    return tuple(rows[-1].t-r.t for r in rows[:-1])


def retrieve(queries, marks):
    blocks = []
    for key, rows in s.group(marks, lambda m: m.block).items():
        rows.sort(key=lambda m: (m.t, m.line))
        if len(rows) >= 4:
            blocks.append((key[0], [m.t for m in rows], rows))
    for c in queries:
        q = c.last+(c.target,)
        gaps = lags(q)
        matches = []
        for tag, times, rows in blocks:
            if tag == c.r.tag:
                continue
            for j in range(3, len(rows)):
                when = times[j]
                options = []
                for lag in gaps:
                    start = bisect_left(times, when-lag-EPS, 0, j)
                    end = bisect_right(times, when-lag+EPS, start, j)
                    if start == end:
                        break
                    options.append(rows[start:end])
                else:
                    for a, b, d in product(*options):
                        if a.t < b.t < d.t < when:
                            matches.append((a, b, d, rows[j]))
        yield q, matches


def conflicts(a, b):
    unequal = {(i, j) for i, j in combinations(range(4), 2)
               if (a[i].slot == a[j].slot) != (b[i].slot == b[j].slot)}
    for size in range(5):
        for remove in combinations(range(4), size):
            if all(i in remove or j in remove for i, j in unequal):
                return len(unequal), size


def signature(rows):
    return tuple(r.line for r in rows)


def roles(rows):
    return tuple(r.slot for r in rows)


def run(root):
    data, days, limits = views.inputs(root)
    for title, table in data:
        print(title)
        marks = list(views.parse(table))
        cases = s.issue(marks, days, limits, False)
        selected = list(retrieve([c for c in cases if c.target], marks))
        # Only after timing retrieval look at linked clicks and local numbers.
        links = audit.lookup(root, title)
        directions = {(signature(q), signature(a)) for q, rows in selected for a in rows
                      if days[a[-1].tag] == days[q[-1].tag]}
        print('directed matches, distinct unordered sets of two sequences',
              len(directions), len({tuple(sorted(d)) for d in directions}))
        for same, entry in product((True, False), repeat=2):
            kept = [(q, [a for a in rows if (days[a[-1].tag] == days[q[-1].tag]) == same])
                    for q, rows in selected
                    if (q[-1].slot not in roles(q)[:3]) == entry]
            pairs = [(q, a) for q, group in kept for a in group]
            count = Counter(conflicts(q, a) for q, a in pairs)
            print('same date', same, 'new', entry, 'queries, with matches, unique, pairs, targets',
                  len(kept), sum(bool(rows) for q, rows in kept),
                  sum(len(rows) == 1 for q, rows in kept), len(pairs),
                  len({signature(a) for q, a in pairs}))
            print('  (unequal pairs, min deletions) counts', sorted(count.items()))
            print('  fourth mark absent among three earlier on other tag',
                  sum(a[-1].slot not in roles(a)[:3] for _, a in pairs))
            if same and entry:
                for q, rows in kept:
                    if len(rows) != 1:
                        continue
                    a, = rows
                    print('  lines', signature(q), signature(a), 'slots', roles(q), roles(a),
                          'also reversed', (signature(a), signature(q)) in directions)
                    diff = [1000*(x-y) for x, y in zip(lags(q), lags(a))]
                    ok = [any(j == v.line for j, u, n in links[r.line]) for r, v in zip(q, a)]
                    print('  signed ms, max abs ms, repeat, conflicts, links',
                          list(map(str, diff)), max(map(abs, diff)),
                          a[-1].slot in roles(a)[:3], conflicts(q, a), sum(ok))
        merged = [replace(c, day='31-03-2015') if c.day == '01-04-2015' else c for c in cases]
        s.report('group March 31 with April 1', merged)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
