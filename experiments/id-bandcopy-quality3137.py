"""Held-field controls for absolute quality and click counts on #3144."""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
FEATURES = ('level_db', 'noise_db', 'sharp_db', 'clicks')
_BASE = None


def load(folder=HERE):
    global _BASE
    folder = Path(folder)
    driver = folder/'id-bandcopy-out3137.py'
    if sha256(driver.read_bytes()).hexdigest() != '6134917c1450bde9fd1ead573f314bbd6ee521fd115efee3f93351be533fce33':
        raise ValueError(driver)
    _BASE = runpy.run_path(str(driver))
    rows = _BASE['load'](folder)
    catalogue = defaultdict(list)
    with (folder/'hawaii-codas.csv').open() as f:
        for record in csv.DictReader(f):
            catalogue[record['encounter'], record['start']].append(record)
    for r in rows:
        quality = []
        for slot in ('query', 'recent', 'older'):
            call, = catalogue[r['encounter'], r[slot]]
            quality.extend(float(call[k]) for k in FEATURES)
        x = r['x']
        r['x'] = np.r_[x[:7], quality, x[7:]]
        assert r['x'].shape == (21,) and np.all(np.isfinite(r['x']))
    return rows


def split(rows, field, omit=None):
    return _BASE['split'](rows, field, omit)


def fit(train, test):
    if not train:
        return {name: np.full(len(test), np.nan) for name in ('quality', 'sound')}
    y = np.array([r['y'] for r in train])
    assert None not in y
    x = np.stack([r['x'] for r in train])
    z = np.stack([r['x'] for r in test])
    out = {}
    for model, n in [('quality', 19), ('sound', 21)]:
        out[model] = (_BASE['logistic'](x[:, :n], y, z[:, :n]) if np.ptp(y)
                      else np.full(len(test), (y.sum()+.5)/(len(y)+1)))
    return out


def evaluate(rows, omit=None):
    out = []
    for field in sorted({r['field'] for r in rows} - {omit}):
        train, test = split(rows, field, omit)
        p = fit(train, test)
        for i, r in enumerate(test):
            out.append(dict(r, train_n=len(train), train_outside=sum(t['y'] for t in train),
                            **{k: float(v[i]) for k, v in p.items()}))
    return out


def summarize(rows, omit='', field='all'):
    valid = [r for r in rows if r['y'] is not None and r['train_n']]
    out = dict(omitted=omit, field=field, n=len(rows),
               train_n=rows[0]['train_n'] if field != 'all' else '',
               train_outside=rows[0]['train_outside'] if field != 'all' else '',
               unresolved=sum(r['y'] is None for r in rows),
               unsupported=sum(not r['train_n'] for r in rows),
               scored=len(valid), outside=sum(r['y'] for r in valid))
    y = np.array([r['y'] for r in valid])
    for key in ('quality', 'sound'):
        p = np.array([r[key] for r in valid])
        assert np.all((0 < p) & (p < 1))
        out[key+'_loss'] = f'{-np.mean(np.where(y, np.log(p), np.log1p(-p))):.6f}' if valid else ''
        out[key+'_brier'] = f'{np.mean((p-y)**2):.6f}' if valid else ''
    return out


def write(suffix, rows):
    file = HERE/(Path(__file__).stem+suffix+'.csv')
    with file.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path, nargs='?', default=HERE)
    args = parser.parse_args()
    rows = load(args.folder)
    scored = evaluate(rows)
    summary = [summarize(scored)]
    for field in sorted({r['field'] for r in rows}):
        summary.append(summarize([r for r in scored if r['field'] == field], field=field))
        summary.append(summarize(evaluate(rows, field), omit=field))
    write('', summary)
    keys = ('field', 'date', 'encounter', 'query', 'label', 'train_n', 'train_outside')
    write('-predictions', [{**{k: r[k] for k in keys},
                            **{k: format(r[k], '.6f') for k in ('quality', 'sound')}} for r in scored])


if __name__ == '__main__':
    main()
