"""Additional intervals, sensor and noise checks after T-1608 primary."""
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_crossvoice as study


def segments(folder, filename, offset):
    with np.load(folder/(Path(filename).stem+'.npz')) as z:
        t, label = z['times']-offset, z['labels']
    for start in range(0, 195, 15):
        ok = (t >= start) & (t < start+15)
        yield {key: t[ok & (label == key)]-start for key in np.unique(label[ok])}


def power(raw, t):
    c = round(t*16000)
    x = raw[c-64:c+64].astype(float)
    psd = abs(np.fft.rfft((x-x.mean())*np.hanning(128), n=256))**2
    hz = np.fft.rfftfreq(256, 1/16000)
    edges = np.linspace(500, 7800, 13)
    return np.array([psd[(hz >= low) & (hz < high)].mean()
                     for low, high in zip(edges, edges[1:])])


def summaries(root, filename, sha, samples):
    raw = al.load_flac_4ch(root/'dual-audio'/filename, sha)
    answer = {}
    for ch in (0, 1):
        signal = raw[:, ch].copy()
        band, env = al.preprocess_bandpass_env(signal)
        for key, times in samples.items():
            features = [base.extract_click_mono_features(t, signal, band, env) for t in times]
            if ch == 1:
                answer[key].append(np.median([v['spec_full'] for v in features], axis=0))
                continue
            noise = [base.extract_click_mono_features(t-.05, signal, band, env) for t in times]
            background = np.median([power(signal, t-.05) for t in times], axis=0)
            for t, f, n in zip(times, features, noise):
                f['background'] = n['spec_full']
                p = power(signal, t)
                corrected = np.maximum(.01*p, p-background)
                vec = 10*np.log10(corrected/corrected.sum()+1e-12)
                f['corrected'] = vec-vec.mean()
                f['relative'] = f['amp_pk_db']-n['amp_pk_db']
            answer[key] = [np.median([v[k] for v in features], axis=0)
                           for k in (*study.FIELDS, 'corrected', 'relative')]
        del band, env
    return answer


def collect(root):
    primary = {r['first'] for r, _ in cross.selection(True)}
    for r, offset in cross.selection(False):
        offset -= 51
        assert float(r['seconds'])+51 >= 195
        left = segments(root/'twoarrays', r['first'], 0)
        right = segments(root/'twoarrays', r['second'], offset)
        x, y, trials = {}, {}, []
        for j, (a, b) in enumerate(zip(left, right)):
            links = study.linked(a, b)
            if len(links) < 2:
                continue
            for i, k, early, late, _ in links:
                x[j, i] = early+15*j
                y[j, k] = late+15*j+offset
                if len(a[i][a[i] >= 10]) >= 3 and len(b[k][b[k] < 5]) >= 3:
                    x[j, i, 1] = a[i][a[i] >= 10]+15*j
                    y[j, k, 1] = b[k][b[k] < 5]+15*j+offset
            trials.extend((j, u, v) for u, v in combinations(links, 2))
        if not trials:
            continue
        xx = summaries(root, r['first'], r['first_sha256'], x)
        yy = summaries(root, r['second'], r['second_sha256'], y)
        seen = set()
        for j, u, v in trials:
            group = 'tail' if j >= 10 else 'primary' if r['first'] in primary else 'screen'
            key = group, tuple(sorted([u[:2], v[:2]]))
            fresh = key not in seen
            seen.add(key)
            for suffix in [(), (1,)]:
                if not all((j, c[0])+suffix in xx for c in (u, v)):
                    continue
                args = [d[(j, c[idx])+suffix] for d, idx in ((xx, 0), (yy, 1)) for c in (u, v)]
                scores = np.array([study.credit(*f) for f in zip(*args)])
                assert np.isfinite(scores).all()
                yield group, r['first'].split('.')[1], j, u[-1] and v[-1], fresh, bool(suffix), scores


def report(rows):
    print('sample pairs windows files dates', *study.FIELDS, 'corrected relative channel2')
    for group in ('primary', 'screen', 'screen-late', 'tail'):
        for method in ('all', 'unique', 'reverse', 'guard'):
            window = {}
            n = 0
            for g, file, j, guard, fresh, rev, scores in rows:
                if group == 'screen-late':
                    if g != 'screen' or j < 5:
                        continue
                elif group != g:
                    continue
                if (method == 'reverse') != rev or (method == 'guard' and not guard):
                    continue
                if method == 'unique' and not fresh:
                    continue
                window.setdefault((file, j), []).append(scores)
                n += 1
            files, dates = {}, {}
            for (file, j), group_scores in window.items():
                files.setdefault(file, []).append(np.mean(group_scores, axis=0))
            for file, values in files.items():
                dates.setdefault(file[:8], []).append(np.mean(values, axis=0))
            daily = {k:np.mean(v, axis=0) for k, v in dates.items()}
            out = list(daily.values())
            print(group, method, n, len(window), len(files), len(dates),
                  *(np.mean(out, axis=0).round(6) if out else []))
            if method == 'all':
                for i, (day, values) in enumerate(daily.items()):
                    print('day', day, *values.round(6))
                    if len(daily) > 1:
                        print('omit', day, *np.delete(out, i, axis=0).mean(0).round(6))


if __name__ == '__main__':
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
    import id_twoarrays as cross
    import adeon_listener as al
    import adeon_attribution as base
    study.cross = cross
    rows = list(collect(Path(sys.argv[2])))
    report(rows)
