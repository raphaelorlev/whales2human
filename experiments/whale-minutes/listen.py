"""Listen once to 32 open recorders on the sea floor and keep what cannot be had again without the sound. See tools/whale-minutes.md.

  python3 listen.py files FILES.json          names, sizes and MD5 of the recordings of #2069, checked against its digests
  python3 listen.py run FILES.json OUT JOBS [RECORDER ...]
                                              streams every recording once (1.9 TB, no sound is kept), one small file for each in OUT. Can be started again

Kept of each recording: its clicks with the delays between the hydrophones, the background, and for each whale the mean cepstrum of its clicks, which shows the length
of the body. Detector, tracks and cepstra are those of @abarsegov (adeon/lander.py, far.py, length.py). The shape of the arrays is that of the makers, see arrays()."""

import base64
import csv
import gzip
import hashlib
import io
import json
import multiprocessing
import os
import pathlib
import sys

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
HERE = pathlib.Path(__file__).resolve().parent
SOURCE = HERE.parent / "start-stop"
sys.path[:0] = [str(HERE.parent / "adeon"), str(SOURCE)]

import far
import lander
import length
import numpy as np
from scipy import signal

OCTAVES = 16 * 2.0 ** np.arange(9)  # Hz, middle of each band of the background, 16 Hz to 4 kHz
MOST = 40000  # clicks in a recording, above it is noise (as in far.py)
JOBS = int(os.environ.get("JOBS", 2))  # processes at a time in the programs that read OUT


def recorders():
    return {r["recorder"]: r for r in csv.DictReader((HERE / "recorders.csv").open())}


def ends(r):
    """The hydrophones at the ends of the arms x, y and up. At six recorders in and before the Gulf of Maine the two level ones have changed places, as ships show
    (gulf/recorders.csv)"""
    level = [h for h in (1, 2, 3) if h != int(r["corner"]) - 1]
    return (level[::-1] if r.get("swapped") == "yes" else level) + [0]


def shape(recorder):
    """The matrix that makes delays along the three arms (in m) of what lander.detect gives. By the guide of the makers three arms of about 50 cm stand at right angles, one of them
    upright with hydrophone 1 on top. x points along the arm of hydrophone 2, y along the other one, or x along the other one where they are swapped"""
    r = recorders()[recorder]
    return np.stack([lander.VERT[h] - lander.VERT[int(r["corner"]) - 1] for h in ends(r)])


def vertical(r):
    lean, toward = np.radians([float(r["lean"]), float(r["toward"])])
    return np.array([np.sin(lean) * np.cos(toward), np.sin(lean) * np.sin(toward), np.cos(lean)])


def arrays():
    """For each recorder the matrix that makes a direction of the delays, the vertical, and the depth. Lengths of the arms and lean of the mast come from the clicks (place.py)"""
    out = {}
    for name, r in recorders().items():
        arms = np.array([float(r[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")])  # at 1500 m/s
        out[name] = {"T": shape(name) / arms[:, None], "up": vertical(r), "depth": float(r["depth_m"])}
        if r["samples_per_s"] == "8000":
            out[name] |= lander.LOW_TRACK
    return out


def array(recorder, stamp):
    """The array as it stood when a recording began. Some recorders leaned another way from a day on (moved.csv)"""
    late = [r for r in MOVED if r["recorder"] == recorder and r["from"] <= stamp]
    return ARRAYS[recorder] | ({"up": vertical(late[-1])} if late else {})


def files(out):
    import inputs

    wanted = {}
    for x in gzip.decompress((SOURCE / "inputs-recordings.txt.gz").read_bytes()).decode().splitlines():
        wanted.setdefault(x.split()[0], []).append(x.split()[1])
    every, rest = [], []
    for r in csv.DictReader((SOURCE / "inputs.csv").open()):
        if r["recorder"] not in ARRAYS:  # VAC2017-375, whose hydrophones fit no shape
            continue
        listing = {}
        for folder in r["folder"].split("|"):
            for k, v in inputs.listing(folder).items():
                listing.setdefault(k, []).extend(v)
        use = sorted(x for w in wanted[r["recorder"]] for x in listing[w])
        same = hashlib.sha256("\n".join(f"{n} {m} {s}" for n, m, s in use).encode()).hexdigest() == r["sha256_of_name_md5_size"]
        print(r["recorder"], len(wanted[r["recorder"]]), "recordings", len(use), "files", "as in #2069" if same else "CHANGED", flush=True)
        folders = lambda k: {f[0].split("/")[3] for f in listing[k]}  # one for each hydrophone in 2017 and 2018, one for all four later
        for w in wanted[r["recorder"]]:
            pick = {}  # one file for each folder. Some recordings are there twice, as FLAC and as WAV
            for f in sorted(listing[w], key=lambda f: (not f[0].endswith(".flac"), len(f[0]))):
                pick.setdefault(f[0].split("/")[3], f)
            every.append([r["recorder"], w, sorted(pick.values())])
        whole = max(len(folders(w)) for w in wanted[r["recorder"]])
        rest += [[r["recorder"], k] for k in sorted(set(listing) - set(wanted[r["recorder"]])) if len(folders(k)) == whole]  # with all four hydrophones
    print(len(every), "recordings,", round(sum(f[2] for *_, v in every for f in v) / 1e12, 2), "TB,", len(rest), "others left out by #2069")
    pathlib.Path(out).write_text(json.dumps({"take": every, "leave": rest}))


def sound(parts):
    """Four hydrophones, as they were recorded, and samples a second"""
    import soundfile

    x = []
    for name, md5, _ in parts:
        b = lander.fetch(name)
        if base64.b64encode(hashlib.md5(b).digest()).decode() != md5:
            raise ValueError("not the file of the list")
        with soundfile.SoundFile(io.BytesIO(b)) as f:
            rate = f.samplerate
            x.append(f.read(-1, dtype="float32", always_2d=True).T)
    if len({y.shape[1] for y in x}) > 1 or sum(len(y) for y in x) != 4 or rate not in (8000, 16000):
        raise ValueError(f"{[y.shape for y in x]} at {rate} Hz")
    return np.concatenate(x), rate


def background(x, rate):
    """Power in each octave in each full minute, in dB of full scale"""
    n = len(x) // (60 * rate)
    s = np.abs(np.fft.rfft(x[: n * 60 * rate].reshape(n, 60, rate) * np.hanning(rate).astype("f4"), axis=2)) ** 2 / (0.375 * rate**2 / 2)
    f = np.arange(s.shape[2])
    with np.errstate(divide="ignore"):
        return np.stack([10 * np.log10(s[:, :, (f >= c / 2**0.5) & (f < c * 2**0.5)].sum(2).mean(1)) for c in OCTAVES], 1)


def echoes(d, cal):
    """Times of the clicks that are echoes off the surface: they follow the clicks of a whale from the same bearing, but higher, with a steady delay (lander.whales)"""
    trains, rest = lander.whales(d, cal, cal["depth"])
    if rest is None:
        return np.zeros(0, d.dtype)
    heard = lander.directions(d, cal, cal.get("snr", 11.8))[0][:, 0]
    return np.setdiff1d(heard, np.concatenate([rest["t"], *(w["t"] for w in trains)]).astype(d.dtype))


def whales(d, cal, seconds):
    """Every whale of a recording: where it was every 30 s (times and unit vectors) and the times of its clicks.

    A whale is a direction, 3 degrees around, with 12 clicks and 10 steady intervals in a minute. It is followed for 3 minutes or more while it moves by less than 3 degrees
    from one window to the next. So it was in far.py of #1782, but by the bearing alone, because the verticals were not trusted there. Echoes are taken out before."""
    if not 60 <= len(d) <= MOST:
        return []
    d = d[~np.isin(d[:, 0], echoes(d, cal))]
    d, u = lander.directions(d, cal, 11.8)
    d, u = d[d[:, 8] < far.KHZ], u[d[:, 8] < far.KHZ].astype("f4")
    t = d[:, 0].astype(float)
    near, apart, link = np.cos(np.radians([far.HALF, 2 * far.HALF, far.LINK]))
    seen = []
    for a in np.arange(0, max(seconds, 300) - far.WINDOW + 1, far.STEP):
        i, j = np.searchsorted(t, (a, a + far.WINDOW))
        v = u[i:j]
        count = (v @ v.T > near).sum(1)
        while len(v) and count.max() >= far.CLICKS:
            k = count.argmax()
            g = np.median(v[v @ v[k] > near], 0)
            g /= np.linalg.norm(g)
            own = v @ g > near
            if own.sum() >= far.CLICKS and far.steady(t[i:j][own]) >= far.STEADY:
                seen.append((a + far.WINDOW / 2, g))
            count[v @ g > apart] = count[k] = 0
    tracks = []
    for s, g in seen:
        before = [w for w in tracks if 0 < s - w[-1][0] <= 2 * far.STEP and w[-1][1] @ g > link]
        if before:
            max(before, key=lambda w: w[-1][1] @ g).append((s, g))
        else:
            tracks.append([(s, g)])
    out = []
    for w in tracks:
        if len(w) >= far.LENGTH:
            s, g = np.array([x[0] for x in w]), np.array([x[1] for x in w])
            k = (t >= s[0] - far.STEP) & (t <= s[-1] + far.STEP)
            way = np.stack([np.interp(t[k], s, g[:, c]) for c in range(3)], 1)
            clicks = t[k][(u[k] * way).sum(1) > near * np.linalg.norm(way, axis=1)]
            out.append((s, g, clicks[np.r_[True, np.diff(clicks) > 0.12]] if len(clicks) else clicks))
    return out


def one(job):
    recorder, name, parts, out = job
    target = pathlib.Path(out) / recorder / f"{name}.npz"
    if target.exists():
        return ""
    try:
        x, rate = sound(parts)
        keep = {"background": background(x[0], rate).astype("f4")}
        low = rate == 8000
        if low:
            x = signal.resample_poly(x, 2, 1, axis=1).astype("f4")
        how = lander.LOW_KHZ if low else {"sos": lander.SOS}
        silent, noise = lander.quiet(x, how["sos"])
        d = np.zeros((0, 10))
        if not silent:
            d, noise = lander.detect(x, **how)
            d = lander.usable(d)
        d = d.astype("f4")
        keep |= {"d": d, "noise": (10 * np.log10(noise + 1e-20)).astype("f4")}
        if not low:  # at 8 kHz the pulses inside a click cannot be told apart
            y = None
            for i, (*_, clicks) in enumerate(whales(d, array(recorder, name.split(".")[1]), len(noise))):
                if len(clicks) >= 60:
                    y = np.stack([signal.sosfiltfilt(length.SOS, h).astype("f4") for h in x]) if y is None else y
                    c = length.cepstra(y, clicks)
                    keep |= {f"clicks{i}": clicks.astype("f4"), f"pulses{i}": np.stack([c[0::2].mean(0), c[1::2].mean(0)]).astype("f2")}
        part = target.with_suffix(".part.npz")
        np.savez_compressed(part, **keep)
        os.replace(part, target)
        return ""
    except Exception as e:  # written down and tried again at the next start
        return f"{recorder} {name} {e!r}"


ARRAYS, MOVED = arrays(), list(csv.DictReader((HERE / "moved.csv").open()))

if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "files" and len(rest) == 1:
        files(rest[0])
    elif step == "run" and len(rest) >= 3:
        jobs = [(*j, rest[1]) for j in json.loads(pathlib.Path(rest[0]).read_text())["take"] if j[0] in ARRAYS]
        if rest[3:]:  # these recorders only, in this order
            jobs = sorted((j for j in jobs if j[0] in rest[3:]), key=lambda j: rest[3:].index(j[0]))
        for r in {j[0] for j in jobs}:
            (pathlib.Path(rest[1]) / r).mkdir(parents=True, exist_ok=True)
        jobs = [j for j in jobs if not (pathlib.Path(rest[1]) / j[0] / f"{j[1]}.npz").exists()]
        print(len(jobs), "recordings to go", flush=True)
        with multiprocessing.Pool(int(rest[2])) as pool:
            bad = 0
            for i, problem in enumerate(pool.imap_unordered(one, jobs, chunksize=2), 1):
                if problem:
                    bad += 1
                    print("PROBLEM", problem, flush=True)
                if i % 1000 == 0 or i == len(jobs):
                    print(i, "done,", bad, "problems", flush=True)
    else:
        sys.exit(__doc__)
