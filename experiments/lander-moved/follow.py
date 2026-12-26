"""Follow the whales of AMAR384 again, every recording with the vertical of its own period. See README.md.

    python3 follow.py TRACKS.pkl CLICKS_DIR verticals.json OUT.pkl [--jobs N] [--season] [--water M] [--left-out] [--jump]

--jump: bearings with the jump of 5 November 2019, as published until 26 December 2026.
--season: one vertical, that of the first program, as a test of this one, and for the other landers. --water: another depth of water over the lander, in m.
Only recordings in which the first program found a whale are followed again. One that had none with the old vertical stays without: --left-out counts what that costs. Stops if the clicks of a recording are missing.
Writes OUT.pkl, and OUT-checked.pkl without echoes that come from a wrong height (echo_check.py)."""
import argparse
import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
import echo_check                                                                                # noqa: E402
import lander                                                                                    # noqa: E402
from moved import STANDS                                                                         # noqa: E402


def bearings_from(axis):
    """lander.azel with one zero for all stands. By itself it measures bearings from the x axis of the instrument, but from the y axis once the vertical is within 26 degrees of x.
    From 5 November 2019 AMAR384 leans that way, and until 26 December 2026 its bearings jumped by some 83 degrees there"""
    def azel(u, up):
        a = np.cross(up, axis)
        a /= np.linalg.norm(a)
        return np.degrees(np.arctan2(u @ np.cross(up, a), u @ a)), np.degrees(np.arcsin(np.clip(u @ up, -1, 1)))
    return azel


def one(job):
    name, path, cal, depth = job
    if "axis" in cal:
        lander.azel = bearings_from(cal["axis"])
    with np.load(path) as q:
        new = lander.whales(q["d"], cal, depth)[0]
    checked = echo_check.one((name, path, cal, depth, new)) if new else (name, [], [])
    return name, new, checked[1], checked[2]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("tracks"), a.add_argument("clicks"), a.add_argument("verticals"), a.add_argument("out"), a.add_argument("--jobs", type=int, default=4), a.add_argument("--season", action="store_true"), a.add_argument("--water", type=float), a.add_argument("--left-out", action="store_true"), a.add_argument("--jump", action="store_true")
    a = a.parse_args()
    x = pickle.loads(Path(a.tracks).read_bytes())
    ups = {k: np.array(v) for k, v in json.loads(Path(a.verticals).read_text()).items()}
    jobs, part, lost = [], {}, []
    water = a.water or x["depth"]
    zero = {} if a.season or a.jump else dict(axis=[1, 0, 0] if abs(x["cal"]["up"][0]) < 0.9 else [0, 1, 0])
    for name, v in x["files"].items():
        stem = name.split("/")[-1].replace(".flac", "")
        day = stem.split(".")[1][:8]
        part[name] = "one vertical" if a.season else next(label for label, lo, hi in STANDS if lo <= day <= hi)
        p = Path(a.clicks) / f"{stem}.npz"
        if x["files"][name][0]:
            jobs.append((name, p, dict(x["cal"], up=x["cal"]["up"] if a.season else ups[part[name]], **zero), water))
            if not p.exists():
                lost.append(p.name)
    if lost:
        sys.exit(f"{len(lost)} of {len(jobs)} recordings with whales have no clicks in {a.clicks}, the first is {lost[0]}. Nothing written")
    raw, checked, notes = dict(x["files"]), dict(x["files"]), {}
    with Pool(a.jobs) as pool:
        for name, new, good, q in pool.imap_unordered(one, jobs, chunksize=4):
            raw[name], checked[name] = (new, *x["files"][name][1:]), (good, *x["files"][name][1:])
            notes.setdefault(part[name], []).extend(q)
    out = Path(a.out)
    x["depth"] = water
    out.write_bytes(pickle.dumps(dict(x, files=raw)))
    out.with_name(out.stem + "-checked.pkl").write_bytes(pickle.dumps(dict(x, files=checked)))
    for label in ["one vertical"] if a.season else [s[0] for s in STANDS]:
        q = np.array(notes[label])
        print(f"{label:22s} {len(q):5d} whales, middle misfit of the echo {np.median(q[:, 0]):+.1f} degrees, beyond {echo_check.LIMIT:.0f} degrees {np.mean(abs(q[:, 0]) > echo_check.LIMIT):.1%}, taken out {np.mean(q[:, 2] < echo_check.LEAST):.1%}")
    print(f"{sum(len(v[0]) for v in x['files'].values())} whales before, {sum(len(v[0]) for v in raw.values())} now, {sum(len(v[0]) for v in checked.values())} with an echo that fits")
    if a.left_out:
        have, jobs = {name.split("/")[-1].replace(".flac", "") for name in x["files"]}, []
        for p in sorted(Path(a.clicks).glob("*.npz")):
            if p.stem not in have:
                jobs.append((p.stem, p, x["cal"] if a.season else dict(x["cal"], up=ups[next(label for label, lo, hi in STANDS if lo <= p.stem.split(".")[1][:8] <= hi)], **zero), water))
        with Pool(a.jobs) as pool:
            more = [len(r[1]) for r in pool.imap_unordered(one, jobs, chunksize=8)]
        print(f"{len(jobs)} recordings in which the first program had found no whale, not followed again. {sum(n > 0 for n in more)} of them would now have {sum(more)} whales")
