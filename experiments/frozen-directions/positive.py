"""Separate positive control with uninterrupted synthetic trains and known erasures."""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from move import Clip, survey


def generate(seed):
    rng = np.random.default_rng(seed)

    def clip(week, site, role):
        m = rng.uniform(560, 860)
        start = rng.uniform(0, m)
        gaps = m + np.clip(rng.normal(0, 18, 200), -60, 60)
        t = np.rint(1000 * np.cumsum(np.r_[start, gaps])).astype(np.int64)
        return Clip(f'X{site:02}', f'{week:08}{site}{role}', f'{week:02}', t)

    for week in range(25):
        for site in range(5):
            a, b = clip(week, site, 'A'), clip(week, site, 'B')
            yield a, b, rng.uniform(0, 2 * np.pi), rng.random(201), rng.random(201)


def main():
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['seed', 'loss', 'ms', 'pairs', 'n', 'weeks', 'gain', 'known', 'support', 'pass', 'median_minus_phase', 'lower'])
    for seed in range(357500, 357564):
        clips = list(generate(seed))
        for loss in (0, .05, .10, .20):
            pairs = [(a, b, angle, x >= loss, y >= loss) for a, b, angle, x, y in clips]
            for size in (0, 2.2, 10):
                out.writerow([seed, loss, size, len(pairs), *survey(pairs, 'move', size, diagnostic=True)])
                sys.stdout.flush()


if __name__ == '__main__':
    main()
