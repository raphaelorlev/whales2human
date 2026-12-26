"""More codas at Blake Escarpment that are probably a sperm whale's: callers only, no listener is looked at.

  python3 longer.py find CODAS.py KEPT FOUND.csv JOBS                 the rules of #3090 and T-1524 on the clicks that hear.py kept, forwards and in reversed time
  python3 longer.py pulses FOUND.csv LISTS OUT.csv JOBS               the pulse test of #3170 on these rows and on the runs of T-1524. LISTS: hear.py list and listen.py files, with a comma
  python3 longer.py whales KEPT[,KEPT2] blake-whales.csv JOBS         the hunting whales that hear.py followed for 60 clicks or more and whose pulses have a clear spacing
  python3 longer.py join known.csv OUT.csv[,OUT2.csv] blake-whales.csv blake-codas.csv
                                                                      one list. A coda that stands in several sources counts once, in the order of ORDER. hours: to the nearest recording with such a
                                                                      whale, in the tables of T-2986 or in blake-whales.csv
  python3 longer.py clicks blake-codas.csv KEPT[,KEPT2] OUT.parquet   every click of these recordings, 11.8 dB and more, in the form of the click tables of T-2986 (needs pyarrow)

CODAS.py is experiments/coda-hunters/codas.py of @sergey-nechaev, commit 9183f6636e01 of #3090, taken as it is. The rule of T-1524 (@yesetsissenov) is codas() in experiments/adeon_codas.py, and its own
runs are experiments/adeon-codas-dev.csv and -held.csv. Their start is rounded to 10 ms and their gaps to 1 ms, so they are laid on the loudest moments first."""

import bisect
import collections
import csv
import datetime
import gzip
import importlib.util
import json
import multiprocessing
import pathlib
import sys

import hear  # noqa: F401, it finds the folders of the modules below
import numpy as np
import tables
from hear import lander, length, listen
from scipy import signal

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "adeon-onsets")]
import adeon_codas

SNR, RATE = 11.8, 16000  # dB, as in the click tables of T-2986
BESIDE, SOON, ALIKE = 8.0, 120.0, 0.1  # degrees, s and ms to a clear row (#3170)
RUNS = {"AMAR384": "BLE2018-384", "AMAR705": "BLE2019-705"}
ORDER = ["#3170", "#3090", "T-1524", "rule of T-1524"]


def rule(path):
    s = importlib.util.spec_from_file_location("hunters", path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def find_one(job):
    program, path = job
    hunters, recorder, recording = rule(program), path.parent.name, path.stem.split(".")[1]
    cal = listen.array(recorder, recording)
    with np.load(path) as z:
        d = z["d"]
        end = float(len(z["noise"]))
    d = d[d[:, 1] >= SNR]
    if not 0 < len(d) <= listen.MOST or not tables.fit(d, cal) >= hunters.FIT:
        return []
    q = tables.every_click(recording, d, cal, [])
    job = [np.asarray(q[k]) for k in ("second", "bearing", "height", "loud", "echo")]
    t, out = q["second"].astype(float), []
    for r in hunters.one((recording, *job, q["whale"].astype(int), q["low"])):
        _, way, second, clicks, bearing, height, loud, *_ = r
        gaps = np.array(r[-1].split(), float) / 1000
        at = float(second) + np.r_[0, np.cumsum(gaps if way == "forward" else gaps[::-1])]
        times = " ".join(f"{t[np.argmin(np.abs(t - v))]:.4f}" for v in at)
        out.append((recorder, recording, way, second, clicks, loud, bearing, height, "#3090", times))
    return out + slowing(recorder, recording, d, cal, end)


def slowing(recorder, recording, d, cal, end):
    """The rule of T-1524: six to twelve clicks, evenly spaced and slower at the end, with silence around them. Copies are left out"""
    c, u = lander.directions(d, cal, SNR)
    t, keep, recent, out = c[:, 0].astype(float), [], [], []
    for i in range(len(t)):  # as in adeon_codas.clicks: later pulses and near reflections of a click come from its direction at once
        recent = [j for j in recent if t[i] - t[j] < adeon_codas.MERGE]
        if not any(u[i] @ u[j] >= np.cos(np.radians(adeon_codas.SAME)) for j in recent):
            keep.append(i)
            recent.append(i)
    table = np.column_stack([t[keep], c[keep, 1], np.zeros((len(keep), 2)), u[keep]])
    for way, clicks in (("forward", table), ("backward", adeon_codas.backwards(table, end))):
        for r in adeon_codas.codas(clicks, (0, end)) if len(table) else []:
            if r["echo"] is None:
                times = r["t0"] + np.r_[0, np.cumsum(r["gaps"])]
                times = times if way == "forward" else (end - times)[::-1]
                (bearing,), (height,) = lander.azel(r["u"][None], cal["up"])
                about = f"{times[0]:.3f}", r["n"], f"{r['level']:.1f}", f"{tables.compass(bearing):.1f}", f"{height:.1f}"
                out.append((recorder, recording, way, *about, ORDER[3], " ".join(f"{v:.4f}" for v in times)))
    return out


def find(program, kept, out, jobs):
    with (HERE.parent / "whale-minutes" / "days.csv").open() as f:
        other = {(r["recorder"], r["day"]) for r in csv.DictReader(f) if r["kind"] == "other"}
    files = [q for q in sorted(pathlib.Path(kept).glob("*/*Z.npz")) if (q.parent.name, q.stem.split(".")[1][:8]) not in other]
    with multiprocessing.Pool(int(jobs)) as pool:
        rows = [r for some in pool.imap(find_one, [(program, q) for q in files], chunksize=8) for r in some]
    for name in ("adeon-codas-dev.csv", "adeon-codas-held.csv"):
        with (HERE.parent / name).open() as f:
            for r in csv.DictReader(f):
                amar, recording = r["file"].split("/")[-1].split(".")[:2]
                if amar in RUNS:
                    t = float(r["start_s"]) + np.r_[0, np.cumsum(np.array(r["gaps_ms"].split(), float) / 1000)]
                    about = r["start_s"], len(t), r["level_db"], r["azimuth"], r["elevation"]
                    rows.append((RUNS[amar], recording, "forward", *about, "T-1524", " ".join(f"{v:.3f}" for v in t)))
    write(out, "recorder recording way second clicks loud bearing height source times", rows)
    print(len(files), "recordings,", collections.Counter((r[-2], r[2]) for r in rows))


def write(path, head, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head.split())
        w.writerows(rows)


def align(y, times):
    """The shift that puts the clicks of a run on the loudest moments, then for each click the loudest moment within 2.5 ms"""
    e, k = np.convolve((y**2).sum(0), np.ones(16) / 16, "same"), times * RATE
    inside = lambda v, r: r <= v < len(e) - r - 1
    best = max(range(-240, 241, 4), key=lambda s: sum(np.log(e[int(v + s) - 8 : int(v + s) + 9].max() + 1e-20) for v in k if inside(v + s, 8)))
    at = [int(v + best) for v in k if inside(v + best, 40)]
    return np.array([(v - 40 + np.argmax(e[v - 40 : v + 41])) / RATE for v in at])


def pulses_one(job):
    parts, rows = job
    x, _ = listen.sound(parts)
    y, out = np.stack([signal.sosfiltfilt(length.SOS, h).astype("f4") for h in x]), []
    for r in rows:
        t = np.array(r["times"].split(), float)
        t = align(y, t) if r["source"] == "T-1524" else t
        t = t[(t * RATE > 110) & (t * RATE < x.shape[1] - 400)]
        if len(t) >= 5:
            c = length.cepstra(y, t)
            s, height, ok = length.spacing(np.stack([c[0::2].mean(0), c[1::2].mean(0)]).astype(float))
            head = [r[k] for k in ("recorder", "recording", "way", "second", "clicks", "loud", "bearing", "height", "source")]
            out.append((*head, f"{s:.3f}", f"{height:.1f}", int(ok), " ".join(f"{v:.4f}" for v in t)))
    return out


def pulses(found, lists, out, jobs):
    parts, by = {}, collections.defaultdict(list)
    for name in lists.split(","):
        some = json.loads(pathlib.Path(name).read_text())
        parts |= {(r, n.split(".")[1]): p for r, n, p in (some["take"] if isinstance(some, dict) else some)}
    with open(found) as f:
        for r in csv.DictReader(f):
            by[r["recorder"], r["recording"]].append(r)
    with multiprocessing.Pool(int(jobs)) as pool:
        rows = [r for some in pool.imap(pulses_one, [(parts[k], v) for k, v in sorted(by.items())]) for r in some]
    write(out, "recorder recording way second clicks loud bearing height source spacing peak clear times", rows)


def whales_one(path):
    out = []
    with np.load(path) as z:
        for k in z.files:
            if k.startswith("pulses"):
                spacing, _, clear = length.spacing(z[k].astype(float))
                clicks = z["clicks" + k[6:]]
                if clear and len(clicks) >= 60:
                    out.append((path.parent.name, path.stem.split(".")[1], len(clicks), f"{clicks[0]:.0f}", f"{clicks[-1]:.0f}", f"{spacing:.2f}"))
    return out


def whales(kept, out, jobs):
    files = [q for folder in kept.split(",") for q in sorted(pathlib.Path(folder).glob("*/*Z.npz"))]
    with multiprocessing.Pool(int(jobs)) as pool:
        rows = [r for some in pool.imap(whales_one, files, chunksize=32) for r in some]
    write(out, "recorder recording clicks first last spacing", rows)
    print(len(files), "recordings,", len(rows), "whales in", len({r[:2] for r in rows}))


def clicks(codas, kept, out):
    import pyarrow as pa
    import pyarrow.parquet as pq

    with open(codas) as f:
        want = sorted({(r["recorder"], r["recording"]) for r in csv.DictReader(f)})
    files, parts = {(q.parent.name, q.stem.split(".")[1]): q for folder in kept.split(",") for q in pathlib.Path(folder).glob("*/*Z.npz")}, []
    for recorder, recording in want:
        cal = listen.array(recorder, recording)
        with np.load(files[recorder, recording]) as z:
            d, seconds = z["d"], len(z["noise"])
        d = d[d[:, 1] >= SNR]
        c = tables.every_click(recording, d, cal, tables.alone(listen.whales(d, cal, seconds)))
        parts.append({"recorder": np.full(len(d), recorder)} | c | {"seconds": np.full(len(d), seconds, "f4")})
    table = pa.table({k: np.concatenate([p[k] for p in parts]) for k in parts[0]})
    pq.write_table(table, out, compression="zstd", compression_level=9, use_dictionary=["recorder", "recording"])
    print(len(want), "recordings,", len(table), "clicks")


def unit(r):
    b, h = np.radians([float(r["bearing"]), float(r["height"])])
    return np.array([np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h)])


def join(known, found, heard, out):
    when = lambda s: datetime.datetime.strptime(s, "%Y%m%dT%H%M%SZ").timestamp()
    near, every = {}, []
    with open(heard) as f:
        own = list(csv.DictReader(f))
    for recorder in RUNS.values():
        with gzip.open(HERE.parent / "whale-minutes" / "whales" / f"{recorder}.csv.gz", "rt") as f:
            some = {w["recording"] for w in csv.DictReader(f) if w["pulses"] and int(w["clicks"]) >= 60}
        near[recorder] = sorted(map(when, some | {w["recording"] for w in own if w["recorder"] == recorder}))
    with open(known) as f:
        first = [r | {"source": "#3170"} for r in csv.DictReader(f)]
    rows = []
    for name in found.split(","):
        with open(name) as f:
            rows += [r for r in csv.DictReader(f) if r["way"] == "forward"]
    more = [r | {"shown_by": "own pulses" if r["clear"] == "1" else ""} for r in rows]
    for r in first + sorted(more, key=lambda r: ORDER.index(r["source"])):
        t = [float(v) for v in r["times"].split()]
        same = [q for q in every if (q["recorder"], q["recording"]) == (r["recorder"], r["recording"]) and min(t[-1], q["end"]) > max(t[0], q["begin"])]
        if same:  # one coda once
            continue
        every.append(r | {"begin": t[0], "end": t[-1]})
    for r in every:
        t, some = when(r["recording"]), near[r["recorder"]]
        i = bisect.bisect_left(some, t)
        r["hours"] = min(abs(t - v) for v in some[max(0, i - 1) : i + 1]) / 3600
    for r in every:
        if not r["shown_by"]:
            for q in every:
                if q["shown_by"] == "own pulses" and (q["recorder"], q["recording"]) == (r["recorder"], r["recording"]):
                    apart = np.degrees(np.arccos(np.clip(unit(q) @ unit(r), -1, 1)))
                    if abs(q["begin"] - r["begin"]) <= SOON and apart <= BESIDE and abs(float(q["spacing"]) - float(r["spacing"])) <= ALIKE:
                        r["shown_by"] = "as its neighbour"
    every.sort(key=lambda r: (r["recorder"], r["recording"], r["begin"]))
    head = "recorder recording second clicks bearing height spacing shown_by hours source times"
    write(
        out,
        head,
        [
            [
                r["recorder"],
                r["recording"],
                f"{r['begin']:.3f}",
                len(r["times"].split()),
                *(r[k] for k in ("bearing", "height", "spacing", "shown_by")),
                f"{r['hours']:.1f}",
                r["source"],
                r["times"],
            ]
            for r in every
        ],
    )
    print(len(every), "rows,", collections.Counter((r["source"], bool(r["shown_by"])) for r in every))


if __name__ == "__main__":
    steps = {"find": (find, 4), "pulses": (pulses, 4), "whales": (whales, 3), "join": (join, 4), "clicks": (clicks, 3)}
    step, *rest = sys.argv[1:] or [""]
    steps[step][0](*rest) if step in steps and len(rest) == steps[step][1] else sys.exit(__doc__)
