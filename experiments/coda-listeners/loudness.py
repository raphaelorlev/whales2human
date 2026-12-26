"""A proposal for the next plan: does a hunting listener turn its head when another whale makes a coda? Then its clicks become louder or fainter at once. How much do they change anyway,
and what could be seen? MOVED codas only. Nothing here is computed at the real time of a coda.

  python3 loudness.py CODAS.csv MOVES KEPT [KEPT ...]   CODAS.csv as blake-codas.csv, KEPT is what listen.py and hear.py kept, a later folder counts

Listeners are those of listeners.py. The change is the median loudness of the clicks within 3 degrees of the listener from 1 to 11 s after the last click of the coda, less that of the 10 s
before the first one, at least four clicks each."""

import collections
import csv
import pathlib
import sys

import known
import listeners
import numpy as np
from listeners import AFTER, BEFORE, FORGET, OTHER, STEEP, bearing, lander, listen

LONG, LEAST, BIG = 10.0, 4, 6.0  # s on each side, clicks on each side, dB


def loudness(t, level, own, lo, hi):
    v = level[own & (t >= lo) & (t < hi)]
    return np.median(v) if len(v) >= LEAST else np.nan


def pairs(key, path, rows, moves):
    """(time of the recording, move, change in dB) for every listener at every moved coda"""
    cal = listen.array(*key)
    up, out, events = cal["up"], [], []
    with np.load(path) as z:
        d, end = z["d"], float(len(z["noise"]))
    c, u = lander.directions(d, cal, 0)
    t = c[:, 0].astype(float)
    for r in rows:
        times = np.array(r["times"].split(), float)
        k = [int(np.argmin(np.abs(t - v))) for v in times]
        k = [i for i, v in zip(k, times, strict=True) if abs(t[i] - v) < 0.002]
        if len(k) >= listeners.CLICKS[0]:
            way = np.median(u[k], 0)
            events.append((times[0], times[-1], way / np.linalg.norm(way)))
    keep = (c[:, 1] > listeners.SNR) & (c[:, 8] < listen.far.KHZ)
    t, level, u = t[keep], c[keep, 1].astype(float), np.ascontiguousarray(u[keep], float)
    rng = np.random.default_rng((77, int(key[1][:8]), int(key[1][9:15])))
    for m in range(moves):
        move = rng.uniform(20, end - 20)
        for t0, t1, way in events:
            a, b = (t0 + move) % end, (t0 + move) % end + t1 - t0
            if not (BEFORE <= a and b + AFTER + FORGET <= end and abs(way @ up) < STEEP):
                continue
            taken = [bearing(way, up)]
            for g, _ in listeners.hunters(t, u, a):
                if abs(g @ up) < STEEP and g @ way < OTHER and max(bearing(g, up) @ b_ for b_ in taken) < OTHER:
                    taken.append(bearing(g, up))
                    own = u @ g > listeners.NARROW
                    out.append((listeners.when({"recording": key[1]}), m, loudness(t, level, own, b + 1, b + 1 + LONG) - loudness(t, level, own, a - LONG, a)))
    return out, len(rows) - len(events)


def main(codas, moves, *kept):
    moves, rows = int(moves), collections.defaultdict(list)
    with open(codas) as f:
        for r in csv.DictReader(f):
            if r["shown_by"] and float(r["hours"]) <= known.NEAR and not (r["recorder"] == listeners.TWIN[0] and r["recording"] >= listeners.TWIN[1]):
                rows[r["recorder"], r["recording"]].append(r)
    files = {(q.parent.name, q.stem.split(".")[1]): q for folder in kept for q in sorted(pathlib.Path(folder).glob("*/*Z.npz"))}
    found = [pairs(key, files[key], some, moves) for key, some in sorted(rows.items())]
    o = np.array([p for f, _ in found for p in f])
    ok, change = np.isfinite(o[:, 2]), np.nan_to_num(o[:, 2])
    print(
        f"{sum(map(len, rows.values()))} codas in {len(rows)} recordings, {sum(n for _, n in found)} without enough of their clicks. {len(o) / moves:.0f} pairs at a moved time"
    )
    print(
        f"{100 * ok.mean():.0f}% can be measured. Size of the change: middle {np.median(abs(change[ok])):.2f} dB, over {BIG:.0f} dB in {100 * (abs(change[ok]) > BIG).mean():.1f}%"
    )
    start = np.unique(o[:, 0])  # recordings less than six hours apart are one encounter
    group = np.cumsum(np.r_[0, np.diff(start) > 6 * 3600])[np.searchsorted(start, o[:, 0])]
    move, n = o[:, 1].astype(int), np.zeros((moves, group.max() + 1))
    np.add.at(n, (move[ok], group[ok]), 1)

    def more(x, usual=None):
        s = np.zeros_like(n)
        np.add.at(s, (move[ok], group[ok]), x[ok])
        usual = s.sum(0) / np.maximum(n.sum(0), 1) if usual is None else usual
        return (s - n * usual).sum(1) / np.maximum(n.sum(1), 1), usual

    chance, usual = more(abs(change))
    print(f"mean size of the change: {abs(change[ok]).mean():.2f} dB, SD of the moves {chance.std():.3f}")
    rng = np.random.default_rng(5)
    for part in (0.05, 0.1, 0.2):
        for jump in (6, 10):
            planted = change + (rng.random(len(o)) < part) * jump * rng.choice([-1, 1], len(o))
            seen = more(abs(planted), usual)[0]
            p = (1 + (abs(chance)[None] >= abs(seen)[:, None]).sum(1)) / (1 + moves)
            print(f"  {100 * part:.0f}% of the listeners change by {jump} dB more, up or down: seen (p <= .05) in {100 * (p <= 0.05).mean():.0f}% of the moves")


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) > 3 else sys.exit(__doc__)
