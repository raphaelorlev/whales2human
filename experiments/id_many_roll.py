"""Five-mark replay using the same expanded truth for all policies."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_many as many
from id_many import OUT


def blocks(r):
    times, labels = r['times'], r['labels']
    history, used = {}, set()
    end, cursor = -1, 0
    for q in r['q']:
        j = q[-1]
        if q.min() <= end or j + 5 > len(times):
            continue
        end = j + 4
        for i in range(cursor, j):
            history.setdefault(labels[i], []).append(i)
        cursor = j
        seed = sorted(([h[-1], h[-2]] for h in history.values()
                       if len(h) >= 2 and times[j]-times[h[-1]] >= .05
                       and times[j]-times[h[-2]] <= 2.5), reverse=True)
        assert np.array_equal(np.ravel(seed[:2]), q[:4])
        marks = set(range(j, j+5)) | set(np.ravel(seed))
        if not used.isdisjoint(marks):
            continue
        used.update(marks)
        ids = [labels[h[0]] for h in seed]
        truth = [ids.index(k) if k in ids else OUT for k in labels[j:j+5]]
        yield j, seed, truth


def replay(r, raw, prior, model, base, al):
    rows = list(blocks(r))
    t = r['times']
    band, env = al.preprocess_bandpass_env(raw)
    features = [base.extract_click_mono_features(ts, raw, band, env) for ts in t]
    tracker, err = base.run_causal_mono_tracker(t, None, 'ICI')
    cache = {}

    def pair(i, j):
        if (i, j) not in cache:
            timing = base.compute_ici_pair_features(t[i], t[j], t, tracker[i], tracker[j], err[j])
            level, spec, _ = base.compute_non_ici_pair_features(features[i], features[j])
            cache[i, j] = np.r_[timing, level, spec]
        return cache[i, j]

    out = np.full((len(rows), 4, 5), OUT, int)
    if not rows:
        return out
    out[:, 0] = [row[2] for row in rows]
    for mode in (1, 2, 3):
        histories = [seed.copy() for _, seed, _ in rows]
        for step in range(5):
            x = np.zeros((len(rows), OUT, 2, 20))
            mapping = np.full((len(rows), OUT+1), OUT)
            for n, (start, _, _) in enumerate(rows):
                j = start + step
                slot = 0
                for a, hist in enumerate(histories[n][:2 if mode == 1 else OUT]):
                    if all(.05 <= t[j]-t[i] <= 2.50 for i in hist):
                        x[n, slot] = [pair(i, j) for i in hist]
                        mapping[n, slot] = a
                        slot += 1
            k = (mapping < OUT).sum(1)
            idx = np.flatnonzero(k >= 2)
            if len(idx):
                p = (prior(x[idx, :2])[:, :2] if mode == 1 else model(dict(x=x[idx], k=k[idx])))
                out[idx, mode, step] = mapping[idx, many.select(p)]
            for n, (start, _, _) in enumerate(rows):
                a = out[n, 0 if mode == 3 else mode, step]
                if a < OUT:
                    histories[n][a] = [start+step, histories[n][a][0]]
    assert np.array_equal(out[:, 2, 0], out[:, 3, 0])
    return out


def report(group, arr, steps=True):
    for step in range(6 if steps else 1):
        a = arr[:, :, step-1:step] if step else arr
        y = a[:, 0]
        for i, method in enumerate(('direct', 'weight', 'oracle'), 1):
            p = a[:, i]
            good = (p == y) & (y < OUT)
            print(group, method, step, len(y), good.sum(), (p < OUT).sum(),
                  ((p < OUT) & (y == OUT)).sum(), (y == OUT).sum(),
                  (p == y).all(1).sum())


def main(root):
    import id_adeonline_repeat as rep
    from id_adeonline_extract import base, al
    data = many.read(root/'many')
    original = {}
    print('subset mode step blocks hits issues false_nonseed nonseed exact')
    for site in ('BLE', 'SAV', 'repeat'):
        train = list(data['BLE' if site == 'SAV' else 'SAV'].values())
        prior = rep.direct.fit([dict(x=r['x'][:, :2], y=np.minimum(2, r['y'])) for r in train])
        model = many.fit(train, 20, 'weight')
        if site == 'repeat':
            raw, cache = root/'ADEON1152', root/'ble-rep'
            hashes = al.load_sha256_map(rep.source/'audio.sha256')
            specs = rep.manifest()
        else:
            raw, cache = root/'ADEON', root/'adeonline-data'
            hashes = al.load_sha256_map(Path(sys.argv[1])/'adeon-listener.sha256')
            specs = [s for s in al.HOLDOUT_MANIFEST if s.site == site]
        daily = {}
        for day in data[site]:
            rows = []
            for s in specs:
                if s.date_utc != day:
                    continue
                key = Path(s.filename).stem if site == 'repeat' else day
                r = rep.read(cache/(key+'.npz'))
                audio = al.load_flac_4ch(raw/s.filename, hashes[s.filename])[:, 0].copy()
                rows.append(replay(r, audio, prior, model, base, al))
            daily[day] = np.concatenate(rows)
            report(day, daily[day])
        report(site, np.concatenate(list(daily.values())))
        if site != 'repeat':
            original.update(daily)
        else:
            omissions(site, daily)
    report('original', np.concatenate(list(original.values())))
    omissions('original', original)


def omissions(site, daily):
    for day in daily:
        report(site+'-omit-'+day, np.concatenate([r for d, r in daily.items() if d != day]), False)


if __name__ == '__main__':
    sys.path.insert(1, str(Path(sys.argv[1]).resolve()))
    main(Path(sys.argv[2]))
