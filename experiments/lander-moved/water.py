"""How deep is the water over each lander, by the sound itself? See README.md.

    python3 water.py verticals.json NAME=TRACKS.pkl,CLICKS_DIR ...      five minutes for twelve landers. Prints water.txt

The direct sound of a click comes at one angle, its echo from the surface at a steeper one and later. In water of one sound speed the two angles and the delay give the
distance and the water depth, and no depth is put in. Only whales nearer than 1.5 water depths count: farther away the angles are too flat."""
import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "adeon"))
import lander                                                                                    # noqa: E402
from moved import STANDS                                                                         # noqa: E402

LISTED = dict(ble501=872, ble508=867, ble384=868, ble705=900, sav510=790, sav505=792, sav509=790, sav679=814, wil511=461, wil379=456, wil504=460, wil532=464)      # m, in the metadata of each at NOAA
SPEED = 1500.0                                                                   # m/s


def one(job):
    stem, path, cal, used = job
    with np.load(path) as q:
        new, more = lander.whales(q["d"], cal, used)
    if not new:
        return []
    (az, low), (_, high) = lander.azel(more["direct"], cal["up"]), lander.azel(more["echo"], cal["up"])
    place = {(float(a), float(b)): i for i, (a, b) in enumerate(zip(az, low))}
    out = []
    for w in new:
        m = np.flatnonzero(w["paired"])
        i, part, depth = np.array([place[float(a), float(b)] for a, b in zip(w["raw_az"][m], w["raw_el"][m])], int), w["t"][m] // 30, []
        for q in np.unique(part):
            k = i[part == q]
            a, b = np.radians(np.median(low[k])), np.radians(np.median(high[k]))
            if len(k) < 5 or b <= a:
                continue
            r = np.median(more["delay"][k]) * SPEED / (1 / np.cos(b) - 1 / np.cos(a))
            h = r * (np.tan(a) + np.tan(b)) / 2
            if r < 1.5 * used and 0.4 * used < h < 2 * used:
                depth.append(h)
        if depth:
            out.append((stem.split(".")[1][:8], np.median(depth)))
    return out


if __name__ == "__main__":
    ups = {k: np.array(v) for k, v in json.loads(Path(sys.argv[1]).read_text()).items()}
    print("Water over each lander, m: as listed at NOAA, as used in our tracks, and by the sound of whales nearer than 1.5 water depths, 95% from days drawn again")
    for arg in sys.argv[2:]:
        name, rest = arg.split("=")
        tracks, clicks = rest.split(",")
        x, jobs = pickle.loads(Path(tracks).read_bytes()), []
        for file, v in x["files"].items():
            stem = file.split("/")[-1].replace(".flac", "")
            day = stem.split(".")[1][:8]
            up = ups[next(label for label, lo, hi in STANDS if lo <= day <= hi)] if name == "ble384" else x["cal"]["up"]
            if v[0]:
                jobs.append((stem, Path(clicks) / f"{stem}.npz", dict(x["cal"], up=up), x["depth"]))
        with Pool(4) as pool:
            days = {}
            for day, h in (q for r in pool.imap(one, jobs, chunksize=8) for q in r):
                days.setdefault(day, []).append(h)
        d, rng = list(days.values()), np.random.default_rng(0)
        lo, hi = np.percentile([np.median(np.concatenate([d[i] for i in rng.integers(len(d), size=len(d))])) for _ in range(1000)], [2.5, 97.5])
        print(f"  {name}  listed {LISTED[name]}   used {x['depth']:.0f}   by sound {np.median(np.concatenate(d)):.0f} ({lo:.0f} to {hi:.0f}), {sum(map(len, d))} whales on {len(d)} days", flush=True)
