"""Held-field direction probabilities on the #3144 120 s panel."""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
MODELS = ('prevalence', 'context', 'sound')
HASH = {
    'id-bandcopy-sound-hold-queries': '75a68567fc9f6728aad5f6593906a09e34d1377a5a69eeee4977c96d28519d01',
    'hawaii-codas-encounters': '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
    'hawaii-codas-minutes': 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8',
    'hawaii-codas': '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0',
}


def load(folder=HERE):
    def read(name):
        data = (Path(folder)/(name+'.csv')).read_bytes()
        if sha256(data).hexdigest() != HASH[name]:
            raise ValueError(name)
        return csv.DictReader(data.decode().splitlines())

    fields = {r['encounter']: r['field_encounter'] for r in read('hawaii-codas-encounters')}
    minutes = defaultdict(list)
    for r in read('hawaii-codas-minutes'):
        minutes[r['encounter']].append((float(r['start']), float(r['seconds']), r['file']))
    calls = defaultdict(list)
    for r in read('hawaii-codas'):
        calls[r['encounter'], r['start']].append(r)

    def start_file(e, t):
        start, length, f = max(m for m in minutes[e] if m[0] <= t)
        assert f and t < start+length
        return f

    out = []
    for r in read('id-bandcopy-sound-hold-queries'):
        if (r['method'], r['window']) != ('best', '120'):
            continue
        e = r['encounter']
        assert fields[e] and r['date'] == e[:10]
        q, a, b = [calls[e, r[k]] for k in ('query', 'recent', 'older')]
        assert len(q) == len(a) == len(b) == 1
        ref = [a[0], b[0]]
        t = float(r['query'])
        f = start_file(e, t)
        ages = [t-float(p['end']) for p in ref]
        assert min(ages) > 0
        matches = [start_file(e, float(p['start'])) == f for p in ref]
        levels = [abs(float(p['level_db'])-float(q[0]['level_db'])) for p in ref]
        sep = abs(float(a[0]['delay_ms'])-float(b[0]['delay_ms']))
        x = np.array([*np.log1p(ages), *matches, *levels, sep, float(r['best']), abs(float(r['gap']))])
        assert np.isfinite(x).all()
        y = {'outside': 1, 'stay': 0, 'turn': 0, 'unresolved': None}[r['label']]
        out.append(dict(r, x=x, y=y, field=fields[e], files=frozenset(m[2] for m in minutes[e])))
    assert len(out) == len({(r['encounter'], r['query']) for r in out}) == 235
    assert [sum(r['y'] == y for r in out) for y in (0, 1, None)] == [121, 44, 70]
    return out


def split(rows, field, omit=None):
    assert field != omit
    test = [r for r in rows if r['field'] == field]
    days = {r['date'] for r in test}
    files = set().union(*(r['files'] for r in test))
    train = [r for r in rows if r['field'] not in (field, omit) and r['y'] is not None
             and r['date'] not in days and files.isdisjoint(r['files'])]
    return train, test


def logistic(x, y, z):
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[np.ptp(x, axis=0) == 0] = 1.
    design = np.column_stack((np.ones(len(x)), (x-center)/scale))

    def objective(w):
        logits = design @ w
        loss = np.sum(np.logaddexp(0., logits)-y*logits) + .5*(w[1:] @ w[1:])
        grad = design.T @ (expit(logits)-y)
        grad[1:] += w[1:]
        return loss, grad

    fit = minimize(objective, np.zeros(design.shape[1]), method='BFGS',
                   jac=True, options={'gtol': 1e-10})
    assert np.linalg.norm(fit.jac, np.inf) < 1e-6
    return expit(fit.x[0]+((z-center)/scale) @ fit.x[1:])


def predict(train, test):
    if not train:
        return {k: np.full(len(test), np.nan) for k in MODELS}
    y = np.array([r['y'] for r in train])
    p = np.full(len(test), (y.sum()+.5)/(len(y)+1))
    out = {'prevalence': p}
    x = np.stack([r['x'] for r in train])
    z = np.stack([r['x'] for r in test])
    for name, n in [('context', 7), ('sound', 9)]:
        out[name] = logistic(x[:, :n], y, z[:, :n]) if np.ptp(y) else p.copy()
    return out


def evaluate(rows, omit=None):
    out = []
    for field in sorted({r['field'] for r in rows} - {omit}):
        train, test = split(rows, field, omit)
        predictions = predict(train, test)
        for i, r in enumerate(test):
            out.append(dict(r, train_n=len(train), train_outside=sum(t['y'] for t in train),
                            **{k: float(v[i]) for k, v in predictions.items()}))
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
    for key in MODELS:
        p = np.array([r[key] for r in valid])
        assert np.all((0 < p) & (p < 1))
        out[key+'_loss'] = round(float(-np.mean(np.where(y, np.log(p), np.log1p(-p)))), 9) if valid else ''
        out[key+'_brier'] = round(float(np.mean((p-y)**2)), 9) if valid else ''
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
    rows = load(parser.parse_args().folder)
    scored = evaluate(rows)
    summary = [summarize(scored)]
    for field in sorted({r['field'] for r in rows}):
        summary.append(summarize([r for r in scored if r['field'] == field], field=field))
        summary.append(summarize(evaluate(rows, field), omit=field))
    write('', summary)
    keys = ('field', 'date', 'encounter', 'query', 'label', 'train_n', 'train_outside')
    write('-predictions', [{**{k: r[k] for k in keys},
                            **{k: round(r[k], 9) for k in MODELS}} for r in scored])


if __name__ == '__main__':
    main()
