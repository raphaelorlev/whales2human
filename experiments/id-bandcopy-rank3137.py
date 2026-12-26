"""Within-field AUC on frozen #3144 predictions, including the disjoint-file subset."""
import argparse
import csv
from hashlib import sha256
from math import log
from pathlib import Path
import runpy
from statistics import mean

METHODS = ('context', 'sound', 'quality', 'quality_sound')


def load(folder):
    helper = folder/'id-masterpeak-quality3137.py'
    if sha256(helper.read_bytes()).hexdigest() != 'f1ce7c7cc22ef2a11cdfa4aa01ed84ba8b2fa5ad6259fd2dfdefe6c5322f6565':
        raise ValueError(helper)
    rows = runpy.run_path(str(helper))['data'](folder, None)
    data = (folder/'id-bandcopy-quality3137-predictions.csv').read_bytes()
    if sha256(data).hexdigest() != 'ef8fb7113804b67b3418a1bc8a89b5fb2fdf9a084e636a34efe91d153defef1e':
        raise ValueError('quality predictions')
    quality = list(csv.DictReader(data.decode().splitlines()))
    index = {(r['encounter'], r['query']): r for r in quality}
    assert len(quality) == len(index) == len(rows) == 235
    for r in rows:
        other = index.pop((r['encounter'], r['query']))
        assert all(r[k] == other[k] for k in ('date', 'field', 'label', 'train_n', 'train_outside'))
        r.update(quality=other['quality'], quality_sound=other['sound'])
        for key in METHODS:
            r[key] = float(r[key])
            assert 0 <= r[key] <= 1
    assert not index
    return rows


def summary(rows, panel, group):
    a = [r for r in rows if r['label'] == 'outside']
    b = [r for r in rows if r['label'] in ('stay', 'turn')]
    pairs = {}
    for f in sorted({r['field'] for r in a} & {r['field'] for r in b}):
        pairs[f] = [(x, y) for x in a if x['field'] == f for y in b if y['field'] == f]
    n = sum(map(len, pairs.values()))
    out = dict(panel=panel, group=group, total=len(rows), outside=len(a), represented=len(b),
               unresolved=len(rows)-len(a)-len(b), fields=len(pairs), pairs=n,
               paired_outside=sum(x['field'] in pairs for x in a),
               paired_represented=sum(y['field'] in pairs for y in b))
    for key in METHODS:
        points = {f: [(x[key] > y[key]) + .5*(x[key] == y[key]) for x, y in candidates]
                  for f, candidates in pairs.items()}
        out[key+'_ties'] = sum(p.count(.5) for p in points.values())
        out[key+'_pairs'] = mean(v for p in points.values() for v in p) if n else ''
        out[key+'_fields'] = mean(map(mean, points.values())) if n else ''
        out[key+'_outside_loss'] = mean(-log(x[key]) if x[key] else float('inf') for x in a) if a else ''
    return {k: format(v, '.6f') if isinstance(v, float) else v for k, v in out.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path, nargs='?', default=Path(__file__).resolve().parent)
    rows = load(parser.parse_args().folder)
    output = []
    for panel in ('all', 'disjoint'):
        part = [r for r in rows if panel == 'all' or r['group'] == panel]
        output.append(summary(part, panel, 'pooled'))
        for f in sorted({r['field'] for r in rows}):
            output.append(summary([r for r in part if r['field'] == f], panel, f))
            output.append(summary([r for r in part if r['field'] != f], panel, 'without_'+f))
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)


if __name__ == '__main__':
    main()
