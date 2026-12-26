"""Use the parent's reader and eligibility, then recount without score.py."""
import hashlib
import sys
from bisect import bisect_left
from functools import cache
from math import log
from pathlib import Path
from statistics import median

base = Path(__file__).resolve().parents[1]
for filename, expected in {
    "beat-pace-trains.txt": "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398",
    "beat_trains.py": "bc57998a463701a446fa34026fef8e008aa1c4bd04840184a82e770cb4322227",
    "beat_pace.py": "363c023e7faef3ca5395d737f7b236d013075a0435b137c66e42f0040afcb9a2",
}.items():
    if hashlib.sha256((base / filename).read_bytes()).hexdigest() != expected:
        raise ValueError(filename)
sys.path.insert(0, str(base))
import beat_pace as parent
import beat_trains


@cache
def past(train, j):
    stop = bisect_left(train.t, 10 * (j + 1))
    gaps = train.x[:max(0, stop - 1)].tolist()
    previous, current = [], []
    for i, gap in enumerate(gaps):
        if train.t[i] < (j - 1) * 10:
            continue
        typical = median(gaps[max(i-5, 0):i+6])
        if 0.3 < typical < 2 and abs(gap / typical - 1) < 0.25:
            (current if train.t[i] >= j * 10 else previous).append(gap)
    return [log(median(group)) if len(group) >= 5 else None for group in (previous, current)]


def differs(train, j):
    return any(p is None or abs(p - train.pace[i]) > 1e-10
               for p, i in zip(past(train, j), (j-1, j), strict=True))


for date, trains in beat_trains.read().items():
    n = changed = 0
    for a, b in parent.pairs(trains, 0):
        rows = parent.pace_rows(a, b, 0)
        if not rows or parent.copy(a, b):
            continue
        count = 0
        for j in a.pace.keys() & b.pace.keys():
            if j-1 not in a.pace or j-1 not in b.pace or j+1 not in b.pace:
                continue
            if parent.gap(a, b, j-1, 2, 0) < 0.5:
                continue
            if any(abs(p[i] - p[i-1]) > 0.3 for p, i in
                   [(a.pace, j), (b.pace, j), (b.pace, j+1)]):
                continue
            count += 1
            changed += differs(a, j) or differs(b, j)
        assert count == len(rows)
        n += count
    print(date, changed, "of", n)
