"""Recover a withheld cross-array timing link from other clicks."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import sys
import numpy as np

FIELDS = ('spec_full', 'amp_pk_db', 'spec_bp', 'ipi_cep_ms', 'background')


def linked(a, b):
    choices = {}
    for key, t in a.items():
        anchors = t[(t >= 2) & (t < 7)]
        if len(anchors) < 5:
            continue
        choice = cross.best_match(anchors, b)
        if choice is not None:
            choices[key] = choice
    freq = Counter(c[-1] for c in choices.values())
    result = []
    for key, (_, _, lag, label) in choices.items():
        late = b[label][b[label] >= 10]
        if freq[label] != 1 or len(late) < 3:
            continue
        t = a[key]
        early = t[(t >= 2) & (t < 7)]
        guard = t[(t >= 11.02) & (t < 13)] + lag/1000
        result.append((key, label, early, late, cross.count(guard, b[label]) > 0))
    return result


def summarize(path, digest, entries):
    raw = al.load_flac_4ch(path, digest)[:, 0].copy()
    band, env = al.preprocess_bandpass_env(raw)
    result = {}
    for key, times in entries.items():
        rows = []
        for t in times:
            ft = model.extract_click_mono_features(t, raw, band, env)
            ft['background'] = model.extract_click_mono_features(t-.05, raw, band, env)['spec_full']
            rows.append(ft)
        result[key] = [np.median([r[k] for r in rows], axis=0) for k in FIELDS]
    return result


def credit(u, v, w, z):
    direct = np.sum((u-w)**2) + np.sum((v-z)**2)
    swap = np.sum((u-z)**2) + np.sum((v-w)**2)
    return 1. if direct < swap else .5 if direct == swap else 0.


def collect(root):
    for r, offset in cross.selection(True):
        a = cross.windows(root/'twoarrays', r['first'], 0)
        b = cross.windows(root/'twoarrays', r['second'], offset)
        pairs, x, y = [], {}, {}
        for window, (left, right) in enumerate(zip(a, b)):
            links = linked(left, right)
            if len(links) < 2:
                continue
            for key, label, early, late, _ in links:
                x[window, key] = early+15*window
                y[window, label] = late+15*window+offset
            pairs.extend((window, u, v) for u, v in combinations(links, 2))
        if not pairs:
            continue
        xx = summarize(root/'dual-audio'/r['first'], r['first_sha256'], x)
        yy = summarize(root/'dual-audio'/r['second'], r['second_sha256'], y)
        for window, u, v in pairs:
            args = xx[window, u[0]], xx[window, v[0]], yy[window, u[1]], yy[window, v[1]]
            values = np.array([credit(*f) for f in zip(*args)])
            guarded = u[-1] and v[-1]
            print(r['first'], window, u[0], u[1], v[0], v[1], int(guarded), *values)
            yield r['first'].split('.')[1], window, guarded, values


def report(rows, restrict):
    windows = defaultdict(list)
    files = defaultdict(list)
    dates = defaultdict(list)
    for name, window, guarded, values in rows:
        if guarded or not restrict:
            windows[name, window].append(values)
    for (name, _), group in windows.items():
        files[name].append(np.mean(group, axis=0))
    for name, group in files.items():
        print('file', name, len(group), *np.mean(group, axis=0))
        dates[name[:8]].append(np.mean(group, axis=0))
    print('support', sum(map(len, windows.values())), len(windows), len(files), len(dates))
    if not dates:
        return
    daily = np.stack([np.mean(group, axis=0) for group in dates.values()])
    for i, d in enumerate(dates):
        print('date', d, *daily[i])
        if len(dates) > 1:
            print('omit', d, *np.delete(daily, i, axis=0).mean(axis=0))
    print('average', *daily.mean(0))
    flips = sorted(np.where(m, daily[:, 0], 1-daily[:, 0]).mean()
                   for m in product([True, False], repeat=len(daily)))
    print('reversal accuracies', *flips)


if __name__ == '__main__':
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
    import id_twoarrays as cross
    import adeon_listener as al
    import adeon_attribution as model
    print('file window x1 y1 x2 y2 guarded', *FIELDS)
    rows = list(collect(Path(sys.argv[2])))
    for restrict in (False, True):
        print('guarded only', restrict)
        report(rows, restrict)
