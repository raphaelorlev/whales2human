"""Rebin fixed decisions on the nominally continuous part of the Hawaii catalogue."""
import runpy
from collections import defaultdict, Counter
from datetime import datetime
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

reuse = runpy.run_path(str(Path(__file__).with_name('id_bandcopy_soundreuse.py')))
write, location, relation = (reuse[k] for k in ('write', 'location', 'relation'))


def stretches():
    by = defaultdict(list)
    for r in reuse['archive']('hawaii-codas-minutes.csv', 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8'):
        f = r['file']
        stamp = datetime.strptime(f[5:], '%Y%m%d_%H%M%S_%f')
        by[r['encounter']].append((int(r['start']), stamp, f, int(r['seconds'])))
    parts, checks = {}, {}
    for e, entries in by.items():
        runs, prev = [], None
        stats = Counter()
        for start, stamp, f, length in sorted(entries):
            if prev:
                step = (stamp-prev[1]).total_seconds()
                stats['exact' if step == 60 else 'one_ms' if step in (59.999, 60.001) else 'other'] += 1
            if length != 60:
                stats['short'] += 1
            else:
                if not prev or prev[2] != 60 or start-prev[0] != 60 or step != 60:
                    runs.append([])
                runs[-1].append((start, f))
            prev = start, stamp, length
        for seq in runs:
            for i, (_, f) in enumerate(seq):
                parts[e, f] = (seq[0][0], 0 < i < len(seq)-1)
        checks[e] = dict(encounter=e, files=len(entries), short=stats['short'], exact=stats['exact'],
                         one_ms=stats['one_ms'], other=stats['other'], runs=len(runs))
    return parts, checks


def phase(row, shift):
    bins = [(time - shift*10000)//600000 for time in row['times']]
    n = sum(b == bins[0] for b in bins[1:])
    if shift == 0:
        files = [location(k)[0] for k in row['keys']]
        assert n == files[1:].count(files[0])
    return n


def tally(panel, sample, v, shift, minimum):
    chosen = [r for r in v if phase(r, shift) >= minimum]
    return dict(panel=panel, sample=sample, phase=shift, references=minimum, total=len(v),
                shared=len(chosen), wins=sum(r['change'] == 1 for r in chosen),
                losses=sum(r['change'] == -1 for r in chosen),
                contribution=float(sum(r['weight']*r['change'] for r in chosen)))


def main():
    parts, checks = stretches()
    audit, counts, effects, used = [], [], [], set()
    for panel, rows in reuse['panels']():
        clean = [r for r in rows if 'window' not in r['internal']]
        edges = {(a['i'], b['i']): set().union(*(relation(x, y) for x, y in product(a['keys'], b['keys'])))
                 for a, b in combinations(clean, 2)}
        keep = []
        for g in reuse['components'](clean, edges, 'window'):
            for r in g:
                e = r['keys'][0][0]
                used.add(e)
                positions = [parts.get((e, location(k)[0])) for k in r['keys']]
                why = ('short' if None in positions else
                       'split' if len({p[0] for p in positions}) > 1 else
                       'edge' if not all(p[1] for p in positions) else 'keep')
                r.update(component=g[0]['i'], change=r['checked']-r['last'], reason=why)
                if why == 'keep':
                    r['times'] = [round(float(k[1])*10000)-positions[0][0]*10000 for k in r['keys']]
                    keep.append(r)
        days = sorted({r['day'] for r in keep})
        for d in ['all'] + sorted({r['day'] for r in clean}):
            v = [r for r in clean if d in ('all', r['day'])]
            u = [r for r in v if r['reason'] == 'keep']
            counts.append(dict(panel=panel, sample=d, clean=len(v), short=sum(r['reason']=='short' for r in v),
                               split=sum(r['reason']=='split' for r in v), edge=sum(r['reason']=='edge' for r in v),
                               kept=len(u), components=len({r['component'] for r in u}),
                               wins=sum(r['change']==1 for r in u), losses=sum(r['change']==-1 for r in u)))
        for d in (['all']+days if days else []):
            v = [r for r in keep if d in ('all', r['day'])]
            sizes = Counter(r['component'] for r in v)
            nday = Counter({day:len({r['component'] for r in v if r['day']==day}) for day in {r['day'] for r in v}})
            for r in v:
                r['weight'] = Fraction(1, len(nday)*nday[r['day']]*sizes[r['component']])
            assert sum(r['weight'] for r in v) == 1
            for minimum in (1, 2):
                out = [tally(panel, d, v, shift, minimum) for shift in range(60)]
                effects.extend(out)
                gains = [r['contribution'] for r in out]
                nflip = sum(abs(r['change']) for r in v)
                audit.append(dict(panel=panel, sample=d, references=minimum, switches=nflip,
                                  shared0=out[0]['shared'], shared_mean=sum(r['shared'] for r in out)/60,
                                  actual=gains[0], average=sum(gains)/60, low=min(gains), high=max(gains),
                                  ge=sum(x >= gains[0] for x in gains),
                                  all_switched_shared=sum(r['wins']+r['losses']==nflip for r in out) if nflip else ''))
    write('phase-support', counts)
    write('phase-clocks', [checks[e] for e in sorted(used)])
    if effects:
        write('phase-grid', effects)
        write('phase-summary', audit)


if __name__ == '__main__':
    main()
