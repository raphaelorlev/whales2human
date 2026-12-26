#!/usr/bin/env python3
"""Does the fingerprint carry the place, or the voice of the whale? Calls made by hand, so that the answer is known.

    python3 plant.py KEEP phr_a_04 phr_b_13 > plant.txt

The first 6.6 ms of every click of one real call (the voice) are sent through the ground's answer of another real call (the place). Noise like that of the voice's own recording is laid over what follows. 100 times two made calls share the place and not the voice, 100 times the voice and not the place.
"""
import sys
import numpy as np
from scipy.signal import sosfiltfilt

import read as r

TRIES = 100
for d in sys.argv[2:]:
    z, X, _ = r.load(sys.argv[1], d); n = len(X); X = [x.astype(float) for x in X]; rng = np.random.default_rng(3); H = [r.answer(q) if len(q) >= 5 else None for q in X]; good = [i for i in range(n) if H[i] and r.alike(H[i][1], H[i][2], r.HALF)[0] >= .5]

    def size(q):
        """The ground's answer of a call in the size of its clicks, as a sound."""
        q = sosfiltfilt(r._sos, q, axis=1); W = np.fft.rfft(q * r._first, r.N, axis=1); Y = np.fft.rfft(q * r._later, r.N, axis=1); P = (np.abs(W) ** 2).mean(0); m = np.convolve(P, r._soft, "same"); G = np.zeros(r.N, complex); G[:r.N // 2 + 1] = 2 * (Y * np.conj(W)).mean(0) / (P + .1 * m + .01 * m.max()) * r.BAND; h = np.fft.ifft(G); h[:r.LO] = 0; h[r.HI:] = 0; return h.real

    def made(voice, place):
        v = sosfiltfilt(r._sos, X[voice], axis=1); tail = np.sqrt((v[:, 2700:3200] ** 2).mean(1)); v = v * r._first; g = sosfiltfilt(r._sos, rng.standard_normal(v.shape), axis=1); back = np.fft.irfft(np.fft.rfft(v, r.N, axis=1) * np.fft.rfft(size(X[place]), r.N), r.N, axis=1)[:, :r.LONG]; return r.answer(v + back + (1 - r._first) * g / g.std() * tail[:, None])

    place, voice, half = [], [], []
    for _ in range(TRIES): a, b, c, e = rng.choice(good, 4, replace=False); p, q, s = made(a, b), made(c, b), made(a, e); half.append(r.alike(p[1], p[2], r.HALF)[0]); place.append(r.alike(p[0], q[0], r.PAIR)[0]); voice.append(r.alike(p[0], s[0], r.PAIR)[0])
    f = lambda v: f"{np.median(v):.2f} in the middle, {np.percentile(v, 5):.2f} to {np.percentile(v, 95):.2f} in 90 of 100, .25 or more in {100 * np.mean(np.array(v) >= .25):.0f} of 100"
    print(f"{d}, {len(good)} calls to draw from\n   two halves of a made call: {f(half)}\n   one place, two voices:     {f(place)}\n   one voice, two places:     {f(voice)}")
