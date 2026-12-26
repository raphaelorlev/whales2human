"""Get local directions from the past minute of T-2986 marks. No track labels."""
import csv
import gzip
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import NamedTuple

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / 'whale-minutes'
S, MS = 1_000_000, 1_000
C3, C6, C15 = np.cos(np.radians([3, 6, 15]))


# T-3158 changed only unused metadata. Keep both exact release hashes.
UPDATED = {
    'days.csv': '9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308',
    'recorders.csv': '5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e',
}


def verified(folder):
    deployments = []
    for row in (HERE / 'inputs.sha256').read_text().splitlines():
        digest, name = row.split()
        clicks = name.endswith('.parquet')
        path = (folder if clicks else TABLES) / name
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() not in (digest, UPDATED.get(name)):
                raise ValueError(f'Wrong version of {name}')
        if clicks:
            deployments.append(path)
    if len(set(deployments)) != 19:
        raise ValueError('Expected the 19 named deployments')
    return sorted(deployments)


class Marks(NamedTuple):
    t: np.ndarray
    vec: np.ndarray
    bearing: np.ndarray
    row: np.ndarray

    def take(self, where):
        return Marks(*(x[where] for x in self))


def recordings(path, counts):
    # Generated Parquet row numbers count from zero in each deployment.
    query = """
        SELECT recording, file_row_number, second, x, y, up, bearing
        FROM read_parquet(?, file_row_number = true)
        WHERE round_even(loud::DOUBLE,1) > 11.8
          AND round_even(alike::DOUBLE,2) > .40
          AND round_even(khz::DOUBLE,2) < 4.60
        ORDER BY recording, round_even(second::DOUBLE * 1000000,0), file_row_number
    """
    with duckdb.connect(config={'threads': 1}) as con:
        raw = con.execute(query, [str(path)]).fetchnumpy()
    t = np.rint(raw['second'].astype(float) * S).astype(np.int64)
    v = np.column_stack([raw[x] for x in ('x', 'y', 'up')]).astype(float).round(3)
    size = np.linalg.norm(v, axis=1)
    good = (size > .88) & (size < 1.12)
    rows = Marks(t, v / np.maximum(size, 1e-12)[:, None],
                 np.rint(raw['bearing'].astype(float) * 10).astype(int), raw['file_row_number'])
    names = raw['recording']
    edges = np.r_[0, 1 + np.flatnonzero(names[1:] != names[:-1]), len(names)]
    spans = {names[i]: (i, j) for i, j in zip(edges[:-1], edges[1:]) if j > i}
    key = path.stem
    with (TABLES / 'days.csv').open() as f:
        label = {x['day']: x['kind'] for x in csv.DictReader(f) if x['recorder'] == key}
    with gzip.open(TABLES / 'recordings' / (key + '.csv.gz'), 'rt') as f:
        for item in csv.DictReader(f):
            name, seconds = item['recording'], int(item['seconds'])
            day, start = name[:8], datetime.strptime(name, '%Y%m%dT%H%M%SZ')
            counts['files'] += 1
            if start.date() != (start + timedelta(seconds=seconds - 1)).date():
                counts['midnight'] += 1
            elif (key == 'VAC2018-506' and day >= '20180626' or
                  key == 'VAC2019-510' and '20191026' <= day <= '20200714'):
                counts['fault'] += 1
            elif label.get(day) == 'other':
                counts['other'] += 1
            else:
                counts['kept'] += 1
                i, j = spans.get(name, (0, 0))
                yield name, seconds, label.get(day, ''), rows.take(slice(i, j)), good[i:j]


def windows(path, counts, padding=0):
    for name, seconds, kind, raw, good in recordings(path, counts):
        for start in range(120, seconds - 29 - padding, 30):
            counts['windows'] += 1
            i, j, k = raw.t.searchsorted((np.array([start - 60, start, start + 30 + padding])) * S)
            if j - i < 40:
                counts['few_loud'] += 1
                continue
            n = np.count_nonzero(good[i:j])
            if 10 * n < 7 * (j - i):
                counts['poor_fit'] += 1
            elif n > 1200:
                counts['crowded'] += 1
            elif n < 60:  # disjoint cones need at least 30 each
                counts['few_vectors'] += 1
            else:
                idx = i + np.flatnonzero(good[i:k])
                yield name, start, kind, raw.take(idx)


class Track:
    def __init__(self, marks, centre, seed, cut):
        self.centre, self.bearing, self.seed = centre, marks.bearing[seed], marks.row[seed]
        group = np.flatnonzero(marks.vec @ centre > C3)
        keep = group[np.r_[True, np.diff(marks.t[group]) > 120 * MS]]
        self.t, self.rows = marks.t[keep], marks.row[keep]
        self.n = np.searchsorted(self.t, cut)
        self.gaps = np.diff(self.t[:self.n])

    def screen(self, counts):
        if self.n < 30:
            counts['short_cone'] += 1
            return False
        m = self.med = np.median(self.gaps)
        if not 300 * MS <= m <= 1200 * MS:
            counts['wrong_pace'] += 1
            return False
        near = (10 * self.gaps > 7 * m) & (10 * self.gaps < 13 * m)
        changes = abs(np.diff(self.gaps))[near[1:] & near[:-1]]
        if len(changes) < 10 or not .005 <= np.median(changes) / m < .10:
            counts['uneven'] += 1
            return False
        gaps = np.diff(self.t)
        five = np.lib.stride_tricks.sliding_window_view(gaps, 5)
        pace = np.median(five, axis=1)
        ok = (pace >= 300 * MS) & (pace <= 1200 * MS)
        self.reg = np.r_[np.zeros(5, bool), ok & (4 * abs(five - pace[:, None]).max(1) <= pace)]
        self.pace = np.r_[np.zeros(5), pace]
        self.trend = (np.r_[0, gaps] - self.pace) / (20 * MS)
        return True


def directions(marks, cut, counts):
    v = marks.vec[:marks.t.searchsorted(cut)]
    density = (v @ v.T > C3).sum(axis=1)
    accepted = []
    while len(density) and density.max() >= 30:
        seed = density.argmax()
        c = np.median(v[v @ v[seed] > C3], axis=0)
        c /= np.linalg.norm(c)
        density[v @ c >= C6] = density[seed] = 0
        if any(c @ other.centre >= C6 for other in accepted):
            counts['overlapping_cone'] += 1
            continue
        track = Track(marks, c, seed, cut)
        if track.screen(counts):
            accepted.append(track)
    counts['cones'] += len(accepted)
    return accepted


def echo(a, b):
    match = abs(a[:, None] - b) <= 1500
    if match.sum() < 10:
        return False
    return any(np.convolve(match.diagonal(k), np.ones(12), 'valid').max() >= 10
               for k in range(12 - len(a), len(b) - 11))


def eligible(a, b, i):
    j = a.t.searchsorted(b.t[i], side='right') - 1
    i, j = i[j >= 5], j[j >= 5]
    age = b.t[i] - a.t[j]
    use = a.reg[j] & b.reg[i] & (age >= 30 * MS) & (4 * age <= 5 * a.pace[j])
    return i[use], j[use]


def nominate(marks, cut, counts):
    tracks = directions(marks, cut, counts)
    counts['two_or_more'] += len(tracks) >= 2
    for b in tracks:
        train = np.flatnonzero(b.t < cut - 2 * S)
        best, support = None, 11
        for a in tracks:
            if a is b:
                continue
            if (a.centre @ b.centre > C15 or
                    abs((a.bearing - b.bearing + 1800) % 3600 - 1800) < 150):
                counts['near_pairs'] += 1
            elif echo(a.gaps, b.gaps):
                counts['echo_pairs'] += 1
            else:
                i, j = eligible(a, b, train)
                counts['few_fit' if len(i) < 12 else 'qualifying'] += 1
                if len(i) > support:
                    best, support = (a, b, i, j), len(i)
        if best is not None:
            counts['nominations'] += 1
            yield best
