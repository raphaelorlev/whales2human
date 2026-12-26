"""Recompute both T-1608 decisions from exported observations using Python alone."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean
import json
import math

here = Path(__file__).resolve().parent
windows = [json.loads(line) for line in (here/'id-crossvoice-windows.jsonl').read_text().splitlines()]
fields = ['spec_full', 'amp_pk_db', 'spec_bp', 'ipi_cep_ms', 'background']


def squared(a, b, field):
    return sum((x-y)**2 for x, y in zip(a[field], b[field], strict=True))


def credit(a, b, candidates, field):
    x, y = candidates[a['target']], candidates[b['target']]
    same = squared(a, x, field)+squared(b, y, field)
    flip = squared(a, y, field)+squared(b, x, field)
    return 1 if same < flip else 0 if same > flip else .5


def average(rows):
    return [mean(col) for col in zip(*rows)]


def pairs():
    reference = (here/'id-crossvoice-counts.txt').read_text().splitlines()
    scores = []
    for w in windows:
        pool = {r['track']: r for r in w['candidates']}
        for a, b in combinations(w['queries'], 2):
            values = [credit(a, b, pool, k) for k in fields]
            guarded = a['guard'] and b['guard']
            ids = [w['window'], a['track'], a['target'], b['track'], b['target'], int(guarded)]
            scores.append((w['first'], w['window'], guarded, values))
            row = reference[len(scores)].split()
            assert row[0] == w['first'] and list(map(int, row[1:7])) == ids
            assert list(map(float, row[7:])) == values
    print('guard date', *fields)
    for guard in (False, True):
        start = reference.index('guarded only '+str(guard))
        nested = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        for file, index, good, values in scores:
            if good or not guard:
                nested[file.split('.')[1][:8]][file][index].append(values)
        daily = []
        for day, files in sorted(nested.items()):
            result = average([average([average(rows) for rows in blocks.values()])
                              for blocks in files.values()])
            line = next(r for r in reference[start:] if r.startswith('date '+day+' '))
            assert all(math.isclose(x, float(y), abs_tol=1e-12)
                       for x, y in zip(result, line.split()[2:], strict=True))
            print(guard, day, *(round(x, 6) for x in result))
            daily.append(result)
        print(guard, 'mean', *(round(x, 6) for x in average(daily)))
    assert len(scores) == 20


def masks():
    reference = (here/'id-crossvoice-mask.txt').read_text().splitlines()[6:]
    output = []
    for method, field in [('spectrum', 'spec_full'), ('level', 'amp_pk_db'), ('relative', 'relative')]:
        trials = []
        for w in windows:
            for a in w['queries']:
                costs = {b['track']: squared(a, b, field) for b in w['candidates']}
                true = costs.pop(a['target'])
                best = min(costs.values())
                unique = list(costs.values()).count(best) == 1
                trials.append((w['first'].split('.')[1][:8], a['guard'], true, best, unique))
        dates = sorted({t[0] for t in trials})
        # Squared distance preserves the within-method order of RMS distances.
        thresholds = {d: min(t[3] for t in trials if t[0] != d) for d in dates}
        for mode in ('mandatory', 'held', 'guard'):
            for day in dates+['all']:
                n = hits = wrong = masked = 0
                for d, guard, true, best, unique in trials:
                    if day not in (d, 'all') or (mode == 'guard' and not guard):
                        continue
                    threshold = math.inf if mode == 'mandatory' else thresholds[d]
                    n += 1
                    hits += true < min(best, threshold)
                    masked += unique and best < threshold
                    wrong += unique and best < min(true, threshold)
                output.append(f'{method} {mode} {day} {n} {hits} {wrong} {n-hits-wrong} {masked}')
    assert output == reference
    print('method sample date queries correct wrong withheld maskedIssues')
    print(*output, sep='\n')


pairs()
masks()
