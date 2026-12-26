"""Why the water off Wilmington sounds too shallow, and whether the shared depth there (T-2559) leans on it. See README.md.

    python3 shallow.py rays                                               bent rays, no data
    python3 shallow.py score CHECKED NAME=TRACKS.pkl,CLICKS_DIR ...       two minutes for the eight landers off Savannah and Wilmington

Both together are shallow.txt. All of it was made after every score. `score` places each whale again with another water depth, or with all angles above the horizon
flattened as the echoes of that lander ask for, and runs the planned score of ../depth-elsewhere on each version."""
import pickle
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "adeon"), str(HERE.parent / "depth-elsewhere")]
import elsewhere                                                                                 # noqa: E402
import lander                                                                                    # noqa: E402
import rays                                                                                      # noqa: E402
from water import LISTED, SPEED                                                                  # noqa: E402

SOUND = dict(sav510=762, sav505=786, sav509=757, sav679=763, wil511=402, wil379=339, wil504=421, wil532=419)          # m, water.txt
COLUMNS = {"Wilmington, summer  ": (460.0, (0, 30, 100, 200, 300, 460), (1530, 1525, 1508, 1498, 1492, 1487)),        # made up, m and m/s
           "Wilmington, Gulf Stream": (460.0, (0, 50, 150, 250, 350, 460), (1538, 1537, 1525, 1508, 1497, 1490)),
           "Wilmington, winter  ": (460.0, (0, 60, 150, 300, 460), (1495, 1497, 1500, 1492, 1487)),
           "Blake Escarpment, mild": (868.0, *rays.COLUMN["mild"])}


def bent():
    print("Bent rays: the water depth that water.py would find, and the depth of the whale by our tracks")
    for name, (h, z, v) in COLUMNS.items():
        rays.H, rays.Z = h, np.arange(0, h + 1, rays.CELL)
        speed = np.interp(rays.Z, z, v)
        for depth in (0.35 * h, 0.52 * h, 0.7 * h):
            say = []
            for far in (0.6 * h, 1.2 * h, 3 * h):
                (a, t), (b, u) = rays.arrive(speed, depth, far)
                lo, hi = np.radians(a), np.radians(b)
                water = (u - t) * SPEED / (1 / np.cos(hi) - 1 / np.cos(lo)) * (np.tan(lo) + np.tan(hi)) / 2
                r, d = lander.locate(np.array([a]), np.array([u - t]), h)
                say.append(f"{far:.0f} m away: water {water:.0f}, whale {d[0]:.0f}, echo {b - np.degrees(np.arctan2(h + d[0], r[0])):+.1f} deg")
            print(f"  {name} water {h:.0f} m, whale {depth:.0f} m | " + " | ".join(say))


def windows(job):
    """direction of the direct sound, of the echo, and the delay: middle of each half minute of one whale"""
    path, cal, used = job
    with np.load(path) as q:
        new, more = lander.whales(q["d"], cal, used)
    if not new:
        return []
    place = {(float(a), float(b)): i for i, (a, b) in enumerate(zip(*lander.azel(more["direct"], cal["up"])))}
    out = []
    for w in new:
        m = np.flatnonzero(w["paired"])
        i, part = np.array([place[float(a), float(b)] for a, b in zip(w["raw_az"][m], w["raw_el"][m])], int), w["t"][m] // 30
        for q in np.unique(part):
            k = i[part == q]
            if len(k) >= 5:
                out.append((*np.median(more["direct"][k], 0), *np.median(more["echo"][k], 0), np.median(more["delay"][k])))
    return out


def flatness(rows, up, water):
    """by how much the heights must shrink so that delay and echo fit the listed water depth. The vertical may turn too"""
    x = np.array(rows)
    a = np.cross(up, [1, 0, 0]) if abs(up[0]) < 0.9 else np.cross(up, [0, 1, 0])
    a /= np.linalg.norm(a)
    b = np.cross(up, a)

    def misfit(p):
        v = up + p[0] * a + p[1] * b
        v /= np.linalg.norm(v)
        u, e = ((q + np.outer(p[2] * (q @ v), v)) for q in (x[:, :3], x[:, 3:6]))
        u, e = (q / np.linalg.norm(q, axis=1)[:, None] for q in (u, e))
        low, high = lander.azel(u, v)[1], lander.azel(e, v)[1]
        r, d = lander.locate(low, x[:, 6], water)
        n = np.cross(u, e)
        n /= np.linalg.norm(n, axis=1)[:, None]
        off = np.degrees(np.arcsin(np.clip(n @ v, -1, 1))) * np.sqrt(1 - np.clip((u * e).sum(1), -1, 1) ** 2)
        return np.r_[high - np.degrees(np.arctan2(water + d, r)), off] / 2

    return 1 + least_squares(misfit, [0, 0, 0], loss="cauchy", diff_step=1e-3).x[2]


def rows(checked, names, water=None, flat=None):
    out = []
    for n in names:
        files = pickle.loads((Path(checked) / f"{n}.pkl").read_bytes())["files"]
        for k in sorted(files):
            for w in files[k][0]:
                if water:
                    e = np.radians(w["el"])
                    e = np.degrees(np.arctan2((flat[n] if flat else 1) * np.sin(e), np.cos(e)))
                    r, d = lander.locate(e, w["lag"], float(water[n]))
                    w = dict(w, r=r, dep=d)
                z = elsewhere.hunting(w)
                if z is not None:
                    p, a = w["paired"], np.radians(w["az"])
                    out.append((n, re.search(r"\d{8}T\d{6}", k).group(), z, float(np.median(w["r"][p])),
                                float(np.degrees(np.arctan2(np.sin(a[p]).mean(), np.cos(a[p]).mean())))))
    return out


def score(checked, args):
    flat = {}
    for arg in args:
        name, rest = arg.split("=")
        tracks, clicks = rest.split(",")
        x = pickle.loads(Path(tracks).read_bytes())
        jobs = [(Path(clicks) / (k.split("/")[-1].replace(".flac", "") + ".npz"), x["cal"], x["depth"]) for k, v in x["files"].items() if v[0]]
        with Pool(4) as pool:
            got = [r for q in pool.imap(windows, jobs, chunksize=4) for r in q]
        flat[name] = flatness(got, x["cal"]["up"], float(LISTED[name]))
    print("\nHeights must shrink to, so that the echoes fit the listed water depth: " + ", ".join(f"{k} {v:.2f}" for k, v in flat.items()))
    print("\nThe planned score of T-2559 again: two whales of one recording, all pairs | less strangers at the same place")
    for text, kw in (("as published", {}), ("water as listed", dict(water=LISTED)), ("water by the sound", dict(water=SOUND)), ("as listed, heights shrunk", dict(water=LISTED, flat=flat))):
        W = elsewhere.Whales(rows(checked, list(flat), **kw))
        d = W.plain()
        s = W.strangers(d)
        a, b = W.alike(d), W.alike(s)
        print(f"  {text}, {len(W.z)} whales: {'HELD' if a[1] > 0 and b[1] > 0 else 'NOT HELD'}")
        print(f"    both places  {elsewhere.text(a)} | {elsewhere.text(b)}")
        for site in ("sav", "wil"):
            print(f"    {site}          {elsewhere.text(W.alike(d, W.station == site))} | {elsewhere.text(W.alike(s, W.station == site))}   middle depth {np.median(W.z[W.station == site]):.0f} m")


if __name__ == "__main__":
    bent() if sys.argv[1] == "rays" else score(sys.argv[2], sys.argv[3:])
