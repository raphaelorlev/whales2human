"""When in late October did the lander lean over? The two clues of README.md, recording by recording. Made after all scores, no new sound.

    python3 hours.py windows.csv.gz horizon.csv verticals.json

Horizon: sounds more than 3 degrees below the horizon by the vertical of 3 to 23 October (second) and by that of 28 October on (third).
Echoes: how much worse the second vertical foretells the plane and the height of the echoes than the third, in the units of moved.py. Above 0 speaks for the third."""
import csv
import json
import sys

import numpy as np

import moved

FROM, TO = "20191015", "20191030"


def cost(table, k, up):
    """the same measure as moved.Table.fit, at one vertical"""
    D, E, g = table.d[k], table.e[k], table.delay[k]
    n = np.cross(D, E)
    size = np.linalg.norm(n, axis=1)
    plane = np.degrees(np.arcsin(np.clip(n @ up / np.maximum(size, 0.1), -1, 1))) * size / 1.5
    low, high = (np.degrees(np.arcsin(np.clip(a @ up, -1, 1))) for a in (D, E))
    r, z = moved.lander.locate(low, g, table.depth)
    off = np.r_[plane, (high - np.degrees(np.arctan2(table.depth + z, r))) / 3.0]
    return np.log1p(off ** 2).sum() / 2


def main(windows, horizon, verticals):
    t = moved.Table(windows)
    ups = json.load(open(verticals))
    second, third = (np.array(ups[k]) for k in ("3 to 23 October 2019", "from 28 October 2019"))
    print("recording           sounds   below the horizon: second, third    windows with an echo   echoes speak for the third by")
    total = {}
    for r in csv.DictReader(open(horizon)):
        if not FROM <= r["day"] <= TO:
            continue
        k = np.flatnonzero(t.recording == r["recording"])
        gain = cost(t, k, second) - cost(t, k, third) if len(k) else 0.0
        a, b = int(r["second"]), int(r["third"])
        total.setdefault(r["day"], []).append((int(r["sounds"]), a, b, len(k), gain))
        if r["day"] in ("20191023", "20191026", "20191027", "20191028"):
            n = int(r["sounds"])
            print(f"{r['recording'][8:]:18s}{n:8d}        {a / n:6.1%} {b / n:6.1%}{len(k):24d}{gain:+22.1f}" if len(k) else f"{r['recording'][8:]:18s}{n:8d}        {a / n:6.1%} {b / n:6.1%}{0:24d}                     -")
    print("Whole days")
    for d, v in total.items():
        n, a, b, k, g = np.sum(v, 0)
        print(f"{d}  {len(v):3d} recordings {int(n):7d} sounds   {a / n:6.1%} {b / n:6.1%}   {int(k):4d} windows {g:+8.1f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
