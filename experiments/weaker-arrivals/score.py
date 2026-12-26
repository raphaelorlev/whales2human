"""Replay the fixed mixtures. See plan.md for the measurement and diagnostic."""
import argparse
import csv
import hashlib
import sys
from datetime import date
from pathlib import Path

import duckdb
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from recent import ANGLE, FS, Peaks, distance, candidates, recent, add, loudest, separate


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def check(path, digest):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError('Unexpected version of ' + path.name)


def prepare(tables, audio):
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest, name = line.split()
        check((tables if name.endswith('.parquet') else HERE.parent)/name, digest)
    panel = rows(HERE/'panel.csv')
    if len(panel) != 54 or len({date.fromisoformat(r['recording'][:8]).isocalendar()[:2]
                               for r in panel}) != 54:
        raise ValueError('Check weeks')
    for r in panel:
        check(audio/Path(r['name']).name, r['sha256'])
    return panel


def hear(lander, wave, cal, low=False):
    d, floor = lander.detect(wave, thr=7.5 if low else 15.)
    good = lander.usable(d).astype('f4')
    p, u = lander.directions(good, cal, 11.8 - 10*np.log10(2) if low else 11.8)
    ok = p[:, 8] < 4.6
    t = np.rint(p[ok, 0].astype(float) * FS).astype(int) - 2*FS
    return (Peaks(t, u[ok], p[ok, 1].astype(float), p[ok, 7].astype(float)),
            np.median(floor[2:122]), d)


def read(r, audio):
    with sf.SoundFile(audio/Path(r['name']).name) as f:
        if f.channels != 4 or f.samplerate != FS:
            raise ValueError('Wrong format')
        f.seek((int(r['start'])-2)*FS)
        x = f.read(124*FS, dtype='float32')
    if x.shape != (124*FS, 4):
        raise ValueError('Incomplete clip')
    return x.T


def calibration(lander, r):
    corner = int(r['corner'])-1
    ends = [k for k in (1,2,3) if k != corner]+[0]
    lengths = np.array([float(r[k]) for k in ('x_cm', 'y_cm', 'up_cm')])/100
    return {'T': (lander.VERT[ends] - lander.VERT[corner])/lengths[:, None]}


def matches(q, ref, tolerance=16):
    if not len(ref.t):
        return np.zeros(len(q.t), bool)
    i = ref.t.searchsorted(q.t-tolerance).clip(max=len(ref.t)-1)
    return (abs(ref.t[i]-q.t) <= tolerance) & ((ref.u[i]*q.u).sum(1) >= ANGLE)


def anchors(db, folder, r, solo):
    """Evaluation only. Recover the isolated mark sequence of #3615."""
    data = db.execute("""
        SELECT second, x, y, up FROM read_parquet(?)
        WHERE recording = ? AND whale >= 0 AND NOT echo ORDER BY second
    """, [str(folder/(r['station']+'.parquet')), r['recording']]).fetchnumpy()
    t = np.rint(data['second'].astype(float)*FS).astype(int) - FS*int(r['start'])
    u = np.column_stack([data[c] for c in ('x','y','up')]).astype(float)
    u /= np.linalg.norm(u, axis=1)[:, None]
    use = (t >= 0) & (t < 120*FS)
    q = Peaks(t, u, t, t).take(use)
    if "marks" in r and int(r["marks"]) != len(q.t):
        raise ValueError("Check held mark count")
    if not matches(q, solo, 1).all():
        raise ValueError('Reconcile solo marks with #3615')
    ref = solo.take(solo.t.searchsorted(q.t-1))
    idx = np.lib.stride_tricks.sliding_window_view(np.arange(len(q.t)), 6)
    gaps = np.diff(q.t[idx], axis=1)
    m = np.median(gaps, axis=1)
    ok = (m >= 4800) & (m <= 19200) & (4*abs(gaps-m[:, None]).max(1) <= m)
    return ref, idx[ok]


def clean_gaps(ref, peaks):
    """No inserted peak along the interpolated reference direction."""
    clean = np.ones(len(ref.t)-1, bool)
    pos = ref.t.searchsorted(peaks.t)-1
    for j in np.flatnonzero((pos >= 0) & (pos < len(clean))):
        i, t = pos[j], peaks.t[j]
        a, b = ref.t[i:i+2]
        if a+16 < t < b-16:
            mid = (b-t)*ref.u[i] + (t-a)*ref.u[i+1]
            if peaks.u[j] @ mid >= ANGLE * np.linalg.norm(mid):
                clean[i] = False
    return clean


def sets(ref, idx, peaks):
    found = matches(ref, peaks)[idx].all(axis=1)
    clean = clean_gaps(ref, peaks)[idx[:, :-1]].all(axis=1)
    return found, found & clean


def barriers(mark, d, cal, lander):
    """Stages in the pre-plan diagnostic, for one unmatched reference mark."""
    t, u = mark
    j = np.searchsorted(d[:, 0], (t+2*FS-16)/FS)
    if j == len(d) or abs(round(d[j, 0]*FS)-2*FS-t) > 16:
        return 0
    q = lander.usable(d[j:j+1]).astype('f4')
    if not len(q):
        return 1
    kept, vector = lander.directions(q, cal, 0)
    if not len(kept):
        return 2
    if q[0,8] >= np.float32(4.6):
        return 3
    if q[0,1] <= np.float32(11.8):
        return 4
    assert u @ vector[0] < ANGLE
    return 5


def pair(row, lander, db, tables, audio, meta, diagnostic, guards=False):
    a,b = row
    assert a['station']==b['station'] and a['pair']==b['pair']
    cal = calibration(lander, meta[a['station']])
    x, y = (read(r, audio) for r in row)
    left, right = (hear(lander, v, cal) for v in (x, y))
    solo = [left[0], right[0]]
    g = np.sqrt(left[1]/right[1])
    mixed = ((x.astype(float)+g*y.astype(float))/(1+g)).astype('f4')
    strong, _, raw = hear(lander, mixed, cal)
    weak = hear(lander, mixed, cal, True)[0]
    pool = candidates(strong, weak)
    mask = recent(strong, pool)
    k = mask.sum()
    selected = {'recent': mask, 'loud': loudest(pool.level, k),
                'agreement': loudest(pool.agreement, k), 'all': np.ones(len(mask), bool)}

    if guards:
        for name, symmetric in [('past', False), ('either', True)]:
            ok = separate(strong, pool, symmetric)
            selected['recent_'+name] = ok & mask
            selected['all_'+name] = ok
        if diagnostic is None:  # the six later mixtures
            scores = np.where(selected['all_past'], pool.level, -np.inf)
            selected['loud_past'] = loudest(scores, selected['recent_past'].sum())

    # No source catalogue or target positions above the selection line.
    backed = matches(pool, solo[0]) | matches(pool, solo[1])
    band = np.floor(pool.level)
    expected = sum(mask[band == b].sum() * backed[band == b].mean() for b in np.unique(band))
    record = dict(id=a['pair'], site=a['station'][:3], pool=len(mask), k=k,
                  level_expected=f'{expected:.9f}', histories=0, baseline=0, clean=0)
    combos = {}
    for method, keep in selected.items():
        if guards:
            record[method+'_n'] = keep.sum()
        record[method] = (backed & keep).sum()
        combos[method] = add(strong, pool, keep)
        for action in ('found','restored','spoiled'):
            record[method+'_'+action] = 0
    for r, original in zip(row, solo):
        ref, idx = anchors(db, tables, r, original)
        seen, clean = sets(ref, idx, strong)
        record['histories'] += len(idx)
        record['baseline'] += seen.sum()
        record['clean'] += clean.sum()
        for method, expanded in combos.items():
            found, kept = sets(ref, idx, expanded)
            record[method+'_found'] += found.sum()
            record[method+'_restored'] += (kept & ~clean).sum()
            record[method+'_spoiled'] += (~kept & clean).sum()
        if diagnostic is not None and int(a['pair']) <= 18:
            active = np.unique(idx)
            miss = active[~matches(ref, strong)[active]]
            diagnostic[0] += len(active)
            diagnostic[1] += matches(ref.take(miss), weak).sum()
            for j in miss:
                diagnostic[2+barriers((ref.t[j], ref.u[j]), raw, cal, lander)] += 1
    if diagnostic is not None and int(a['pair']) <= 18:
        extra = (weak.t>=0) & (weak.t<120*FS) & ~matches(weak, strong)
        diagnostic[8] += extra.sum()
        diagnostic[9] += (extra & (matches(weak, solo[0]) | matches(weak, solo[1]))).sum()
    return record


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('tables', type=Path)
    p.add_argument('audio', type=Path)
    p.add_argument('--guards', action='store_true', help='post hoc 120 ms checks')
    args = p.parse_args()
    panel = prepare(args.tables, args.audio)
    sys.path.insert(0, str(HERE.parent/'adeon'))
    import lander
    meta = {r['recorder']:r for r in rows(HERE.parent/'whale-minutes/recorders.csv')}
    diagnostic = np.zeros(10, int)
    totals = np.zeros(2, int)
    with duckdb.connect(config={'threads': 1}) as db:
        for i in range(0, len(panel), 2):
            record = pair(panel[i:i+2], lander, db, args.tables, args.audio, meta, diagnostic, args.guards)
            if i == 0:
                writer = csv.DictWriter(sys.stdout, fieldnames=list(record), lineterminator='\n')
                writer.writeheader()
            totals += [record['histories'], record['baseline']]
            if i == 34:
                print('Initial diagnostic', diagnostic.tolist(), file=sys.stderr)
                assert diagnostic.tolist() == [3828,249,455,123,21,1,4,10,1364,975]
                assert totals.tolist() == [2829,1845]
            writer.writerow(record)
            sys.stdout.flush()
    assert totals.tolist() == [3902,2453]


if __name__ == '__main__':
    main()
