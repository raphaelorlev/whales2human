"""The stand of AMAR384 from 5 November 2019, measured by the second lander. See plan-november.md.

    python3 second.py both.csv.gz verticals.json        half a minute. Prints second.txt, and writes the vertical "from 5 November 2019" into verticals.json

AMAR705 gives the place of a whale. AMAR384 gives a direction in its own frame to the same whale. One turn of the frame and one shift between the landers fit them all, and the
turn tells which way is up. No echo of AMAR384 is used. Run it after `moved.py verticals`, which writes the other verticals."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

import both
from moved import angle

NEAR, MOST, LABEL = 5000, 4000, "from 5 November 2019"            # m from AMAR705 for the fit, m from both for the depths compared


class Second:
    def __init__(self, path, season, water=both.H):
        self.whale, self.day, self.a, self.up2 = both.load(path)
        self.water = water                                          # m over AMAR705
        r, z, ok = both.place(self.a[:, 7:10], self.a[:, 10:13], self.a[:, 13], self.up2, water)
        e1 = np.cross(self.up2, [0, 0, 1.0])
        e1 /= np.linalg.norm(e1)
        d1, d2 = (v / np.linalg.norm(v, axis=1)[:, None] for v in (self.a[:, :3], self.a[:, 7:10]))
        az = np.arctan2(d2 @ np.cross(self.up2, e1), d2 @ e1)
        self.place, self.direct, self.good = np.c_[r * np.cos(az), r * np.sin(az), water - z], d1, ok & (r < NEAR)
        self.x = np.cross(season, [0, 0, 1.0])
        self.x /= np.linalg.norm(self.x)
        self.y, self.season = np.cross(season, self.x), season

    def lean(self, up):
        return "lean x %+.1f, y %+.1f" % (np.degrees(-up @ self.x), np.degrees(-up @ self.y))

    def off(self, v, k):
        q = self.place[k] + np.r_[v[3:5] * 100, 0]
        q = Rotation.from_rotvec(v[:3]).apply(q / np.linalg.norm(q, axis=1)[:, None])
        return np.degrees(np.linalg.norm(np.cross(q, self.direct[k]), axis=1) + 2 * ((q * self.direct[k]).sum(1) < 0))

    def fit(self, k, start=None):
        k = k[self.good[k]]
        starts = [np.r_[Rotation.random(random_state=s).as_rotvec(), 0, 0] for s in range(12)] if start is None else [start]
        s = min((least_squares(self.off, v, args=(k,), loss="cauchy", f_scale=2.0) for v in starts), key=lambda s: s.cost)
        return Rotation.from_rotvec(s.x[:3]).apply([0, 0, 1.0]), s.x, len(set(self.whale[k]))

    def error(self, k, start, n=30):
        k, w = k[self.good[k]], None
        w = np.unique(self.whale[k])
        q = [self.fit(np.concatenate([k[self.whale[k] == i] for i in np.random.default_rng(s).choice(w, len(w))]), start)[0] for s in range(n)]
        return np.std([np.degrees([-u @ self.x, -u @ self.y]) for u in q], 0)

    def judge(self, up, k):
        x, y = both.depths(self.whale[k], self.a[k], up, self.up2, MOST, self.water)
        d = x - y
        return f"{len(d):3d} whales within 4 km, half of them within {np.median(abs(d)):4.0f} m, more than 100 m apart {100 * (abs(d) > 100).mean():3.0f}%"


def main(path, out):
    ups = {k: np.array(v) for k, v in json.loads(Path(out).read_text()).items()}
    s, late = Second(path, ups["season"]), ups["from 28 October 2019"]
    first, last = np.flatnonzero(s.day < "20191105"), np.flatnonzero(s.day >= "20191105")
    print("Vertical of AMAR384 by the places that AMAR705 gives. Leans in degrees from the published vertical, as in verticals.txt")
    for title, k in (("28 October to 4 November", first), ("from 5 November", last)):
        up, v, n = s.fit(k)
        e = s.error(k, v)
        print(f"{title}: {s.lean(up)} (+- {e[0]:.1f}, {e[1]:.1f}) from {n} whales, {angle(up, late):.1f} degrees from the vertical we have used from 28 October on")
        print("   the vertical used so far  ", s.judge(late, k))
        print("   fitted to these whales    ", s.judge(up, k))
        if k is last:
            for name, a in (("5 November", s.day[k] == "20191105"), ("the days after it", s.day[k] != "20191105")):
                w = s.fit(k[a])[0]
                print(f"   fitted on {name}, {s.lean(w)}, judged on the others  {s.judge(w, k[~a])}")
    ups[LABEL] = np.round(up, 5)
    t = Second(path, ups["season"], both.LISTED)
    w, _, n = t.fit(last)
    print(f"With {both.LISTED:.0f} m of water over AMAR705, as listed at NOAA, in place of {both.H:.0f}. A look, not used\nfrom 5 November: {t.lean(w)} from {n} whales, {angle(w, up):.1f} degrees from the vertical above\n   fitted to these whales    ", t.judge(w, last))
    Path(out).write_text(json.dumps({k: [float(q) for q in v] for k, v in ups.items()}, indent=1) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:3])
