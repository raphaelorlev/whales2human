"""Full candidate lists and held-date rejection for T-1608."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_crossvoice as study


def summaries(path, digest, entries):
    raw = al.load_flac_4ch(path, digest)[:, 0].copy()
    band, env = al.preprocess_bandpass_env(raw)

    def feature(t):
        return base.extract_click_mono_features(t, raw, band, env)

    values = {}
    for key, times in entries.items():
        ft = [feature(t) for t in times]
        spec = np.median([v['spec_full'] for v in ft], axis=0)
        level = np.array([v['amp_pk_db'] for v in ft])
        bg = np.array([feature(t-.05)['amp_pk_db'] for t in times])
        values[key] = spec, np.median(level), np.median(level-bg)
    return values


def collect(root):
    for r, offset in cross.selection(True):
        a = cross.windows(root/'twoarrays', r['first'], 0)
        b = cross.windows(root/'twoarrays', r['second'], offset)
        queries, x, y = [], {}, {}
        for j, (left, right) in enumerate(zip(a, b)):
            pool = {k: t[t >= 10] for k, t in right.items() if (t >= 10).sum() >= 3}
            if len(pool) < 2:
                continue
            for key, label, early, _, guard in study.linked(left, right):
                queries.append((j, key, label, guard, list(pool)))
                x[j, key] = early+15*j
                for k, late in pool.items():
                    y[j, k] = late+15*j+offset
        if not queries:
            continue
        xx = summaries(root/'dual-audio'/r['first'], r['first_sha256'], x)
        yy = summaries(root/'dual-audio'/r['second'], r['second_sha256'], y)
        for j, key, label, guard, pool in queries:
            dist = np.array([[np.sqrt(np.mean((u-v)**2)) for u, v in
                              zip(xx[j, key], yy[j, k])] for k in pool])
            assert np.isfinite(dist).all()
            target = pool.index(label)
            masked = np.delete(dist, target, axis=0)
            yield (r['first'].split('.')[1][:8], guard, len(pool),
                   dist[target], masked.min(0), (masked == masked.min(0)).sum(0) == 1)


def report(rows):
    day, guard, size, true, wrong, unique = map(np.array, zip(*rows))
    days = sorted(set(day))
    cutoff = np.zeros_like(true)
    for d in days:
        threshold = wrong[day != d].min(0)
        cutoff[day == d] = threshold
        print('exclusive cutoff', d, *threshold)
    print('list sizes', np.unique(size, return_counts=True))
    print('method sample date queries correct wrong withheld maskedIssues')
    for i, method in enumerate(('spectrum', 'level', 'relative')):
        for name, thresholds, mask in [('mandatory', np.inf, size > 1),
                                       ('held', cutoff[:, i], size > 1),
                                       ('guard', cutoff[:, i], guard)]:
            hit = (true[:, i] < wrong[:, i]) & (true[:, i] < thresholds)
            false = unique[:, i] & (wrong[:, i] < thresholds)
            error = false & (wrong[:, i] < true[:, i])
            for d in days+['all']:
                keep = mask if d == 'all' else mask & (day == d)
                print(method, name, d, keep.sum(), hit[keep].sum(), error[keep].sum(),
                      (~(hit | error))[keep].sum(), false[keep].sum())


if __name__ == '__main__':
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
    import id_twoarrays as cross
    import adeon_listener as al
    import adeon_attribution as base
    study.cross = cross
    report(list(collect(Path(sys.argv[2]))))
