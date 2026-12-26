"""Cross-site conditional logit with a fixed outside option."""
from pathlib import Path
import sys
import numpy as np
from scipy.special import log_softmax
from scipy.optimize import minimize

OUT = 6


def read(folder):
    groups = {}
    for p in sorted(folder.glob('*.npz')):
        with np.load(p, allow_pickle=False) as a:
            key = 'repeat' if a['repeat'].item() else a['site'].item()
            r = {s: a[s] for s in ('x', 'k', 'y', 'disjoint')}
            groups.setdefault((key, a['day'].item()), []).append(r)
    data = {}
    for (group, day), files in sorted(groups.items()):
        r = {s: np.concatenate([f[s] for f in files]) for s in files[0]}
        assert np.bincount(r['y'], minlength=7)[:2].min() >= 20
        assert np.all((r['y'] == OUT) | (r['y'] < r['k']))
        data.setdefault(group, {})[day] = r
    assert [len(data[s]) for s in ('SAV', 'BLE', 'repeat')] == [7, 9, 4]
    return data


def prepare(r, width):
    i, j = np.where(np.arange(OUT) < r['k'][:, None])
    x = r['x'][i, j, :, :width]
    return i, j, np.c_[x.mean(1), abs(x[:, 0]-x[:, 1])]


def fit(train, width, intervention=None):
    full = {k: np.concatenate([r[k] for r in train]) for k in ('x', 'k', 'y')}
    i, j, x = prepare(full, width)
    y = full['y']
    weight = np.concatenate([np.full(len(r['y']), 1/len(r['y'])) for r in train])
    weight /= weight.mean()
    mu, sd = x.mean(0), x.std(0)
    sd[sd < 1e-9] = 1

    def design(a):
        return np.c_[np.ones(len(a)), (a-mu)/sd]

    def logp(rows, cols, z, w):
        logits = np.full((rows[-1]+1, OUT+1), -np.inf)
        logits[:, OUT] = 0
        logits[rows, cols] = z @ w
        return log_softmax(logits, axis=1)

    z = design(x)
    augment = (y < OUT) & (full['k'] >= 3)
    if intervention == 'weight':
        missing = y == OUT
        weight[missing] *= 1 + weight[augment].sum()/weight[missing].sum()
    elif intervention == 'remove':
        keep = augment[i] & (j != y[i])
        extra = len(y) + np.cumsum(augment)[i[keep]] - 1
        z = np.vstack([z, z[keep]])
        i, j = np.r_[i, extra], np.r_[j, j[keep]]
        weight = np.r_[weight, weight[augment]]
        y = np.r_[y, np.full(augment.sum(), OUT)]
    truth = (y[i] == j)
    index = np.arange(len(y))

    def loss(w):
        p = logp(i, j, z, w)
        grad = z.T @ ((np.exp(p[i, j])-truth)*weight[i])
        grad[1:] += w[1:]
        return -weight @ p[index, y] + .5*(w[1:]@w[1:]), grad

    opt = minimize(loss, np.zeros(z.shape[1]), method='L-BFGS-B', jac=True,
                   options={'ftol': 1e-15, 'gtol': 1e-8, 'maxiter': 2000, 'maxls': 100})
    if not opt.success:
        raise RuntimeError(opt.message)

    def predict(r):
        rows, cols, raw = prepare(r, width)
        return np.exp(logp(rows, cols, design(raw), opt.x))[:, :OUT]

    return predict


def select(p, budget=None):
    confidence = p.max(1)
    if budget is None:
        return np.where(confidence >= .95, p.argmax(1), OUT)
    indices = np.argsort(-confidence, kind='stable')[:budget]
    issued = np.full(len(p), OUT)
    issued[indices] = p[indices].argmax(1)
    return issued


def counts(y, p, ref):
    hit = (p == y) & (y < OUT)
    older = (y >= 2) & (y < OUT)
    absent = y == OUT
    issued = p < OUT
    lost = (ref == y) & ~absent & ~hit
    return np.array([len(y), issued.sum(), hit.sum(), (older & hit).sum(),
                     older.sum(), (absent & issued).sum(), absent.sum(), lost.sum()])


def score(r, models):
    probs = [m(r) for m in models]
    y = r['y']
    choices = [select(p) for p in probs]
    ref = choices[0]
    budget = min((p < OUT).sum() for p in (ref, choices[-1]))
    rows = [counts(y, p, ref) for p in choices]
    rows.extend(counts(y, select(probs[i], budget), select(probs[0], budget))
                for i in [0, -1])
    d = r['disjoint'].astype(bool)
    rows.extend(counts(y[d], p[d], ref[d]) for p in choices)
    return np.stack(rows)


def report(group, rows):
    total = sum(rows)
    for model, row in zip(('direct', 'TA', 'TAS', 'equal-direct', 'equal-TAS',
                           'separate-direct', 'separate-TA', 'separate-TAS'), total):
        print(group, model, *row)
    for row in rows:
        a, _, b = (total-row)[:3]
        print(group, 'omit', (b[2]-a[2])/b[0], b[2]/b[1], b[5]/b[6] if b[6] else None)


if __name__ == '__main__':
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
    import id_adeonline_neither as prior
    intervention = sys.argv[3] if len(sys.argv) > 3 else None
    if intervention not in (None, 'weight', 'remove'):
        raise ValueError('use weight or remove')
    data = read(Path(sys.argv[2]))
    original = []
    print('group model queries issues hits olderHits older absentErrors absent lost')
    for site in ('SAV', 'BLE', 'repeat'):
        train = list(data['BLE' if site == 'SAV' else 'SAV'].values())
        baseline = prior.fit([dict(x=r['x'][:, :2], y=np.minimum(2, r['y'])) for r in train])
        models = [lambda r: baseline(r['x'][:, :2])[:, :2], fit(train, 15), fit(train, 20, intervention)]
        daily = []
        for day, r in data[site].items():
            result = score(r, models)
            daily.append(result)
            for name, row in zip(('direct', 'TA', 'TAS'), result):
                print(day, name, *row)
        report(site, daily)
        if site != 'repeat':
            original.extend(daily)
    report('original', original)
