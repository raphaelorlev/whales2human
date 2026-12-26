"""Did a lander lean another way during its season? Its own direct sounds and echoes, 30 seconds of one whale at a time. See README.md.

    python3 moved.py windows TRACKS.pkl CLICKS_DIR windows.csv.gz     directions and echo delays out of the click tables of scan.py
    python3 moved.py step windows.csv.gz                              the best date for one step, and what chance gives
    python3 moved.py blocks windows.csv.gz                            the lean in short blocks of days
    python3 moved.py verticals windows.csv.gz verticals.json          one vertical for each period"""
import csv
import gzip
import json
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
import lander                                                                                    # noqa: E402

PERIODS = (("to 25 September 2019", "20181101", "20190930"), ("3 to 23 October 2019", "20191001", "20191027"), ("from 28 October 2019", "20191028", "20191231"))
STANDS = (*PERIODS[:2], ("from 28 October 2019", "20191028", "20191104"), ("from 5 November 2019", "20191105", "20191231"))      # the last vertical comes from second.py
BLOCKS = (("November 2018", "20181101", "20181130"), ("December", "20181201", "20181231"), ("January, February", "20190101", "20190228"), ("March", "20190301", "20190331"),
          ("April", "20190401", "20190430"), ("May", "20190501", "20190531"), ("June", "20190601", "20190630"), ("July", "20190701", "20190731"), ("August", "20190801", "20190831"),
          ("September", "20190901", "20190930"), ("3 to 14 October", "20191003", "20191014"), ("15 to 23 October", "20191015", "20191027"), ("28 to 31 October", "20191028", "20191031"),
          ("November 2019", "20191101", "20191130"))


def middle(v):
    m = np.median(v, 0)
    return m / np.linalg.norm(m)


def windows(tracks, clicks, out):
    x = pickle.loads(Path(tracks).read_bytes())
    depth = x["depth"]
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recording day whale n dx dy dz ex ey ez delay".split())
        w.writerow(["season", "", "", ""] + [f"{v:.5f}" for v in x["cal"]["up"]] + ["", "", "", depth])
        for name, v in x["files"].items():
            if not v[0]:
                continue
            stem = name.split("/")[-1].replace(".flac", "")
            with np.load(Path(clicks) / f"{stem}.npz") as q:
                new, more = lander.whales(q["d"], x["cal"], depth)
            az, el = lander.azel(more["direct"], x["cal"]["up"])
            place = {(float(a), float(b)): i for i, (a, b) in enumerate(zip(az, el))}
            for k, whale in enumerate(new):
                m = np.flatnonzero(whale["paired"])
                if len(m) < 15:
                    continue
                i = np.array([place[float(a), float(b)] for a, b in zip(whale["raw_az"][m], whale["raw_el"][m])])
                part = whale["t"][m] // 30
                for q in np.unique(part):
                    j = i[part == q]
                    if len(j) >= 5:
                        w.writerow([stem, stem.split(".")[1][:8], k, len(j)] + [f"{a:.4f}" for a in (*middle(more["direct"][j]), *middle(more["echo"][j]))] + [f"{np.median(more['delay'][j]):.5f}"])


class Table:
    def __init__(self, path):
        with gzip.open(path, "rt") as f:
            rows = list(csv.reader(f))[1:]
        self.season, self.depth = np.array(rows[0][4:7], float), float(rows[0][10])          # the published vertical, and metres of water
        rows = rows[1:]
        self.recording, self.day = (np.array([r[i] for r in rows]) for i in (0, 1))
        a = np.array([r[4:] for r in rows], float)
        self.d, self.e, self.delay = a[:, :3], a[:, 3:6], a[:, 6]
        # two axes across the season's vertical, to write a lean as two angles
        self.x = np.cross(self.season, [0, 0, 1.0])
        self.x /= np.linalg.norm(self.x)
        self.y = np.cross(self.season, self.x)

    def lean(self, up):
        return np.degrees([-up @ self.x, -up @ self.y])

    def fit(self, k, start, use="both"):
        """The vertical for which direct sound, echo and delay agree: both sounds lie in one upright plane (plane), and the delay foretells how high the echo comes from (delay).
        An error of one direction tilts their plane the more, the closer the two are. So the plane counts by the sine of the angle between them"""
        D, E, g = self.d[k], self.e[k], self.delay[k]
        n = np.cross(D, E)
        size = np.linalg.norm(n, axis=1)

        def off(v):
            up = v / np.linalg.norm(v)
            plane = np.degrees(np.arcsin(np.clip(n @ up / np.maximum(size, 0.1), -1, 1))) * size / 1.5
            if use == "plane":
                return plane
            low, high = (np.degrees(np.arcsin(np.clip(a @ up, -1, 1))) for a in (D, E))
            r, z = lander.locate(low, g, self.depth)
            foretold = (high - np.degrees(np.arctan2(self.depth + z, r))) / 3.0
            return np.r_[plane, foretold] if use == "both" else foretold
        s = least_squares(off, start, loss="cauchy")
        return s.x / np.linalg.norm(s.x), s.cost


def angle(a, b):
    return float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))


def alike(t, k, rng, most):
    """days weigh alike: at most so many windows of each"""
    return np.concatenate([rng.permutation(k[t.day[k] == d])[:most] for d in sorted(set(t.day[k]))])


def step(t):
    rng = np.random.default_rng(0)
    days = [d for d in sorted(set(t.day)) if (t.day == d).sum() >= 20]
    k = alike(t, np.flatnonzero(np.isin(t.day, days)), rng, 60)
    one, cost = t.fit(k, t.season)
    print(f"{len(days)} days with 20 windows or more, 60 of each day at most. One vertical for all: {angle(one, t.season):.1f} degrees from the published one")

    def gain(first):
        (u, a), (v, b) = t.fit(k[first], one), t.fit(k[~first], one)
        return cost - a - b, u, v
    if len(days) < 6:
        return print("too few days for a step")
    best = max(((*gain(t.day[k] < days[c]), days[c - 1], days[c]) for c in range(3, len(days) - 2)), key=lambda q: q[0])
    chance = []
    for _ in range(40):
        rank = dict(zip(days, rng.permutation(len(days))))
        r = np.array([rank[d] for d in t.day[k]])
        chance.append(max(gain(r < c)[0] for c in range(3, len(days) - 2)))          # every step that was tried above
    print(f"best step between {best[3]} and {best[4]}: {angle(best[1], best[2]):.1f} degrees, gain {best[0]:.0f}. Days in random order, the best of as many steps: largest of 40 is {max(chance):.0f}")


def blocks(t):
    rng = np.random.default_rng(0)
    print("degrees from the published vertical along two axes, recordings drawn again")
    for label, a, b in BLOCKS:
        k = np.flatnonzero((t.day >= a) & (t.day <= b))
        rec = sorted(set(t.recording[k]))
        if len(rec) < 5:
            print(f"  {label:20s} too few recordings")
            continue
        k = k if len(k) < 2500 else rng.choice(k, 2500, False)
        rows = {r: k[t.recording[k] == r] for r in rec}
        up = t.fit(k, t.season)[0]
        B = np.array([t.lean(t.fit(np.concatenate([rows[r] for r in rng.choice(rec, len(rec))]), up)[0]) for _ in range(40)])
        (x, y), (sx, sy) = t.lean(up), B.std(0)
        print(f"  {label:20s} {len(k):5d} windows, {len(rec):3d} recordings   x {x:+5.1f} +- {sx:.1f}   y {y:+5.1f} +- {sy:.1f}", flush=True)


def verticals(t, out):
    rng = np.random.default_rng(0)
    save = {"season": [round(float(v), 5) for v in t.season]}
    ups = []
    for label, a, b in PERIODS:
        k = np.flatnonzero((t.day >= a) & (t.day <= b))
        u = np.mean([t.fit(alike(t, k, rng, 150), t.season)[0] for _ in range(5)], 0)
        u /= np.linalg.norm(u)
        ups.append(u)
        save[label] = [round(float(v), 5) for v in u]
        x, y = t.lean(u)
        print(f"{label:22s} {len(k):5d} windows on {len(set(t.day[k])):2d} days: {angle(u, t.season):.1f} degrees from the published vertical, x {x:+.1f}, y {y:+.1f}")
        for use in ("plane", "delay"):
            x, y = t.lean(t.fit(alike(t, k, rng, 150), u, use)[0])
            print(f"     by the {use} alone  x {x:+.1f}, y {y:+.1f}")
    print("between the periods:", ", ".join(f"{angle(a, b):.1f}" for a, b in zip(ups, ups[1:])), f"and {angle(ups[0], ups[2]):.1f} degrees from the first to the last")
    Path(out).write_text(json.dumps(save, indent=1) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "windows":
        windows(*sys.argv[2:5])
    else:
        table = Table(sys.argv[2])
        {"step": step, "blocks": blocks, "verticals": lambda t: verticals(t, sys.argv[3])}[sys.argv[1]](table)
