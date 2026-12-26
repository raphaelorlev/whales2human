"""Re-detect clicks on isolated and mixed signals. No audio is written."""
import argparse
import base64
import csv
import hashlib
from collections import Counter
from math import comb, prod
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choose import HERE, TABLES, FS, LENGTH, histories, selection, table

COS = np.cos(np.pi / 60)
PAD = 2 * FS


def checked_audio(folder, held=False):
    prefix = 'test-' if held else ''
    hashes = dict(line.split()[::-1] for line in (HERE/(prefix + 'audio.sha256')).read_text().splitlines())
    files = {}
    for item in table(HERE/('test-metadata.csv' if held else 'archive.csv')):
        path = folder / Path(item['name']).name
        with path.open('rb') as f:
            md5 = base64.b64encode(hashlib.file_digest(f, 'md5').digest()).decode()
        with path.open('rb') as f:
            sha = hashlib.file_digest(f, 'sha256').hexdigest()
        if (md5 != item['md5_base64'] or int(item['bytes']) != path.stat().st_size
                or sha != hashes[path.name]):
            raise ValueError(f'Wrong object version for {path.name}')
        files[item['recorder'], item['recording']] = path
    if len(files) != (18 if held else 36):
        raise ValueError('Incomplete archive list')
    return files


def samples(path, start):
    with sf.SoundFile(path) as f:
        if f.samplerate != FS or f.channels != 4:
            raise ValueError(path.name)
        f.seek(start * FS - PAD)
        wave = f.read(LENGTH * FS + 2 * PAD, dtype='float32').T
    if wave.shape != (4, LENGTH * FS + 2 * PAD):
        raise ValueError('Short clip')
    return wave


class Detections(NamedTuple):
    time: np.ndarray
    u: np.ndarray
    level: np.ndarray
    noise: float


def array(detector, station):
    # Same arm order as T-2986 listen.shape. No projection onto sea level.
    row = next(r for r in table(TABLES/'recorders.csv') if r['recorder'] == station)
    corner = int(row['corner']) - 1
    ends = [h for h in (1, 2, 3) if h != corner] + [0]
    arms = np.array([float(row[k])/100 for k in ('x_cm', 'y_cm', 'up_cm')])
    return {'T': (detector.VERT[ends] - detector.VERT[corner]) / arms[:, None]}


def detect(wave, detector, cal):
    d, noise = detector.detect(wave)
    kept, u = detector.directions(detector.usable(d).astype('f4'), cal, 11.8)
    take = kept[:, 8] < 4.6
    t = np.rint(kept[take, 0].astype(float) * FS).astype(int) - PAD
    floor = float(np.median(noise[2:2 + LENGTH]))
    if not 0 < floor < np.inf or np.any(np.diff(t) < 128):
        raise ValueError('Check detector noise and spacing')
    return Detections(t, u[take], kept[take, 1].astype(float), floor)


def nearest(t, reference):
    if not len(reference):
        raise ValueError('Empty peak list')
    right = np.clip(reference.searchsorted(t), 0, len(reference)-1)
    left = np.maximum(right-1, 0)
    return np.where(abs(t-reference[left]) <= abs(t-reference[right]), left, right)


def expected(groups, keep, ix, active):
    """Uniform subsets conditional on the number retained within each group."""
    total = Counter(groups[k] for k in active)
    survived = Counter(groups[k] for k in active if keep[k])
    return sum(prod(comb(survived[g], m)/comb(total[g], m)
                    for g, m in Counter(groups[k] for k in h).items()) for h in ix)


def reference(clip, solo):
    base = nearest(clip.time, solo.time)
    ok = ((abs(clip.time - solo.time[base]) <= 1)
          & ((clip.direction * solo.u[base]).sum(axis=1) >= COS))
    ix = histories(clip.time)
    ix = ix[ok[ix].all(axis=1)]
    return base, ok, ix


def recovered(base, solo, mixed, direction=True):
    t = solo.time[base]
    near = nearest(t, mixed.time)
    keep = abs(t - mixed.time[near]) <= 16
    if direction:
        keep &= (solo.u[base] * mixed.u[near]).sum(axis=1) >= COS
    return keep


def measure(clip, solo, other, mixed, mode):
    base, ok, ix = reference(clip, solo)
    t = solo.time[base]
    keep = recovered(base, solo, mixed, mode != 'time')
    if mode == 'far':
        separated = abs(t - other.time[nearest(t, other.time)]) > 240
        ix = ix[separated[ix].all(axis=1)]
    active = np.unique(ix)
    n, k, count = len(active), int(keep[active].sum()), len(ix)
    complete = keep[ix].all(axis=1)
    level = np.floor(solo.level[base] / 3).astype(int)
    blocks = clip.time // (30 * FS)
    nulls = [count * comb(k, 6) / comb(n, 6) if count else 0]
    for strata in (level, blocks, list(zip(level, blocks))):
        nulls.append(expected(strata, keep, ix, active))
    first_loss = next((''.join(str(int(x)) for x in keep[h]) for h in ix if not all(keep[h])), '')
    return [len(clip.time), int(ok.sum()), n, k, count, int(complete.sum()),
            *(f'{v:.10f}' for v in nulls), first_loss]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tables', type=Path)
    parser.add_argument('audio', type=Path)
    args = parser.parse_args()
    pairs = list(selection(args.tables))  # checks the source and detector versions
    listed = table(HERE/'selection.csv')
    frozen = [(int(r['pair']), r['recorder'], r['recording'], int(r['start']),
               int(r['marks']), int(r['histories'])) for r in listed]
    found = [(i, c.recorder, c.recording, c.start, len(c.time), c.windows)
             for i, pair in enumerate(pairs, 1) for c in pair]
    if frozen != found or len({c.week for pair in pairs for c in pair}) != 36:
        raise ValueError('Reconcile the selected clips')
    files = checked_audio(args.audio)
    sys.path.insert(0, str(HERE.parent / 'adeon'))
    import lander

    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['pair', 'recorder', 'recording', 'mode', 'marks', 'solo', 'used', 'kept',
                  'histories', 'intact', 'uniform', 'level', 'block', 'both', 'first_loss'])
    for i, pair in enumerate(pairs, 1):
        cal = array(lander, pair[0].recorder)
        x, y = (samples(files[c.recorder, c.recording], c.start) for c in pair)
        a, b = (detect(z, lander, cal) for z in (x, y))
        for g, modes in ((np.sqrt(a.noise / b.noise), ('main', 'time', 'far')), (1., ('equal',))):
            wave = ((x.astype(float) + g * y.astype(float)) / (1 + g)).astype('f4')
            if abs(wave).max() > 1:
                raise ValueError('Outside input range')
            mixture = detect(wave, lander, cal)
            for mode in modes:
                for c, one, two in ((pair[0], a, b), (pair[1], b, a)):
                    row = measure(c, one, two, mixture, mode)
                    out.writerow([i, c.recorder, c.recording, mode, *row])
        print('Pair', i, 'second clip gain', f'{np.sqrt(a.noise/b.noise):.5f}', file=sys.stderr, flush=True)
        sys.stdout.flush()


if __name__ == '__main__':
    main()
