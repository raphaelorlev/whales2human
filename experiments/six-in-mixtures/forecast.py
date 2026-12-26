"""Train on 18 mixtures. Forecast Hatteras survival from unmixed audio only."""
import argparse
import csv
import hashlib
from collections import Counter
from math import log10
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choose import HERE, candidates, compatible, table, selection, verify
from score import checked_audio, samples, detect, array, reference, recovered


def detector(tables):
    verify(tables)
    sys.path.insert(0, str(HERE.parent/'adeon'))
    import lander
    return lander


def train(tables, folder):
    lander = detector(tables)
    files = checked_audio(folder)
    main = {r['recording']: r for r in table(HERE/'counts.csv') if r['mode'] == 'main'}
    total, kept = Counter(), Counter()
    for pair in selection(tables):
        cal = array(lander, pair[0].recorder)
        x, y = (samples(files[c.recorder, c.recording], c.start) for c in pair)
        a, b = (detect(z, lander, cal) for z in (x, y))
        g = np.sqrt(a.noise/b.noise)
        wave = ((x.astype(float) + g * y.astype(float))/(1 + g)).astype('f4')
        mix = detect(wave, lander, cal)
        for c, solo in zip(pair, (a, b)):
            base, _, ix = reference(c, solo)
            active = np.unique(ix)
            survive = recovered(base, solo, mix)
            bins = np.floor(solo.level[base]/3).astype(int)
            r = main[c.recording]
            if ((len(active), sum(survive[active]), sum(survive[ix].all(axis=1))) !=
                    tuple(int(r[k]) for k in ('used', 'kept', 'intact'))):
                raise ValueError('Check development replay')
            total.update(bins[active])
            kept.update(bins[active[survive[active]]])
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['band', 'marks', 'kept'])
    for k in sorted(total):
        out.writerow([k, total[k], kept[k]])


def model():
    first = [r for r in table(HERE/'counts.csv') if r['mode'] == 'main']
    constant = np.mean([int(r['intact'])/int(r['histories']) for r in first])
    counts = {int(r['band']): (int(r['marks']), int(r['kept'])) for r in table(HERE/'model.csv')}
    n, k = map(sum, zip(*counts.values()))
    if (n, k) != (3828, 3214):
        raise ValueError('Reconcile first-stage mark counts')
    p = k/n
    rates = {band: (b + 2*p)/(a+2) for band, (a, b) in counts.items()}
    return constant, p, rates


def forecasts(solo, base, ix):
    c, p, rates = model()
    db = solo.level[base]
    prob = np.array([rates.get(int(v), p) for v in np.floor(db/3)])
    return np.column_stack((np.full(len(ix), c), np.prod(prob[ix], axis=1),
                            np.all(db[ix] - 10*log10(2) > 11.8, axis=1),
                            np.full(len(ix), p**6)))


def holdout(tables):
    verify(tables, 'test-inputs.sha256')
    eligible = candidates(tables, 'HAT2019-378')
    used = {r['week'] for r in table(HERE/'selection.csv')}
    pairs = []
    while True:
        free = [a for a in eligible if a.week not in used]
        pair = next(((a,b) for i,a in enumerate(free) for b in free[i+1:] if compatible(a,b)), None)
        if not pair:
            break
        pairs.append(pair)
        used.update(c.week for c in pair)
    actual = [(i, c.recording, c.week, c.start) for i, pair in enumerate(pairs, 1) for c in pair]
    expected = [(int(r['pair']), r['recording'], r['week'], int(r['start'])) for r in table(HERE/'held.csv')]
    if len(pairs) != 9 or actual != expected:
        raise ValueError('Reconcile Hatteras selection')
    return pairs


def isolated(c, files, lander):
    wave = samples(files[c.recorder, c.recording], c.start)
    solo = detect(wave, lander, array(lander, c.recorder))
    base, ok, ix = reference(c, solo)
    predictions = forecasts(solo, base, ix)
    lines = [','.join([str(j), *(f'{z:.10f}' for z in q)]) for j,q in zip(ix[:, -1], predictions)]
    digest = hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
    summary = [c.recording, str(sum(ok)), str(len(ix)), *(f'{x:.10f}' for x in predictions.mean(axis=0)), digest]
    return summary, wave, solo, base, ix, predictions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tables', type=Path)
    parser.add_argument('audio', type=Path)
    parser.add_argument('--train', action='store_true')
    args = parser.parse_args()
    if args.train:
        train(args.tables, args.audio)
        return
    lander = detector(args.tables)
    files = checked_audio(args.audio, held=True)
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['recording', 'solo', 'histories', 'C', 'P', 'D', 'flat', 'predictions_sha256'])
    for pair in holdout(args.tables):
        for c in pair:
            out.writerow(isolated(c, files, lander)[0])


if __name__ == '__main__':
    main()
