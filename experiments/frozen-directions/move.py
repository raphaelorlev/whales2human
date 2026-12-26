"""Move the clock of B using only past marks of A. See moved-plan.md."""
import csv
import io
import math
import sys
import argparse
from collections import Counter
from contextlib import redirect_stdout
from datetime import date, timedelta
from pathlib import Path
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cones import Marks, S, MS, verified, windows, directions, nominate
from score import predict, evaluate

CUT = 60 * S
CONDITIONS = [('zero', 0), ('target', 2.2), ('move', 2.2),
              ('target', 10), ('move', 10), ('delay', 10), ('mask', 0), ('mask', 10)]


class Clip(NamedTuple):
    station: str
    name: str
    week: str
    times: np.ndarray


def sources(folder):
    for path in verified(folder):
        clips = {}
        for name, start, _, marks in windows(path, Counter(), padding=10):
            if name in clips:
                continue
            choice = directions(marks, start * S, Counter())
            if choice:
                day = date.fromisoformat(name[:8])
                week = (day - timedelta(days=day.weekday())).isoformat()
                clips[name] = Clip(path.stem, name, week, choice[0].t - (start - 60) * S)
        print(path.stem, len(clips), file=sys.stderr, flush=True)
        yield [clips[name] for name in sorted(clips)]


def match(groups, seed):
    rng = np.random.default_rng(seed)
    for clips in groups:
        left = [clips[i] for i in rng.permutation(len(clips))]
        while left:
            b = left.pop(0)
            for i, a in enumerate(left):
                if a.week != b.week:
                    yield left.pop(i), b, rng.uniform(0, 2 * np.pi)
                    break


class Cue:
    def __init__(self, times, angle):
        # Entry i uses only five gaps ending at mark i.
        self.times, self.angle = times.tolist(), angle
        gaps = np.lib.stride_tricks.sliding_window_view(np.diff(times), 5)
        m = np.median(gaps, axis=1)
        ok = (m >= 300 * MS) & (m <= 1200 * MS) & (4 * abs(gaps - m[:, None]).max(axis=1) <= m)
        self.period = [0] * 5 + np.where(ok, m, 0).astype(int).tolist()

    def apply(self, b, amplitude, mode):
        # The offset stays in the clock, even on a step with no new change.
        new, increment = [], []
        offset, j = 0, -1
        for raw in b.tolist():
            t = raw + offset
            new.append(t)
            u = t - .2 * S - .2 * t / 90 if mode == 'delay' else t
            while j + 1 < len(self.times) and self.times[j + 1] <= u:
                j += 1
            value = 0.
            if j >= 5:
                age, m = u - self.times[j], self.period[j]
                if 30 * MS <= age <= 1.25 * m:
                    value = amplitude * math.cos(math.tau * age / m + self.angle)
            if mode != 'target':
                value = round(value * MS) / MS
                offset += round(value * MS)
            increment.append(value)
        return np.array(new), np.array(increment)


def pair_rows(a, b, theta, mode, size, keep_a=None, keep_b=None):
    moved, effect = Cue(a.times, theta).apply(b.times, size, mode)
    keep = moved < 90 * S
    if mode == 'mask':
        nearest = np.searchsorted(a.times, moved)
        padded = np.r_[-S, a.times, 200 * S]
        keep &= np.minimum(moved - padded[nearest], padded[nearest + 1] - moved) >= 8 * MS
    keep_other = a.times < 90 * S
    if keep_a is not None:  # positive control, erasures after generating the response
        keep_other &= keep_a
        keep &= keep_b
    times = a.times[keep_other]
    t = np.r_[times, moved[keep]]
    source = np.r_[np.zeros(len(times), int), np.ones(keep.sum(), int)]
    # Tag each mark with its true increment for scoring the known rule later.
    delta = np.r_[np.zeros(len(times)), effect[keep]]
    marks = Marks(t, np.eye(3)[source], source * 900, np.arange(len(t))).take(t.argsort(kind='stable'))
    for other, focal, i, j in nominate(marks, CUT, Counter()):
        if focal.bearing != 900:
            continue
        known = delta[focal.rows]
        added = known if mode == 'target' else None
        for p, q, values in predict(other, focal, i, j, CUT, added):
            h, phase, metro, unit, u, v, c = values
            now = focal.t[p]
            nxt = focal.t[p+1] if p+1 < len(focal.t) else 90 * S
            miss = (nxt - now - focal.pace[p]) / MS
            clear = abs(miss) <= 50 and min(abs(nxt - other.t)) > 15 * MS
            y = np.clip(miss, -50, 50) + (known[p] if added is not None else 0)
            yield dict(week=b.week, date=b.name[:8], site=b.station[:3], recording=b.name,
                       recorder=b.station, age_ms=(now - other.t[q]) / MS,
                       angle=90, clear=clear, y=y, H=h, P=phase, M=metro,
                       unit=unit, u=u, v=v, c=c, known=h + known[p], khz=0, kind='')


def survey(pairs, mode, size, diagnostic=False):
    rows = [r for a, b, angle, *mask in pairs for r in pair_rows(a, b, angle, mode, size, *mask)]
    sizes = Counter(r['week'] for r in rows)
    if not rows:
        return [0, 0, '', '', 0, 0] + (['', ''] if diagnostic else [])
    details = []
    with redirect_stdout(io.StringIO()):
        gain, enough, passed = evaluate(rows, False, details)
    ideal = sum(((r['y']-r['H'])**2 - (r['y']-r['known'])**2) / sizes[r['week']]
                for r in rows) / len(sizes)
    return [len(rows), len(sizes), f'{gain:.8f}', f'{ideal:.8f}', int(enough), int(passed),
            *([f'{v:.8f}' for v in details] if diagnostic else [])]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--start', type=int, default=357400)
    parser.add_argument('--end', type=int, default=357463)
    args = parser.parse_args()
    groups = list(sources(args.folder))
    if sum(map(len, groups)) != 3659:
        raise ValueError('Check source counts')
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['seed', 'mode', 'ms', 'pairs', 'n', 'weeks', 'gain', 'known', 'support', 'pass'])
    for seed in range(args.start, args.end + 1):
        pairs = list(match(groups, seed))
        for mode, size in CONDITIONS:
            out.writerow([seed, mode, size, len(pairs), *survey(pairs, mode, size)])
            sys.stdout.flush()


if __name__ == '__main__':
    main()
