#!/usr/bin/env python3
"""The same clicks read a second time by other means, for the same counts.

    python3 second.py KEEP second-read.csv second-pairs.csv phr_b_15 phr_b_16 [--cepstrum]
    python3 judge.py second-read.csv second-pairs.csv > second.txt

FINGERPRINT: no division of spectra. Every click is whitened by a filter that predicts each sample from the 40 before it, learned on the click itself. Then its first 6.6 ms slide over what follows, sample by sample, and of all clicks of the call the middle value counts, not the mean. The curve is real, not complex.
ROW, 1.6 to 5 ms: the first 1.2 ms of the whitened click slide over what follows, the mean of the clicks.
SPACING, 1.9 to 5 ms: the highest hump of that curve, here the middle value of the clicks. With --cepstrum by a third way, the spectrum of the log spectrum, in the mean over the clicks.
For spacing and row the sound is cut off 6.4 ms after the click. Only the peak at twice the spacing is looked for in the first 11 ms.
"""
import csv, pathlib, sys
import numpy as np
from scipy.linalg import solve_toeplitz
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.signal import butter, fftconvolve, hilbert, lfilter, sosfiltfilt

F, PRE = 50000, 150; SOS = butter(4, [3000, 19000], btype="band", fs=F, output="sos"); LO, HI = 360, 2000; ORDER = 40; EARLY = np.zeros(3250); EARLY[:PRE + 320] = 1; EARLY[PRE + 300:PRE + 320] = np.hanning(40)[20:]


def whiten(x):
    """Each click through the filter that leaves of it what cannot be foretold from the 40 samples before."""
    o = np.empty_like(x)
    for n, y in enumerate(x): c = y[PRE - 40:PRE + 330]; r = np.correlate(c, c, "full")[len(c) - 1:len(c) + ORDER]; r[0] *= 1.01; a = solve_toeplitz(r[:-1], r[1:]); o[n] = lfilter(np.r_[1, -a], 1, y)
    return sosfiltfilt(SOS, o, axis=1)


def slide(w, a, b, lo, hi):
    """Sample by sample the likeness of the piece from a to b with what follows it lo to hi samples later."""
    p = w[:, PRE + a:PRE + b]; c = np.array([fftconvolve(y[PRE + a + lo:PRE + b + hi - 1], q[::-1], "valid") for y, q in zip(w, p)]); return c / np.maximum((p ** 2).sum(1), 1e-30)[:, None]


def humps(c): c = c - median_filter(c, 101, mode="nearest"); return c / max(1.48 * np.median(np.abs(c)), 1e-9)


def cepstrum(x, long):
    """Peaks from 1.2 ms on in steps of .02 ms, in units of the usual scatter, out of the first long samples after the click."""
    w = np.ones(long + 40); w[:20] = np.hanning(40)[:20]; w[-20:] = np.hanning(40)[20:]; L = np.log(np.abs(np.fft.rfft(x[:, PRE - 40:PRE + long] * w, 4096, axis=1)) ** 2 + 1e-12); L = L[:, int(3000 / F * 4096):int(19000 / F * 4096)]; L = (L - L.mean(1, keepdims=True)) * np.hanning(L.shape[1]); q = np.abs(np.fft.rfft(L, 16384, axis=1)).mean(0)
    return humps(np.log(np.interp(np.arange(1.2, long / F * 1e3 - .4, .02), np.arange(len(q)) * 4096 / 16384 / F * 1e3, q)))


def envelope(R): return humps(np.log(uniform_filter1d(np.abs(hilbert(np.median(R, 0))), 5) + 1e-4))


def spacing(c): j = int(np.argmax(c[35:191])); return 1.9 + .02 * j, c[35 + j]
def twice(c, T): k = int(round((2 * T - 1.2) / .02)); return c[min(k - 3, len(c) - 4):k + 4].max()


def like(a, b, reach):
    x = a[reach:len(a) - reach]; v = [np.corrcoef(x, b[reach + k:len(b) - reach + k])[0, 1] for k in range(-reach, reach + 1)]; k = int(np.nanargmax(v)) if np.isfinite(v).any() else reach; return (v[k] if np.isfinite(v[k]) else 0.), (k - reach) * 1e3 / F


def before_the_next(z):
    """1 up to a millisecond before the next click of the call begins, then 0."""
    o = np.ones((len(z["call"]), 3250), "f4")
    for m, (c, k) in enumerate(zip(z["call"], z["click"])):
        g = z["gaps"][c].split()
        if k < len(g): o[m, max(0, PRE + int((float(g[k]) - 1) * F / 1e3)):] = 0
    return o


def main(keep, one, two, deployments, third=False):
    A, B = (csv.writer(open(p, "w", newline=""), lineterminator="\n") for p in (one, two)); A.writerow("deployment recording start clock clicks level encounter twin steady stranger spacing hump hump_at_twice spacing_odd spacing_even row_steady".split()); B.writerow("deployment first second encounter clock apart pause next alike shift row spacing_first spacing_second".split())
    for d in deployments:
        z = np.load(pathlib.Path(keep) / f"{d}.npz"); x, call, t = z["x"].astype(float), z["call"], z["clock"].astype(float); n = len(t); end = t + np.array([sum(map(float, g.split())) for g in z["gaps"]]) / 1e3; X = sosfiltfilt(SOS, x, axis=1) * before_the_next(z); W = whiten(X); Q = X * EARLY; U = whiten(Q); clicks = [np.flatnonzero(call == c) for c in range(n)]; enc, twin, last = np.zeros(n, int), np.zeros(n, int), 0
        for i in range(1, n): enc[i] = enc[i - 1] + (t[i] - t[i - 1] > 1200); twin[i] = t[i] - t[last] < .1; last = last if twin[i] else i
        S, R, L = slide(W, -40, 330, LO, HI), slide(U, -25, 60, 60, 276), slide(W, -25, 60, 60, 511); mid = lambda M, k: np.median(M[k], 0) if len(k) else np.zeros(M.shape[1]); H = [[mid(S, k[q]) for q in (slice(None), slice(0, None, 2), slice(1, None, 2))] for k in clicks]; V = [[R[k[q]].mean(0)[20:191] if len(k[q]) else np.zeros(171) for q in (slice(None), slice(0, None, 2), slice(1, None, 2))] for k in clicks]; T = [[spacing(cepstrum(Q[k[q]], 320) if third else envelope(R[k[q]])) for q in (slice(None), slice(0, None, 2), slice(1, None, 2))] if len(k) > 2 else None for k in clicks]; rng = np.random.default_rng(2)
        for i, k in enumerate(clicks):
            line = [d, z["recording"][i], z["start"][i], f"{t[i]:.3f}", len(k), z["level"][i], enc[i], twin[i]]
            if len(k) < 3: A.writerow(line + [""] * 8); continue
            w = [j for j in np.flatnonzero(np.abs(t - t[i]) >= 3600) if len(clicks[j]) > 2]; (p, u), (o, _), (e, _) = T[i]; A.writerow(line + [f"{like(H[i][1], H[i][2], 1)[0]:.3f}", f"{like(H[i][0], H[rng.choice(w)][0], 3)[0]:.3f}" if w else "", f"{p:.2f}", f"{u:.1f}", f"{twice(cepstrum(X[k], 550) if third else envelope(L[k]), p):.1f}", f"{o:.2f}", f"{e:.2f}", f"{like(V[i][1], V[i][2], 2)[0]:.3f}"])
        q = [i for i in range(n) if not twin[i]]
        for m, i in enumerate(q):
            for j in q[m + 1:]:
                if t[j] - t[i] > 60: break
                if t[j] < end[i] or T[i] is None or T[j] is None: continue
                l, sh = like(H[i][0], H[j][0], 3); B.writerow([d, i, j, enc[i], f"{t[i]:.3f}", f"{t[j] - t[i]:.3f}", f"{t[j] - end[i]:.3f}", int(j == q[m + 1]), f"{l:.3f}", f"{sh:.2f}", f"{like(V[i][0], V[j][0], 2)[0]:.3f}", f"{T[i][0][0]:.2f}", f"{T[j][0][0]:.2f}"])
        print(d, n, "calls")


if __name__ == "__main__": g = [a for a in sys.argv[1:] if a != "--cepstrum"]; main(*g[:3], g[3:], "--cepstrum" in sys.argv)
