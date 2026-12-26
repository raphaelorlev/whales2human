#!/usr/bin/env python3
"""From the sound: what follows every click of a call at a recorder that hangs above the sea floor.

    python3 read.py cut KEEP phr_b_15 phr_b_16                          every click of every call of calls.csv, 3 ms before to 62 ms after its main pulse, 50,000 samples a second. KEEP is a folder outside the repository, 60 to 80 MB a recorder
    python3 read.py tables KEEP read.csv pairs.csv phr_b_15 phr_b_16    without the network: one line for every call, one for every two calls up to 60 s apart

Three things are read out of the clicks of a call.
FINGERPRINT, 7.2 to 40 ms after the click: what the ground gives back. A click C goes straight to the microphone, and by the ground a second time, so what follows is C passed through the ground's answer H. We solve for H: over the clicks of the call sum(later x C*) / sum(|C|^2) in each frequency, C being the first 6.6 ms. So the whale's own pulses, which are in both parts, drop out (plant.py tests that). A click is cut off 1 ms before the next one of its call begins.
SPACING, 1.9 to 5 ms: the time between the pulses of the click itself.
ROW, 1.6 to 5 ms: all pulses of the click.
For spacing and row the sound is cut off 6.4 ms after the click. So they cannot hear anything of the fingerprint.
"""
import argparse, csv, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.signal import butter, hilbert, sosfiltfilt

import sound as s

F, PRE, LONG = 50000, 150, 3250                              # samples a second; the main pulse stands at sample 150 of 3,250
LOOK = .001                                                  # s, the main pulse is the loudest place this near to the click of the list
FIRST, FROM, TO = 6.6, 7.2, 40.                              # ms: the click itself, and the ground's answer
EARLY = 6.4                                                  # ms: spacing and row are read from the sound before this time alone
N, SMOOTH, SOFT, LEAST = 8192, 201, .3, .03                  # points of the transform; the spectrum of the click is held up by .3 of its smooth course and .03 of its top
PAIR, HALF = 3, 1                                            # steps of .02 ms by which the fingerprints of two calls, or of two halves of a call, may be shifted against each other
NEAR, TWIN = 60., .1                                         # s: pairs up to 60 s apart; a call that starts less than .1 s after another is its echo in the list
FAR = 3600.                                                  # s, strangers are at least this far apart
HERE = pathlib.Path(__file__).resolve().parent


# ---------------------------------------------------------------- the clicks
def cut(job):
    """The clicks of one call, and which of its clicks they are. One is missing if the recording begins or ends beside it."""
    name, size, r = job; at = float(r["start"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3
    x, t0 = s.sound(name, size, max(0, at[0] - .3), at[-1] + .4); y = np.asarray(s._thin(np.ascontiguousarray(x, "f4"), s.THIN, s.Q)); t0 += (len(s.THIN) - 1) / 2 / s.FS
    if len(y) < LONG: return [], np.zeros((0, LONG), "f4")
    e = np.abs(hilbert(sosfiltfilt(butter(4, [3000, 22000], btype="band", fs=F, output="sos"), y))); h = int(LOOK * F); o, which = [], []
    for m, t in enumerate(at):
        p = int(round((t - t0) * F))
        if p - h - PRE < 0 or p + h + LONG - PRE > len(y): continue
        p += int(np.argmax(e[p - h:p + h + 1])) - h; o.append(y[p - PRE:p + LONG - PRE]); which.append(m)
    return which, np.array(o, "f4").reshape(-1, LONG)


def fetch(keep, deployments, procs):
    calls = list(csv.DictReader(open(HERE / "calls.csv")))
    for d in deployments:
        t = time.time(); C = sorted((r for r in calls if r["deployment"] == d), key=lambda r: float(r["clock"])); names = {s.stamp(n): (n, b) for n, b, _ in s.recordings(d)}
        with get_context("fork").Pool(procs) as pool: W, X = zip(*pool.imap(cut, [(*names[r["file"]], r) for r in C], 2))
        np.savez(keep / f"{d}.npz", x=np.concatenate(X), click=np.concatenate(W).astype(int), call=np.repeat(np.arange(len(C)), [len(x) for x in X]), **{("recording" if k == "file" else k): np.array([r[k] for r in C]) for k in C[0]}); print(f"{d}: {len(C)} calls, {sum(map(len, X))} clicks, {sum(len(x) < 3 for x in X)} calls with fewer than 3, {time.time() - t:.0f} s", flush=True)


def load(keep, d):
    """The table of the calls and the clicks of each, every click cut off 1 ms before the next one of its call begins."""
    z = np.load(pathlib.Path(keep) / f"{d}.npz"); x, which = z["x"], z["click"]; gaps = [[float(g) for g in v.split()] for v in z["gaps"]]; k = np.searchsorted(z["call"], np.arange(len(gaps) + 1))
    for c, g in enumerate(gaps):
        for m in range(k[c], k[c + 1]):
            e = PRE + int((g[which[m]] - 1) * F / 1e3) if which[m] < len(g) else LONG
            if e < LONG: x[m, e:] = 0; x[m, e - 25:e] *= np.hanning(50)[25:]
    return z, [x[i:j] for i, j in zip(k[:-1], k[1:])], np.array([sum(g) for g in gaps]) / 1e3


# ---------------------------------------------------------------- the ground's answer
_f = np.fft.rfftfreq(N, 1 / F); BAND = 1 / (1 + (3500 / np.maximum(_f, 1)) ** 8) / (1 + (_f / 18000) ** 12)
_first = np.zeros(LONG); _a, _b = PRE - 40, PRE + int(FIRST * F / 1e3); _first[_a:_b] = 1; _first[_a:_a + 20] = np.hanning(40)[:20]; _first[_b - 30:_b] = np.hanning(60)[30:]
_later = (1 - _first) * (np.arange(LONG) >= _b - 30); _soft = np.hanning(SMOOTH) / np.hanning(SMOOTH).sum(); LO, HI = int(FROM * F / 1e3), int(TO * F / 1e3)


def answer(x):
    """The ground's answer 7.2 to 40 ms after the click, complex: from all clicks, from the odd ones, from the even ones."""
    W = np.fft.rfft(x * _first, N, axis=1); Y = np.fft.rfft(x * _later, N, axis=1); G, P = Y * np.conj(W), np.abs(W) ** 2; m = np.convolve(P.mean(0), _soft, "same"); hold = SOFT * m + LEAST * m.max(); o = []
    for q in (slice(None), slice(0, None, 2), slice(1, None, 2)):
        H = np.zeros(N, complex)
        if len(x[q]): H[:N // 2 + 1] = 2 * G[q].mean(0) / (P[q].mean(0) + hold) * BAND
        h = np.fft.ifft(H)[LO:HI]; o.append(h / max(np.sqrt((np.abs(h) ** 2).sum()), 1e-30))
    return o


def alike(a, b, reach):
    """Likeness of two answers, -1 to 1, at the best shift up to reach steps, and that shift in ms."""
    n = len(a); x = a[reach:n - reach]; ex = (np.abs(x) ** 2).sum(); best = -2., 0
    for k in range(-reach, reach + 1): y = b[reach + k:n - reach + k]; best = max(best, ((np.conj(x) @ y).real / max(np.sqrt(ex * (np.abs(y) ** 2).sum()), 1e-30), k))
    return best[0], best[1] * 1e3 / F


# ---------------------------------------------------------------- the click itself
_sos = butter(4, [3000, 20000], btype="band", fs=F, output="sos"); M = 4096; _g = np.fft.rfftfreq(M, 1 / F); _band = 1 / (1 + (3000 / np.maximum(_g, 1)) ** 8) / (1 + (_g / 19000) ** 12)
_main = np.zeros(LONG); _main[PRE - 25:PRE + 60] = 1; _main[PRE - 25:PRE - 10] = np.hanning(30)[:15]; _main[PRE + 45:PRE + 60] = np.hanning(30)[15:]; _e = PRE + int(EARLY * F / 1e3); _early = np.zeros(LONG); _early[:_e] = 1; _early[_e - 20:_e] = np.hanning(40)[20:]


def follow(x):
    """Signed likeness of what follows with the main pulse, 1 ms before it to 15 ms after, steps of .02 ms. The spectrum is flattened. From the sound cut off at 6.4 ms: all clicks, the odd, the even. Last, from the whole sound: all clicks."""
    x = sosfiltfilt(_sos, x.astype(float), axis=1); o = []
    for y in (x * _early, x):
        W = np.fft.rfft(y * _main, M, axis=1); Y = np.fft.rfft(y, M, axis=1); P = (np.abs(W) ** 2).mean(0); C = np.fft.irfft(Y * np.conj(W) / (P + .02 * P.max()) * _band, M, axis=1); C = np.roll(C, 50, axis=1)[:, :800]; C /= np.maximum(C[:, 47:54].max(1, keepdims=True), 1e-9); o.append(C)
    e = o[0]; return [e.mean(0), e[::2].mean(0), e[1::2].mean(0), o[1].mean(0)]


def humps(c, end, course=101):
    """How far the curve stands above its own course, in units of the usual scatter between 1.2 ms and the end."""
    L = np.log(gaussian_filter1d(np.abs(hilbert(c)), 2.5) + 1e-4)[:end]; H = L - median_filter(L, size=course, mode="nearest"); return H / max(1.48 * np.median(np.abs(H[110:])), 1e-9)


def spacing(c, end=330, course=101):
    """The spacing of the pulses: the lag from 1.9 to 5 ms with the highest hump, in ms, and the height of the hump."""
    H = humps(c, end, course)[145:301]; j = int(np.argmax(H)); return (95 + j) * 1e3 / F, H[j]


def twice(c, T):
    """The hump at twice the spacing, up to .06 ms beside it, in the whole sound. Pulses of a head repeat, an echo does not."""
    k = 50 + int(round(2 * T * F / 1e3)); return humps(c, 750)[k - 3:k + 4].max()


def row(a, b):
    """Likeness of two rows of pulses, 1.6 to 5 ms, the best of shifts up to .04 ms."""
    x = a[130:300]; return max(float(x @ b[130 + k:300 + k]) / max(np.sqrt((x @ x) * (b[130 + k:300 + k] @ b[130 + k:300 + k])), 1e-9) for k in range(-2, 3))


# ---------------------------------------------------------------- the tables
def tables(keep, one, two, deployments):
    A = open(one, "w", newline=""); B = open(two, "w", newline=""); a, b = csv.writer(A, lineterminator="\n"), csv.writer(B, lineterminator="\n")
    a.writerow("deployment recording start clock clicks level encounter twin steady stranger spacing hump hump_at_twice spacing_odd spacing_even row_steady".split()); b.writerow("deployment first second encounter clock apart pause next alike shift row spacing_first spacing_second".split())
    for d in deployments:
        z, X, lasts = load(keep, d); t = z["clock"].astype(float); n = len(t); end = t + lasts; good = np.array([len(x) >= 3 for x in X]); enc = np.cumsum(np.r_[0, np.diff(t) > 1200])
        twin = np.zeros(n, bool)
        for i in range(1, n): twin[i] = t[i] - t[np.flatnonzero(~twin[:i])[-1]] < TWIN
        H = [answer(x) if g else None for x, g in zip(X, good)]; C = [follow(x) if g else None for x, g in zip(X, good)]; T = [[spacing(c) for c in q[:3]] if g else None for q, g in zip(C, good)]; rng = np.random.default_rng(1)
        for i in range(n):
            if not good[i]: a.writerow([d, z["recording"][i], z["start"][i], f"{t[i]:.3f}", len(X[i]), z["level"][i], enc[i], int(twin[i])] + [""] * 8); continue
            w = np.flatnonzero(good & (np.abs(t - t[i]) >= FAR)); f = f"{alike(H[i][0], H[rng.choice(w)][0], PAIR)[0]:.3f}" if len(w) else ""; (p, u), (o, _), (e, _) = T[i]
            a.writerow([d, z["recording"][i], z["start"][i], f"{t[i]:.3f}", len(X[i]), z["level"][i], enc[i], int(twin[i]), f"{alike(H[i][1], H[i][2], HALF)[0]:.3f}", f, f"{p:.2f}", f"{u:.1f}", f"{twice(C[i][3], p):.1f}", f"{o:.2f}", f"{e:.2f}", f"{row(C[i][1], C[i][2]):.3f}"])
        q = np.flatnonzero(~twin)
        for m, i in enumerate(q):
            for j in q[m + 1:]:
                if t[j] - t[i] > NEAR: break
                if t[j] < end[i] or not (good[i] and good[j]): continue
                l, sh = alike(H[i][0], H[j][0], PAIR); b.writerow([d, i, j, enc[i], f"{t[i]:.3f}", f"{t[j] - t[i]:.3f}", f"{t[j] - end[i]:.3f}", int(j == q[m + 1]), f"{l:.3f}", f"{sh:.2f}", f"{row(C[i][0], C[j][0]):.3f}", f"{T[i][0][0]:.2f}", f"{T[j][0][0]:.2f}"])
        print(f"{d}: {n} calls, {twin.sum()} of them echoes in the list", flush=True)
    A.close(); B.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("what", choices=("cut", "tables")); p.add_argument("keep", type=pathlib.Path); p.add_argument("rest", nargs="+"); p.add_argument("--procs", type=int, default=4); g = p.parse_args()
    if g.what == "cut": g.keep.mkdir(parents=True, exist_ok=True); fetch(g.keep, g.rest, g.procs)
    else: tables(g.keep, g.rest[0], g.rest[1], g.rest[2:])
