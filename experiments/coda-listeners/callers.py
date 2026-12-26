"""Are the codas of this test codas? After the score and after @sergey-nechaev's check in #3099. Callers only, no listener is looked at.

  python3 callers.py list FOUND.pkl CALLERS.csv.gz KEPT [KEPT ...]                 every run of clicks that rule 2 takes for a coda in the counted encounters. KEPT is what listen.py or hear.py kept
  python3 callers.py pulses CALLERS.csv.gz PULSES.csv.gz LISTS JOBS KEPT [KEPT ...]  do they show the pulses of a sperm whale? LISTS: the lists of recordings of listen.py and hear.py, with a comma
  python3 callers.py read CALLERS.csv.gz PULSES.csv.gz                             prints callers.txt. Needs moves-after.csv.gz too

The pulse test is that of rule 4, on the 5 to 14 clicks of one run. Of each encounter up to four recordings at random, the more runs the likelier. They were drawn before the echoes of runs were taken
out. Beside them: in the same recordings four windows of each hunting whale, with as many clicks as a run drawn at random."""

import collections
import csv
import gzip
import json
import multiprocessing
import pathlib
import pickle
import sys

import listeners
import numpy as np
from listeners import lander, length, listen
from scipy import signal

HERE = pathlib.Path(__file__).resolve().parent
KINDS = "coda", "hunting, whale with pulses", "hunting, whale without"
EDGES = [1.9, 2.2, 2.6, 3.0, 3.4, 4.0, 5.0, 9.01]  # ms
PATCH, TEMPO, SOON = 5.0, 0.05, 60.0  # degrees, log, s


def rows_of(path):
    with gzip.open(path, "rt") as f:
        return list(csv.DictReader(f))


def write(path, head, rows):
    with gzip.open(path, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head.split())
        w.writerows(rows)


def kept_files(folders):
    return {(q.parent.name, q.stem.split(".")[1]): q for f in folders for q in sorted(pathlib.Path(f).glob("*/*Z.npz"))}


def make_list(found, out, *kept):
    """Rule 2 as in listeners.codas(), with what it says about each run. An echo of a run before it is kept here and marked"""
    files, rows = kept_files(kept), []
    for e, g in enumerate(listeners.encounters(pickle.loads(pathlib.Path(found).read_bytes()))):
        for r in g:
            if not r["number"]:
                continue
            cal, first = listen.array(r["recorder"], r["recording"]), []
            with np.load(files[r["recorder"], r["recording"]]) as z:
                d = z["d"]
            c, u = lander.directions(d, cal, 0)
            t, level, up = c[:, 0].astype(float), c[:, 1].astype(float), cal["up"]
            for own in listeners.groups(t, level, np.ascontiguousarray(u, float)):
                gap, loud = np.diff(t[own]), np.median(level[own])
                tempo = listeners.FIRST[0] < gap[:3].mean() < listeners.FIRST[1] and np.median(np.abs(np.diff(np.log(gap)))) < listeners.EVEN
                if not (tempo and loud >= listeners.LOUD and level[own].std() < listeners.SPREAD):
                    continue
                way = np.median(u[own], 0)
                way /= np.linalg.norm(way)
                same = [0 < t[own[0]] - s < listeners.ECHO and listeners.bearing(w, up) @ listeners.bearing(way, up) > listeners.WAY for s, w in first]
                if not any(same):
                    first.append((t[own[0]], way))
                (az,), (el,) = lander.azel(way[None], up)
                about = f"{gap.mean():.4f} {gap[-1] / gap[0]:.3f} {loud:.1f} {az:.1f} {el:.1f} {np.median(c[own, 8]):.2f}".split()
                where = f"{g[0]['recorder']} {g[0]['recording']}", r["recorder"], r["recording"]
                rows.append((e, *where, int(any(same)), len(own), *about, " ".join(f"{x:.4f}" for x in t[own])))
    write(out, "encounter name recorder recording echo clicks gap last_to_first loud bearing height khz times", rows)


def clear(y, clicks):
    c = length.cepstra(y, clicks)
    if len(c) < 4:
        return None
    s, height, ok = length.spacing(np.stack([c[0::2].mean(0), c[1::2].mean(0)]).astype(float))
    return f"{s:.2f}", f"{height:.1f}", int(ok)


def one(job):
    (recorder, recording), parts, codas, kept = job
    x, _ = listen.sound(parts)
    y = np.stack([signal.sosfiltfilt(length.SOS, h).astype("f4") for h in x])
    rng, out, sizes = np.random.default_rng(int(recording[9:15])), [], []
    e = codas[0]["encounter"]
    for r in codas:
        t = np.array(r["times"].split(), float)
        if v := clear(y, t):
            out.append((e, recorder, recording, KINDS[0], r["echo"], len(t), r["loud"], *v))
            sizes.append(len(t))
    with np.load(kept) as z:
        d = z["d"]
        for k in z.files:
            if k.startswith("pulses"):
                has, t = bool(length.spacing(z[k].astype(float))[2]), z["clicks" + k[6:]].astype(float)
                for _ in range(4):
                    n = int(rng.choice(sizes)) if sizes else 8
                    i = int(rng.integers(0, max(len(t) - n, 1)))
                    if v := clear(y, t[i : i + n]):
                        near = np.searchsorted(d[:, 0], t[i : i + n]).clip(0, len(d) - 1)
                        out.append((e, recorder, recording, KINDS[1 if has else 2], 0, n, f"{np.median(d[near, 1]):.1f}", *v))
    return out


def pulses(callers, out, lists, jobs, *kept):
    parts, by = {}, collections.defaultdict(lambda: collections.defaultdict(list))
    for name in lists.split(","):
        some = json.loads(pathlib.Path(name).read_text())
        parts |= {(r, n.split(".")[1]): p for r, n, p in (some["take"] if isinstance(some, dict) else some)}
    for r in rows_of(callers):
        by[int(r["encounter"])][r["recorder"], r["recording"]].append(r)
    files, rng, work = kept_files(kept), np.random.default_rng(0), []
    for _, g in sorted(by.items()):
        keys = sorted(g)
        w = np.array([len(g[k]) for k in keys], float)
        work += [(keys[i], parts[keys[i]], g[keys[i]], files[keys[i]]) for i in rng.choice(len(keys), min(4, len(keys)), replace=False, p=w / w.sum())]
    with multiprocessing.Pool(int(jobs)) as pool:
        rows = [r for some in pool.map(one, work, chunksize=1) for r in some]
    write(out, "encounter recorder recording what echo clicks loud ms peak clear", rows)


def share(rows):
    """Share of runs with a clear spacing of pulses, 95% by drawing encounters"""
    if not rows:
        return "none"
    names = sorted({r["encounter"] for r in rows})
    at, a = {e: i for i, e in enumerate(names)}, np.zeros((len(names), 2))
    for r in rows:
        a[at[r["encounter"]]] += int(r["clear"]), 1
    d = np.random.default_rng(0).multinomial(len(names), np.full(len(names), 1 / len(names)), 4000) @ a
    lo, hi = np.percentile(d[:, 0] / np.maximum(d[:, 1], 1), [2.5, 97.5])
    return f"{100 * a[:, 0].sum() / a[:, 1].sum():.0f}% ({100 * lo:.0f} to {100 * hi:.0f}) of {len(rows)} in {len(names)} encounters"


def read(callers, found):
    all_, tried = ([r for r in rows_of(f) if r["echo"] == "0"] for f in (callers, found))
    print(len(all_), "runs of clicks that rule 2 takes for a coda,", len({(r["recorder"], r["recording"]) for r in tried}), "recordings tried for pulses")
    blake = lambda r: r["recorder"].startswith("BLE")
    for name, where in (("outside Blake Escarpment", lambda r: not blake(r)), ("Blake Escarpment", blake)):
        for k in KINDS:
            print(f"  {name:25} {k:27} {share([r for r in tried if where(r) and r['what'] == k])}")
    for k in KINDS[:2]:
        print(f"  outside, 16 to 19 dB      {k:27} {share([r for r in tried if not blake(r) and r['what'] == k and 16 <= float(r['loud']) < 19])}")
    print("spacing of the pulses where it is clear, ms, from:  ", " ".join(f"{x:4.1f}" for x in EDGES[:-1]))
    for name, where in (("outside Blake Escarpment", lambda r: not blake(r)), ("Blake Escarpment", blake)):
        for k in KINDS:
            some = [float(r["ms"]) for r in tried if where(r) and r["what"] == k and r["clear"] == "1"]
            print(f"  {name:25} {k:27}", " ".join(f"{x:4d}" for x in np.histogram(some, EDGES)[0]), f"  under 2.6: {100 * np.mean(np.array(some) < 2.6):.0f}%")
    pairs, seen = collections.Counter(), collections.defaultdict(list)
    for r in rows_of(HERE / "moves-after.csv.gz"):
        if r["move"] != "0":
            pairs[f"{r['recorder']} {r['recording']}"] += int(r["pairs"]) / listeners.MOVES
    name = {r["encounter"]: r["name"] for r in all_}
    for r in tried:
        if r["what"] == KINDS[0] and not blake(r):
            seen[r["encounter"]].append(int(r["clear"]))
    w = np.array([(pairs[name[e]], pairs[name[e]] * np.mean(v)) for e, v in seen.items()])
    d = np.random.default_rng(0).multinomial(len(w), np.full(len(w), 1 / len(w)), 4000) @ w
    lo, hi = np.percentile(d[:, 1] / d[:, 0], [2.5, 97.5])
    best = np.mean([int(r["clear"]) for r in tried if r["what"] == KINDS[1] and not blake(r)])
    some = np.array([w[:, 1].sum() / w[:, 0].sum(), lo, hi]) * 100
    print(f"outside Blake Escarpment, each encounter by its pairs of a coda and a listener at moved times ({w[:, 0].sum():.0f} of {sum(pairs.values()):.0f}):")
    print("  with pulses {:.1f}% ({:.1f} to {:.1f}). Over that of the hunting whales with pulses: {:.0f}% ({:.0f} to {:.0f})".format(*some, *some / best))
    print(
        "recorder: with pulses, codas | the same, hunting whales with pulses | all codas: below -5 degrees, kHz, gap in ms, last gap to the first, most from one 10 degree patch"
    )
    by = collections.defaultdict(list)
    for r in all_:
        by[r["recorder"]].append(r)
    for k, v in sorted(by.items()):
        az, el, khz, gap, last = (np.array([float(r[c]) for r in v]) for c in ("bearing", "height", "khz", "gap", "last_to_first"))
        day = np.array([r["recording"][:8] for r in v])
        near = [(np.abs((az - a + 180) % 360 - 180) < PATCH / max(np.cos(np.radians(e)), 0.2)) & (np.abs(el - e) < PATCH) for a, e in zip(az, el, strict=True)]
        best = max(near, key=np.sum)
        mine = [r for r in tried if r["recorder"] == k]
        print(
            f"  {k:12} {share([r for r in mine if r['what'] == KINDS[0]]):42} | {share([r for r in mine if r['what'] == KINDS[1]]):42} | "
            f"{100 * np.mean(el < -5):3.0f}% of {len(v)}, {np.median(khz):.1f}, {1000 * np.median(gap):.0f}, {np.median(last):.2f}, {100 * best.mean():.0f}% on {len(set(day[best]))} of {len(set(day))} days"
        )
    rooms, alike = collections.defaultdict(list), []
    for r in all_:
        rooms[r["recorder"], r["recording"]].append(
            (float(r["times"].split()[0]), float(r["bearing"]), float(r["height"]), int(r["clicks"]), np.log(float(r["gap"])))
        )
    for v in rooms.values():
        v.sort()
        for i, a in enumerate(v):
            after = [b for b in v[i + 1 :] if b[0] - a[0] <= SOON and abs((a[1] - b[1] + 180) % 360 - 180) < 6 and abs(a[2] - b[2]) < 6][:1]
            alike += [a[3] == b[3] and abs(a[4] - b[4]) < TEMPO for b in after]
    print(f"the next one from the same direction within a minute has as many clicks and the same tempo within 5%: {100 * np.mean(alike):.0f}% of {len(alike)}")


if __name__ == "__main__":
    {"list": make_list, "pulses": pulses, "read": read}[sys.argv[1]](*sys.argv[2:])
