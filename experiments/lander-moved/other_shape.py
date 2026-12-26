"""The shapes and the leans that @lemonleks measured for AMAR384 and AMAR705 (#2986, experiments/whale-minutes, commit b9f9718b88d), before the same two judges as ours.

    python3 other_shape.py TRACKS_384.pkl CLICKS_384 TRACKS_705.pkl both.csv.gz verticals.json       two seconds. Prints other-shape.txt

Judge 1: sounds that would come from below the sea floor. Judge 2: depths of the same whales by AMAR705, each lander by the same author."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

import both
import lander
from horizon import LOUD, UNDER
from moved import STANDS

SHAPE = 2, (0.488, 0.490, 0.499)                                             # the hydrophone where three arms at right angles meet (counted from 0), and their lengths in m
SECOND = (2, (0.487, 0.488, 0.504)), 1.7, 125                              # the same for AMAR705, and its lean
LEANS = (("20181101", 2.7, -171), ("20191003", 10.9, 172), ("20191028", 18.2, 170), ("20191105", 24.2, 178))              # first day, lean and where to, degrees


def makers(shape, lean, toward):
    """matrix from the slowness of lander.detect to a direction, and the vertical"""
    corner, arms = shape
    ends = [h for h in (1, 2, 3) if h != corner] + [0]
    a, b = np.radians([lean, toward])
    return np.stack([lander.VERT[h] - lander.VERT[corner] for h in ends]) / np.array(arms)[:, None], np.array([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)])


def turned(b, old, new):
    v = np.linalg.solve(old, b.T).T @ new.T
    return v / np.linalg.norm(v, axis=1)[:, None]


def main(tracks, clicks, second, table, verticals):
    cal = pickle.loads(Path(tracks).read_bytes())["cal"]
    ups = json.loads(Path(verticals).read_text())
    rows = []
    for p in sorted(Path(clicks).glob("*.npz")):
        with np.load(p) as q:
            d = q["d"]
        if len(d) < 20:
            continue
        day = p.stem.split(".")[1][:8]
        T, up = makers(SHAPE, *[(a, b) for first, a, b in LEANS if first <= day][-1])
        own = np.array(ups[next(name for name, a, b in STANDS if a <= day <= b)])
        u, v = lander.directions(d, cal, LOUD)[1], lander.directions(d, cal | dict(T=T), LOUD)[1]
        if len(u) >= 10 and len(v) >= 10:
            rows.append((day, *((np.degrees(np.arcsin(np.clip(x @ y, -1, 1))) < UNDER).mean() for x, y in ((u, own), (v, up)))))
    day, share = np.array([r[0] for r in rows]), np.array([r[1:] for r in rows])
    print("Sounds more than 3 degrees below the horizon, mean of the recordings: our shape and vertical, those of #2986, and recordings better by 2 points with ours : with theirs")
    for name, a, b in STANDS:
        s = share[(day >= a) & (day <= b)]
        print(f"  {name:24s}{len(s):5d} recordings   {100 * s[:, 0].mean():4.1f}%  {100 * s[:, 1].mean():4.1f}%   {(s[:, 0] < s[:, 1] - 0.02).sum():3d} : {(s[:, 1] < s[:, 0] - 0.02).sum()}")
    whale, day, a, up2 = both.load(table)
    other = pickle.loads(Path(second).read_bytes())["cal"]["T"]
    T2, u2 = makers(*SECOND)
    print("Depth by AMAR384 less depth by AMAR705, whales within 4 km of both")
    for name, lo, hi in STANDS[2:]:
        k = (day >= lo) & (day <= hi)
        T, up = makers(SHAPE, *[(x, y) for first, x, y in LEANS if first <= lo][-1])
        b = a[k].copy()
        for c, old, new in ((0, cal["T"], T), (3, cal["T"], T), (7, other, T2), (10, other, T2)):
            b[:, c:c + 3] = turned(b[:, c:c + 3], old, new)
        for label, q, w, z in (("ours", a[k], np.array(ups[name]), up2), ("those of #2986", b, up, u2)):
            x, y = both.depths(whale[k], q, w, z, 4000)
            print(f"  {name:24s}{label:16s}{len(x):4d} whales, half of them within {np.median(abs(x - y)):3.0f} m, more than 100 m apart {100 * (abs(x - y) > 100).mean():3.0f}%, middle {np.median(x - y):+4.0f} m")


if __name__ == "__main__":
    main(*sys.argv[1:6])
