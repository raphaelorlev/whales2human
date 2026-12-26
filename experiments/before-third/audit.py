"""Post-score case checks. Run inside the repository as in README.md."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score as s
import views


def lookup(root, title):
    # Validate version before indexing #3074 by either line.
    views.links(root)
    edges = defaultdict(list)
    with (root/'pairs.csv').open(encoding='utf-8-sig', newline='') as f:
        for r in DictReader(f):
            if r['table'] == ('S19A' if title == 'S19A' else 'dialogues'):
                a, b = int(r['line']), int(r['other_line'])
                for i, j in ((a, b), (b, a)):
                    edges[i].append((j, int(r['usual_rule']), int(r['together'])))
    return edges


def context(m, blocks):
    earlier = [r for r in blocks[m.block] if r.t < m.t]
    same = [r for r in earlier if r.slot == m.slot]
    slots = sorted({r.slot for r in earlier})
    return (m.line, m.tag, m.slot, slots,
            (same[-1].line, str(m.t-same[-1].t)) if same else None,
            len(slots) == 2 and not same)


def recorder(root, title, marks, cases):
    edges = lookup(root, title)
    byline = {r.line: r for r in marks}
    blocks = s.group(sorted(marks, key=lambda r: (r.t, r.line)), lambda r: r.block)
    issued = {c.target.line: (c.r.line, c.y) for c in cases if c.target}
    print('1 as entrant, incumbent or neither', sorted(Counter(
        'entrant' if c.target.slot == 1 else 'incumbent' if c.x[7] else 'neither'
        for c in cases if c.y).items()))
    print('entry and other: line tag number previous numbers (last same line, lag) first-third')
    for c in cases:
        if c.y:
            a = c.target
            for other, usual, common in edges[a.line]:
                b = byline[other]
                print(' ', context(a, blocks), 'to', context(b, blocks),
                      'usual, together, other (issue, outcome)', usual, common, issued.get(other))
                for r in c.last:
                    for j, u, n in edges[r.line]:
                        q = byline[j]
                        if q.block == b.block:
                            print('    prior line, number, lag on each recorder',
                                  r.line, r.slot, a.t-r.t, j, q.slot, b.t-q.t,
                                  'usual, together', u, n)
    start = byline[1238 if title == 'S19A' else 1251]
    after = sorted([r for r in marks if r.tag == start.tag and r.t > start.t],
                   key=lambda r: (r.t, r.line))
    print('changed outcome, line, slot, delay, same block',
          [(r.line, r.slot, str(r.t-start.t), r.block == start.block)
           for r in [start]+after[:2]])
    for level in (2, 3, -1):
        def early(c):
            k = level-1 if level > 0 else -1
            z = c.r
            if level > len(z.clicks):
                return False
            return (z.clicks[k] < z.t+4 and c.outcome != 'tie'
                    and (not c.target or z.clicks[k] < c.target.t))
        # There are no in-horizon tied outcomes in either view.
        assert all(c.outcome != 'tie' for c in cases)
        keep = [c for c in cases if early(c)]
        print('  through click', level, len(keep), 'short vs rest', s.rates(keep),
              'hits', sorted(c.target.line for c in keep if c.y))
    print('omit March 2', s.rates([c for c in cases if c.day != '02-03-2015']))
    print('FORK tags', s.rates([c for c in cases if c.r.tag in views.FORK]))


def verify(root, title, cases):
    folds, _ = s.held(cases)
    flat = sum(folds.values(), [])
    independent = check.forecasts(root, title)
    assert len(flat) == len(independent)
    for z in flat:
        y, p, q = independent.pop(z.case.r.line)
        assert y == z.y and max(abs(p-z.p), abs(q-z.q)) < 1e-10
    assert not independent
    print('independent decisions and probabilities within 1e-10', len(flat))

    def offset(g):
        w = [1/len(folds[z.case.day])/len(folds) for z in g]
        delta = sum(v*(z.y-z.p) for v, z in zip(w, g))/sum(w)
        delta = min(1-max(z.p for z in g), max(-min(z.p for z in g), delta))
        gain = sum(v*((z.y-z.p)**2-(z.y-z.p-delta)**2) for v, z in zip(w, g))
        return delta, gain
    a = offset([z for z in flat if z.case.x[-1]])
    b = offset([z for z in flat if not z.case.x[-1]])
    common = offset(flat)
    print('oracle short, rest, common shifts', s.fmt(a[0], b[0], common[0]))
    print('oracle separate gain, common gain, difference',
          s.fmt(a[1]+b[1], common[1], a[1]+b[1]-common[1]))


def run(root):
    data, days, limits = views.inputs(root)
    paired = []
    for title, rows in data:
        print(title)
        marks = list(views.parse(rows))
        cases = s.issue(marks, days, limits, False)
        paired.append(cases)
        verify(root, title, cases)
        recorder(root, title, marks, cases)
    p, q = paired
    first = {(c.r.tag, c.r.t, c.r.slot): c for c in p}
    for shift in [D(0), D('7446.3')]:
        matches = [(first[key], c) for c in q if
                   (key := (c.r.tag, c.r.t-(shift if c.r.tag == 'sw133a' else 0),
                            c.r.slot)) in first]
        print('offset, matches, labels', shift, len(matches),
              sorted(Counter((a.y, b.y) for a, b in matches).items()))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
