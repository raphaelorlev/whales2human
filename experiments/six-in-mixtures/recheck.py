"""Standard-library verification of the probability commitments and Brier scores."""
import csv
import hashlib
from math import comb, prod
from statistics import mean
from pathlib import Path

HERE = Path(__file__).resolve().parent


def table(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def probability(levels):
    """Six isolated dB levels above local noise, in the matched-background experiment."""
    if len(levels) != 6:
        raise ValueError('Six isolated levels required')
    data = table('model.csv')
    overall = sum(int(r['kept']) for r in data)/sum(int(r['marks']) for r in data)
    rates = {int(r['band']): (int(r['kept'])+2*overall)/(int(r['marks'])+2) for r in data}
    return prod(rates.get(int(v//3), overall) for v in levels)


def verify():
    train = [r for r in table('counts.csv') if r['mode'] == 'main']
    observed = [int(r['intact'])/int(r['histories']) for r in train]
    expected = [comb(int(r['kept']), 6)/comb(int(r['used']), 6) for r in train]
    c = mean(observed)
    flat = (sum(int(r['kept']) for r in train)/sum(int(r['used']) for r in train))**6
    print(f'Development observed {c:.7f} uniform {mean(expected):.7f}')
    outcomes, clips = table('outcomes.csv'), table('forecasts.csv')
    assert len(train) == 36 and len(outcomes) == 1073 and len(clips) == 18
    scores, extra = [], []
    bands = [[] for i in range(5)]
    for i, clip in enumerate(clips, 1):
        part = [r for r in outcomes if int(r['clip']) == i]
        n = len(part)
        assert n == int(clip['histories'])
        data = [(int(r['j']), float(r['P']), int(r['D']), int(r['intact'])) for r in part]
        assert sorted({j for j, *rest in data}) == [r[0] for r in data]
        lines = ''.join(f'{j},{c:.10f},{p:.10f},{d:.10f},{flat:.10f}\n' for j,p,d,_ in data)
        if hashlib.sha256(lines.encode()).hexdigest() != clip['predictions_sha256']:
            raise ValueError('Forecast mismatch at clip ' + str(i))
        actual = mean(y for j,p,d,y in data)
        scores.append([mean((f(p,d)-y)**2 for j,p,d,y in data)
                       for f in (lambda p,d: c, lambda p,d: p, lambda p,d: d, lambda p,d: flat)])
        extra.append(actual*(1-actual)-scores[-1][1])
        for j,p,d,y in data:
            bands[min(int(5*p), 4)].append((1/n,p,y))
    print('Matched all 18 digests and', len(outcomes), 'predictions')
    print('C P D flat', *(f'{mean(col):.7f}' for col in zip(*scores)))
    savings = [a-b for a,b,d,f in scores]
    print('C-P by pair', *(f'{mean(savings[i:i+2]):+.6f}' for i in range(0,18,2)))
    print('After scoring, best constant per clip minus P', f'{mean(extra):+.7f}',
          'better clips', sum(v>0 for v in extra))
    print('band  n weight  forecast  observed')
    for i, group in enumerate(bands):
        if group:
            w = sum(r[0] for r in group)
            print(i, len(group), f'{w/18:.4f}', *(f'{sum(r[0]*r[k] for r in group)/w:.4f}' for k in (1,2)))


if __name__ == '__main__':
    verify()
