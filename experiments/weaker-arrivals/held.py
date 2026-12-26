"""Additional clips specified in held-plan.md. The primary comparison remains unchanged."""
import argparse
from datetime import date
import base64
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def held(tables, audio):
    from score import rows, check
    for file in ('inputs.sha256', 'held.sha256'):
        for line in (HERE/file).read_text().splitlines():
            digest, name = line.split()
            if name.endswith('.parquet') and file == 'inputs.sha256':
                continue
            check((tables if name.endswith('.parquet') else HERE.parent)/name, digest)
    test = rows(HERE/'held.csv')
    old = rows(HERE/'panel.csv')
    if len(test) != 12 or len({date.fromisoformat(r['recording'][:8]).isocalendar()[:2]
                               for r in old+test}) != 66:
        raise ValueError('Reconcile weeks')
    for r, obj, line in zip(test, rows(HERE/'held-objects.csv'),
                            (HERE/'held-audio.sha256').read_text().splitlines(), strict=True):
        digest, name = line.split()
        if name != Path(obj['name']).name or r['recording'] != obj['recording'] or r['recorder'] != obj['recorder']:
            raise ValueError('Object or clip mismatch')
        path = audio/name
        check(path, digest)
        with path.open('rb') as f:
            if (path.stat().st_size != int(obj['bytes']) or
                    base64.b64encode(hashlib.file_digest(f,'md5').digest()).decode() != obj['md5_base64']):
                raise ValueError(name)
        r.update(station=r['recorder'], name=name)
    return test


def analyze(data):
    print('pair site histories standard_clean | added backed restored spoiled net | unguarded_net same_count_level_net')
    values, control, added, found = [], [], 0, 0
    for r in data:
        def value(col):
            return int(r[col])
        def net(label):
            return value(label+'_restored') - value(label+'_spoiled')
        n = value('histories')
        k, b = value('recent_past_n'), value('recent_past')
        assert k == value('loud_past_n')
        added += k
        found += b
        gain = net('recent_past')
        values.append(100*gain/n)
        control.append(100*net('loud_past')/n)
        print(r['id'], r['site'], n, r['clean'], '|', k, b, r['recent_past_restored'],
              r['recent_past_spoiled'], f'{gain:+d}', '|', f"{net('recent'):+d}", f"{net('loud_past'):+d}")
    assert len(values) == 6 and sum(int(r['histories']) for r in data) == 749
    v = np.array(values)
    rng = np.random.default_rng(364526)
    lo, hi = np.percentile(rng.choice(v, size=(19999, 6)).mean(axis=1), [2.5,97.5])
    print('percentage points by pair', *(f'{x:+.5f}' for x in v))
    print(f'mean {v.mean():+.5f} 95% {lo:+.5f} to {hi:+.5f}')
    print('omit each pair', *(f'{x:+.5f}' for x in (v.sum()-v)/5))
    other = np.mean([x for x,r in zip(values,data) if r['site'] != 'HAT'])
    print(f'omit Hatteras {other:+.5f}, same-count level mean {np.mean(control):+.5f}')
    print('direction above same-count level in', sum(v>control), 'of 6')
    print('added', added, 'backed', found, 'unsupported', added-found)
    if added < 50:
        print('insufficient')
    else:
        print('supported' if all(v>0) and v.mean() >= 2 and found/added >= .75 else 'failed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tables', type=Path, nargs='?')
    parser.add_argument('audio', type=Path, nargs='?')
    parser.add_argument('--summary', action='store_true', help='read the published counts, no audio required')
    parser.add_argument('--cases', type=Path)
    args = parser.parse_args()
    if args.summary:
        with (HERE/'held-results.csv').open() as f:
            analyze(list(csv.DictReader(f)))
        return
    if not args.audio or not args.tables:
        parser.error('provide TABLES AUDIO or --summary')
    import duckdb
    from score import rows, pair
    test = held(args.tables, args.audio)
    sys.path.insert(0, str(HERE.parent/'adeon'))
    import lander

    meta = {r['recorder']:r for r in rows(HERE.parent/'whale-minutes/recorders.csv')}
    data = []
    with duckdb.connect(config={'threads':1}) as db:
        for i in range(0, len(test), 2):
            record = pair(test[i:i+2],lander,db,args.tables,args.audio,meta,None,guards=True)
            if record['histories'] != sum(int(r['histories']) for r in test[i:i+2]):
                raise ValueError('Reconcile baseline')
            data.append(record)
    analyze(data)
    if args.cases:
        with args.cases.open('x') as f:
            wr = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
            wr.writeheader()
            wr.writerows(data)


if __name__ == '__main__':
    main()
