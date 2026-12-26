"""Hear Blake Escarpment once more, at a lower threshold and in more hours than for the whale minutes: codas come from whales that are not hunting. No sound is kept.

  python3 hear.py list LIST.json                    the recordings with MD5: three hours around hunting clicks (#2069) and around the hours that JASCO marked for sperm whales
  python3 hear.py run LIST.json OUT JOBS [FROM TO]  one small file each in OUT, for recordings from FROM to TO (YYYYMMDD). It can be started again

Each file has what whale-minutes/listen.py keeps: every click with the delays between the hydrophones, the background, and the pulses of each hunting whale."""

import bisect
import contextlib
import csv
import datetime
import gzip
import json
import multiprocessing
import os
import pathlib
import sys
import tempfile

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "whale-minutes"), str(HERE.parent / "adeon")]

import length
import listen
import numpy as np
from listen import lander
from scipy import signal

RECORDERS, HOURS, THRESHOLD = ("BLE2018-384", "BLE2019-705"), 3, 6.0  # times the background. The whale minutes use 15


def when(name):
    return datetime.datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ")


def make_list(out):
    import inputs

    sure = {}
    for line in gzip.decompress((listen.SOURCE / "inputs-recordings.txt.gz").read_bytes()).decode().splitlines():
        recorder, name = line.split()[:2]
        sure.setdefault(recorder, []).append(when(name))
    marked = [datetime.datetime.fromisoformat(r["hour"]) for r in csv.DictReader((HERE.parent / "adeon-codas-hours.csv").open()) if r["site"] == "BLE"]
    every = []
    for r in csv.DictReader((listen.SOURCE / "inputs.csv").open()):
        if r["recorder"] not in RECORDERS:
            continue
        whales = sorted(sure[r["recorder"]] + marked + [m + datetime.timedelta(minutes=59) for m in marked])
        listing = inputs.listing(r["folder"])
        for name in sorted(listing):
            i, t = bisect.bisect(whales, when(name)), when(name)
            if any(abs((whales[k] - t).total_seconds()) <= HOURS * 3600 for k in (i - 1, i) if 0 <= k < len(whales)):
                every.append([r["recorder"], name, sorted(listing[name], key=lambda f: (not f[0].endswith(".flac"), len(f[0])))[:1]])
    print(len(every), "recordings,", round(sum(f[2] for *_, v in every for f in v) / 1e12, 2), "TB")
    pathlib.Path(out).write_text(json.dumps(every))


def one(job):
    recorder, name, parts, out = job
    target = pathlib.Path(out) / recorder / f"{name}.npz"
    if target.exists():
        return ""
    try:
        x, _ = listen.sound(parts)
        d, noise = lander.detect(x, thr=THRESHOLD)
        d = lander.usable(d).astype("f4")
        keep = {"d": d, "noise": (10 * np.log10(noise + 1e-20)).astype("f4")}
        y = None
        for i, (*_, clicks) in enumerate(listen.whales(d[d[:, 1] > 11.8], listen.ARRAYS[recorder], len(noise)) if 10 <= len(d) <= listen.MOST else []):
            if len(clicks) >= 60:
                y = np.stack([signal.sosfiltfilt(length.SOS, h).astype("f4") for h in x]) if y is None else y
                c = length.cepstra(y, clicks)
                keep |= {f"clicks{i}": clicks.astype("f4"), f"pulses{i}": np.stack([c[0::2].mean(0), c[1::2].mean(0)]).astype("f2")}
        with tempfile.TemporaryDirectory(dir=target.parent) as own:  # two runs beside each other cannot write into one file
            part = pathlib.Path(own) / target.name
            np.savez_compressed(part, **keep)
            with contextlib.suppress(FileExistsError):  # a result that is there stays
                os.link(part, target)
        return ""
    except Exception as e:  # written down and tried again at the next start
        return f"{recorder} {name} {e!r}"


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "list" and len(rest) == 1:
        make_list(rest[0])
    elif step == "run" and len(rest) in (3, 5):
        first, last = rest[3:] or ("0", "9")
        jobs = [(*j, rest[1]) for j in json.loads(pathlib.Path(rest[0]).read_text()) if first <= j[1].split(".")[1][:8] <= last]
        for r in {j[0] for j in jobs}:
            (pathlib.Path(rest[1]) / r).mkdir(parents=True, exist_ok=True)
        jobs = [j for j in jobs if not (pathlib.Path(rest[1]) / j[0] / f"{j[1]}.npz").exists()]
        print(len(jobs), "recordings to go", flush=True)
        bad = 0
        with multiprocessing.Pool(int(rest[2])) as pool:
            for i, problem in enumerate(pool.imap_unordered(one, jobs, chunksize=2), 1):
                if problem:
                    bad += 1
                    print("PROBLEM", problem, flush=True)
                if i % 1000 == 0 or i == len(jobs):
                    print(i, "done,", bad, "problems", flush=True)
    else:
        sys.exit(__doc__)
