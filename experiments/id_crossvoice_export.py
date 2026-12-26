"""Write median observations per query and candidate, including unlinked rivals."""
from pathlib import Path
import json
import sys
import numpy as np

source, root = map(Path, sys.argv[1:])
sys.path[:0] = [str(Path(__file__).resolve().parent), str(source.resolve())]
import id_crossvoice as study
import id_twoarrays as cross
import adeon_listener as al
import adeon_attribution as model

study.cross = cross


def summarize(r, side, entries):
    raw = al.load_flac_4ch(root/'dual-audio'/r[side], r[side+'_sha256'])[:, 0].copy()
    band, env = al.preprocess_bandpass_env(raw)

    def feature(t):
        return model.extract_click_mono_features(t, raw, band, env)

    out = {}
    for key, times in entries.items():
        rows = []
        for t in times:
            ft, bg = feature(t), feature(t-.05)
            ft['background'] = bg['spec_full']
            ft['relative'] = ft['amp_pk_db']-bg['amp_pk_db']
            rows.append(ft)
        out[key] = {field: np.atleast_1d(np.median([v[field] for v in rows], axis=0)).tolist()
                    for field in (*study.FIELDS, 'relative')}
    return out


for row, offset in cross.selection(True):
    a = cross.windows(root/'twoarrays', row['first'], 0)
    b = cross.windows(root/'twoarrays', row['second'], offset)
    x, y, windows = {}, {}, []
    for j, (left, right) in enumerate(zip(a, b)):
        pool = {int(k): t[t >= 10] for k, t in right.items() if (t >= 10).sum() >= 3}
        links = study.linked(left, right)
        if len(pool) < 2 or not links:
            continue
        for key, _, early, _, _ in links:
            x[j, key] = early+15*j
        for label, late in pool.items():
            y[j, label] = late+15*j+offset
        windows.append((j, pool, links))
    if windows:
        xx = summarize(row, 'first', x)
        yy = summarize(row, 'second', y)
        for j, pool, links in windows:
            data = dict(first=row['first'], second=row['second'], window=j, offset=offset,
                        queries=[dict(track=int(k), target=int(label), guard=bool(g),
                                      marks=early.tolist(), **xx[j, k])
                                 for k, label, early, _, g in links],
                        candidates=[dict(track=k, marks=t.tolist(), **yy[j, k])
                                    for k, t in pool.items()])
            print(json.dumps(data, separators=(',', ':'), allow_nan=False))
