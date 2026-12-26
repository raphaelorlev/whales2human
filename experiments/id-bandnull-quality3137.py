"""Restrict #3144 field folds to completely earlier field encounters."""
from collections import defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
import argparse
import csv
import runpy

import numpy as np


def helper(folder, filename, digest):
    path = folder / filename
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return runpy.run_path(str(path))


def bounds(folder):
    with (folder/'hawaii-codas-encounters.csv').open() as f:
        field = {r['encounter']: r['field_encounter'] for r in csv.DictReader(f)}
    dates = defaultdict(set)
    for e, name in field.items():
        dates[name].add(e[:10])
    with (folder/'hawaii-codas-minutes.csv').open() as f:
        for r in csv.DictReader(f):
            name = field[r['encounter']]
            start = datetime.strptime(
                r['file'].split('_', 1)[1], '%Y%m%d_%H%M%S_%f')
            last = start + timedelta(seconds=float(r['seconds']), microseconds=-1)
            dates[name].update([start.date().isoformat(), last.date().isoformat()])
    return {f: (min(v), max(v)) for f, v in dates.items()}


def summarize(rows, scope, supported=True, equal=False):
    valid = [r for r in rows if r['y'] is not None]
    out = dict(scope=scope, weight='field' if equal else 'query',
               first='', last='', train_fields='', train_end='', train_n='', train_outside='',
               n=len(rows), unresolved=len(rows)-len(valid), resolved=len(valid),
               outside=sum(r['y'] for r in valid), scored=len(valid) if supported else 0)
    y = np.array([r['y'] for r in valid])
    groups = np.array([r['field'] for r in valid])

    def avg(values):
        value = (np.mean([values[groups == f].mean() for f in np.unique(groups)])
                 if equal else values.mean())
        return format(value, '.6f')

    for method in ('context', 'context_sound', 'quality', 'quality_sound'):
        loss = brier = ''
        if supported and valid:
            p = np.array([r[method] for r in valid])
            assert np.all((0 < p) & (p < 1))
            loss = avg(-np.where(y, np.log(p), np.log1p(-p)))
            brier = avg((p-y)**2)
        out[method+'_loss'] = loss
        out[method+'_brier'] = brier
    return out


def evaluate(folder):
    q = helper(folder, 'id-bandcopy-quality3137.py',
               '01a92dce636a9a7418d7849ee7f55b82658d2cc67a180b739849267c6a4c3636')
    base = helper(folder, 'id-bandcopy-out3137.py',
                  '6134917c1450bde9fd1ead573f314bbd6ee521fd115efee3f93351be533fce33')
    rows = q['load'](folder)
    dates = bounds(folder)
    earlier = {(r['encounter'], r['query']): r for r in base['load'](folder)}

    def narrow(group):
        out = []
        for r in group:
            old = earlier[r['encounter'], r['query']]
            assert np.array_equal(old['x'], np.r_[r['x'][:7], r['x'][-2:]])
            out.append(old)
        return out

    saved = []
    for field in sorted({r['field'] for r in rows}, key=dates.get):
        first, last = dates[field]
        pool, test = q['split'](rows, field)
        train = [r for r in pool if dates[r['field']][1] < first]
        names = {r['field'] for r in train}
        ok = {r['y'] for r in train} == {0, 1}
        if ok:
            a = base['predict'](narrow(train), narrow(test))
            b = q['fit'](train, test)
            test = [dict(r, context=a['context'][i], context_sound=a['sound'][i],
                         quality=b['quality'][i], quality_sound=b['sound'][i])
                    for i, r in enumerate(test)]
            saved.extend(test)
        yield dict(summarize(test, field, ok), first=first, last=last,
                   train_fields=len(names), train_end=max((dates[k][1] for k in names), default=''),
                   train_n=len(train), train_outside=sum(r['y'] for r in train))
    for equal in (False, True):
        yield summarize(saved, 'all_supported', equal=equal)
    for name in sorted({r['field'] for r in saved}, key=dates.get):
        yield summarize([r for r in saved if r['field'] != name], 'without_'+name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path, nargs='?', default=Path(__file__).resolve().parent)
    output = list(evaluate(parser.parse_args().folder))
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)
