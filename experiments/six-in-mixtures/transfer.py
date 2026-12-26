"""Score the nine pairs after verifying the forecast for every history."""
import argparse
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forecast import detector, holdout, isolated
from choose import HERE, table
from score import array, checked_audio, detect, recovered

LABELS = ['C', 'P', 'D', 'flat']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tables', type=Path)
    parser.add_argument('audio', type=Path)
    parser.add_argument('--rows', type=Path, help='new file for derived predictions and labels')
    args = parser.parse_args()
    lander = detector(args.tables)
    files = checked_audio(args.audio, held=True)
    pairs = holdout(args.tables)
    with (HERE/'forecasts.csv').open() as f:
        frozen = list(csv.reader(f))[1:]
    if len(frozen) != 18:
        raise ValueError('Missing forecasts')

    rates, loss, detail = [], [], []
    confirmed, total, survived = 0, 0, 0
    print('pair  histories kept   observed      C       P       D    flat     C-P')
    for k, pair in enumerate(pairs):
        sides = [isolated(c, files, lander) for c in pair]
        for i, side in enumerate(sides):
            if side[0] != frozen[2*k+i]:
                raise ValueError('Forecast changed before mixing')
            confirmed += int(side[0][1])
        x, y = [z[1] for z in sides]
        g = np.sqrt(sides[0][2].noise / sides[1][2].noise)
        wave = ((x.astype(float) + g*y.astype(float)) / (1+g)).astype('f4')
        if abs(wave).max() > 1:
            raise ValueError('Outside input range')
        mixed = detect(wave, lander, array(lander, pair[0].recorder))
        n, kept = 0, 0
        for entry, _, solo, base, ix, preds in sides:
            if not len(ix):
                raise ValueError('Insufficient histories')
            target = recovered(base, solo, mixed)[ix].all(axis=1)
            n += len(ix)
            kept += target.sum()
            rates.append([target.mean(), *preds.mean(axis=0)])
            loss.append(((preds-target[:, None])**2).mean(axis=0))
            detail.extend([len(rates), h[-1], f'{p[1]:.10f}', int(p[2]), int(y)]
                          for h, p, y in zip(ix, preds, target))
        total += n
        survived += kept
        v = np.mean(loss[-2:], axis=0)
        print(f'{k+1:4} {n:8} {kept:5} {np.mean(rates[-2:], axis=0)[0]:10.4f}',
              *(f'{z:7.4f}' for z in (*v, v[0]-v[1])))

    brier = np.array(loss).reshape(9, 2, 4).mean(axis=1)
    delta = brier[:, 0]-brier[:, 1]
    rng = np.random.default_rng(361526)
    ci = np.percentile(rng.choice(delta, size=(19999, 9)).mean(axis=1), [2.5, 97.5])
    omitted = (delta.sum()-delta)/8
    print('marks alone', confirmed, 'histories', total, 'intact', survived)
    print('all forecasts verified, probabilities observed C P D flat')
    print(*(f'{v:.7f}' for v in np.mean(rates, axis=0)))
    print('Brier', *LABELS, *(f'{v:.7f}' for v in brier.mean(axis=0)))
    print('C-P', f'{delta.mean():+.7f}', 'positive', sum(delta > 0), 'CI', *(f'{v:+.7f}' for v in ci))
    print('omit each pair', *(f'{v:+.7f}' for v in omitted))
    print('D-P', f'{np.mean(brier[:, 2]-brier[:, 1]):+.7f}')
    success = delta.mean() >= .02 and sum(delta > 0) >= 8 and ci[0] > 0
    print('insufficient' if confirmed < .95*1967 else 'supported' if success else 'failed')
    if args.rows:
        with args.rows.open('x', newline='') as f:
            out = csv.writer(f, lineterminator='\n')
            out.writerow(['clip', 'j', 'P', 'D', 'intact'])
            out.writerows(detail)


if __name__ == '__main__':
    main()
