"""Expand T-1570 rows using all eligible histories, within-file only."""
from pathlib import Path
import sys
import numpy as np


def expand(r, audio, al, base):
    times, labels, queries = r["times"], r["labels"], r["q"]
    band, env = al.preprocess_bandpass_env(audio)
    feat = [base.extract_click_mono_features(t, audio, band, env) for t in times]
    tracker, err = base.run_causal_mono_tracker(times, None, "ICI")
    n = len(queries)
    x = np.zeros((n, 6, 2, 20))
    k = np.zeros(n, int)
    y = np.full(n, 6, int)
    disjoint = np.zeros(n, bool)
    used = set()
    history = {}
    start = 0
    for m, query in enumerate(queries):
        j = query[-1]
        assert start <= j
        for i in range(start, j):
            history.setdefault(labels[i], []).append(i)
        start = j
        eligible = sorted((v[-1], v[-2]) for v in history.values()
                          if len(v) >= 2 and times[j]-times[v[-1]] >= .05
                          and times[j]-times[v[-2]] <= 2.5)[::-1]
        assert np.array_equal(query[:4], np.ravel(eligible[:2]))
        k[m] = len(eligible)
        marks = set(np.ravel(eligible)) | {j}
        if used.isdisjoint(marks):
            disjoint[m] = True
            used.update(marks)
        for rank, pair in enumerate(eligible):
            if labels[pair[0]] == labels[j]:
                y[m] = rank
            for z, i in enumerate(pair):
                timing = base.compute_ici_pair_features(
                    times[i], times[j], times, tracker[i], tracker[j], err[j])
                level, spec, _ = base.compute_non_ici_pair_features(feat[i], feat[j])
                x[m, rank, z] = np.r_[timing, level, spec]
    np.testing.assert_allclose(x[:, :2], r["x"], atol=1e-5, rtol=1e-5)
    np.testing.assert_array_equal(np.minimum(y, 2), r["y"])
    return dict(x=x, k=k, y=y, disjoint=disjoint)


def main(source, root, out):
    sys.path.insert(0, str(source.resolve()))
    import id_adeonline_ble as ble
    al = ble.al
    out.mkdir(exist_ok=True, parents=True)
    for repeat, manifest, sha, archive, raw in [
        (False, al.HOLDOUT_MANIFEST, source/"adeon-listener.sha256", "adeonline-data", "ADEON"),
        (True, ble.manifest(), ble.source/"audio.sha256", "ble-rep", "ADEON1152")
    ]:
        hashes = al.load_sha256_map(sha)
        for day in sorted({s.date_utc for s in manifest}):
            files = {}
            counts = np.zeros(3, int)
            for s in manifest:
                if s.date_utc != day:
                    continue
                key = Path(s.filename).stem if repeat else day
                with np.load(root/archive/(key+".npz"), allow_pickle=False) as f:
                    if len(f["q"]):
                        files[key] = s, dict(f)
                        counts += np.bincount(f["y"], minlength=3)
            if min(counts[:2]) < 20:
                continue
            for key, (s, r) in files.items():
                audio = al.load_flac_4ch(root/raw/s.filename, hashes[s.filename])[:, 0].copy()
                data = expand(r, audio, al, ble.extractor.base)
                np.savez(out/(key+".npz"), site=s.site, day=day, repeat=repeat, **data)
                print(key, len(data["y"]), data["k"].max(), data["disjoint"].sum(), flush=True)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
