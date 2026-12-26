"""Select disjoint recording weeks and clips using only the T-2986 tables."""
import argparse
import csv
import gzip
import hashlib
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import NamedTuple

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / 'whale-minutes'
STATIONS = ('JAX2020-495', 'WIL2018-504', 'VAC2018-510')
FS, LENGTH = 16_000, 120


def table(path):
    with (gzip.open if path.suffix == '.gz' else open)(path, 'rt') as f:
        return list(csv.DictReader(f))


# T-3158 changed only unused metadata. Keep both exact release hashes.
UPDATED = {
    'whale-minutes/days.csv': '9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308',
    'whale-minutes/recorders.csv': '5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e',
}


def verify(folder, manifest='inputs.sha256'):
    for entry in (HERE / manifest).read_text().splitlines():
        digest, name = entry.split()
        path = (folder if name.endswith('.parquet') else HERE.parent) / name
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() not in (digest, UPDATED.get(name)):
                raise ValueError(name)


def histories(samples):
    if len(samples) < 6:
        return np.empty((0, 6), int)
    idx = np.lib.stride_tricks.sliding_window_view(np.arange(len(samples)), 6)
    gaps = np.diff(samples[idx], axis=1)
    pace = np.median(gaps, axis=1)
    use = (pace >= 4800) & (pace <= 19200) & (4 * abs(gaps - pace[:, None]).max(axis=1) <= pace)
    return idx[use]


class Clip(NamedTuple):
    recorder: str
    recording: str
    week: str
    start: int
    time: np.ndarray
    direction: np.ndarray
    centre: np.ndarray
    bearing: float
    windows: int


def candidates(folder, station):
    old = set((HERE / 'previous.txt').read_text().splitlines())
    days = {r['day'] for r in table(TABLES / 'days.csv') if
            r['recorder'] == station and r['kind'] == 'sperm'}
    meta = {r['recording']: r for r in table(TABLES / 'recordings' / (station+'.csv.gz'))}
    names = []
    for w in table(TABLES / 'whales' / (station+'.csv.gz')):
        name = w['recording']
        info = meta[name]
        stamp = datetime.strptime(name, '%Y%m%dT%H%M%SZ')
        if (name[:8] in days - old and info['whales'] == '1' and float(info['fit'] or 0) >= 70
                and int(w['steady']) >= 60 and .5 <= float(w['uneven'] or 0) < 10 and w['pulses']
                and (stamp+timedelta(seconds=int(info['seconds'])-1)).date() == stamp.date()):
            names.append(name)
    with duckdb.connect(config={'threads': 1}) as db:
        data = db.execute("""
            SELECT recording, second, x, y, up, bearing FROM read_parquet(?)
            WHERE whale >= 0 AND NOT echo AND recording IN (SELECT unnest(?))
            ORDER BY recording, second
        """, [str(folder / (station+'.parquet')), sorted(names)]).fetchnumpy()
    samples = np.rint(data['second'].astype(float) * FS).astype(int)
    vectors = np.column_stack([data[k] for k in ('x', 'y', 'up')]).astype(float)
    vectors /= np.linalg.norm(vectors, axis=1)[:, None]
    eligible = []
    for name in sorted(names):
        loc = np.flatnonzero(data['recording'] == name)
        day = datetime.strptime(name[:8], '%Y%m%d').date()
        week = (day - timedelta(days=day.weekday())).isoformat()
        best = None
        for start in range(60, int(meta[name]['seconds']) - LENGTH - 1, 30):
            t = samples[loc] - start*FS
            which = loc[(t >= 0) & (t < LENGTH*FS)]
            segment = samples[which] - start*FS
            count = len(histories(segment))
            if count < 12 or (best and count <= best.windows):
                continue
            u = vectors[which]
            c = np.median(u, axis=0)
            c /= np.linalg.norm(c)
            bearing = np.angle(np.mean(np.exp(1j*np.radians(data['bearing'][which].astype(float)))), deg=True)
            best = Clip(station, name, week, start, segment, u, c, bearing, count)
        if best:
            eligible.append(best)
    print(station, 'before window', len(names), 'eligible', len(eligible),
          'weeks', len({b.week for b in eligible}), file=sys.stderr)
    return eligible


def compatible(a, b):
    return (a.week != b.week and a.centre @ b.centre <= np.cos(np.pi/6)
            and abs((a.bearing-b.bearing+180) % 360-180) >= 30)


def selection(folder):
    verify(folder)
    files = {station: candidates(folder, station) for station in STATIONS}
    used = set()
    for _ in range(6):
        for station in STATIONS:
            free = [item for item in files[station] if item.week not in used]
            pair = next(((a, b) for i, a in enumerate(free)
                         for b in free[i+1:] if compatible(a, b)), None)
            if pair:
                used.update(c.week for c in pair)
                yield pair


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['pair', 'recorder', 'recording', 'week', 'start', 'marks', 'histories'])
    for i, pair in enumerate(selection(parser.parse_args().folder), start=1):
        for c in pair:
            out.writerow([i, c.recorder, c.recording, c.week, c.start, len(c.time), c.windows])
