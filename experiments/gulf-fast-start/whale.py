#!/usr/bin/env python3
"""Calls of sperm whales at a deep recorder, and whether the caller's own echo off the sea surface can be heard.

For the 197 kHz Rockhopper recordings of BOEM, Cornell and WHOI (doi 10.25921/5zsb-7z22) in the public NOAA bucket.
Any part of an hourly file is fetched by byte range. plan.md gives every rule in words.
"""
import datetime, http.client, io, json, time, urllib.parse, urllib.request, warnings
import numpy as np, soundfile as sf
from numba import njit
from scipy.signal import butter, firwin

warnings.simplefilter("ignore")
PREFIX = "boem/audio/boem_ngomexpam/rockhopper/"
BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/" + PREFIX
FS, Q = 197368, 4                 # samples a second, thinned by 4
F4 = FS / Q
BIN = 12                          # thinned samples in one step of the level, .2432 ms
FB = F4 / BIN
THIN = firwin(56, 20500, fs=FS, window=("kaiser", 6.)).astype("f4")
HIGH = butter(4, 2500, btype="high", fs=F4, output="sos").astype("f4")
# clicks
CLICK_DB, NEAR = 18., int(.004 * F4)
PRE, LONG = 48, 444               # shape: from 1 ms before the peak, 9 ms in all
BANDS = (3e3, 6e3, 10e3, 16e3, 25e3, 40e3, 60e3)
# calls
LIKE, REACH, STEP_DB, ALONE = .65, .60, 9., .60
COLOUR = -7.
FAST, SLOWEST = 500., 850.
EVEN = .13
# echo
WIDE = 8                          # steps, 1.95 ms
FIRST = 21.                       # ms, earliest separate echo
SHARE = .30
SAME = .75                         # ms, delays of a loud echo agree to this either way


# ---------------------------------------------------------------- the archive
LINE, HEAD = {}, {}
CRC = []
for a in range(256):
    c = a
    for _ in range(8): c = (c << 1 ^ 7) & 255 if c & 128 else c << 1
    CRC.append(c)


def fetch(name, a, b):
    """Bytes a to b of a recording."""
    u = urllib.parse.urlsplit(BUCKET + name); p = urllib.request.getproxies().get("https")
    for k in range(8):
        try:
            if "c" not in LINE:
                if p: q = urllib.parse.urlsplit(p); LINE["c"] = http.client.HTTPSConnection(q.hostname, q.port, timeout=120); LINE["c"].set_tunnel(u.hostname, 443)
                else: LINE["c"] = http.client.HTTPSConnection(u.hostname, timeout=120)
            LINE["c"].request("GET", u.path, headers={"Range": f"bytes={a}-{b - 1}"}); r = LINE["c"].getresponse(); d = r.read()
            if r.status not in (200, 206) or len(d) != b - a: raise OSError(f"HTTP {r.status}, {len(d)} of {b - a} bytes")
            return d
        except Exception as e:
            err = e; LINE.pop("c", None); time.sleep(.5 + 2 * k)
    raise err


def head(name):
    """Start of the first frame, the four bytes that open every frame, the stream information, samples in a frame."""
    if name not in HEAD:
        b = fetch(name, 0, 20000); p = 4
        while True:
            t = b[p]; n = int.from_bytes(b[p + 1:p + 4], "big")
            if t & 127 == 0: info = b[p + 4:p + 4 + n]
            p += 4 + n
            if t >> 7: break
        HEAD.clear(); HEAD[name] = p, b[p:p + 4], info, int.from_bytes(info[:2], "big")
    return HEAD[name]


def frames(b, name):
    """(place, number) of the frames that start in these bytes. The check sum in the head of a frame decides."""
    _, mark, info, _ = head(name); o = []; i = b.find(mark)
    while 0 <= i < len(b) - 12:
        c = b[i + 4]; n = 1 if c < 0x80 else 2 if c >> 5 == 6 else 3 if c >> 4 == 14 else 4 if c >> 3 == 30 else 0
        if n:
            v = c if n == 1 else c & (0xff >> (n + 1))
            for k in range(1, n): v = v << 6 | b[i + 4 + k] & 63
            s = 0
            for x in b[i:i + 4 + n]: s = CRC[s ^ x]
            if s == b[i + 4 + n]: o.append((i, v))
        i = b.find(mark, i + 2)
    return [x for x in o if sum(abs(x[1] - y[1]) <= len(b) // 1000 + 2 for y in o) > len(o) / 2]


def decode(b, name, first):
    """The whole frames in these bytes: samples, time of the first one."""
    p0, _, info, block = head(name); a = [(p0, 0)] if first else frames(b[:200000], name); q = max(0, len(b) - 200000); z = frames(b[q:], name)
    if not a or not z or z[-1][1] <= a[0][1]: return np.zeros(0, "f4"), 0.
    (o, v), (p, u) = a[0], z[-1]; n = (u - v) * block; i = bytearray(info); i[13] = i[13] & 0xF0 | n >> 32; i[14:18] = (n & 0xFFFFFFFF).to_bytes(4, "big"); i[18:34] = bytes(16)
    with sf.SoundFile(io.BytesIO(b"fLaC\x80" + len(i).to_bytes(3, "big") + bytes(i) + b[o:q + p])) as f: return f.read(n, dtype="float32"), v * block / FS


def length(name):
    return (int.from_bytes(head(name)[2][13:18], "big") & ((1 << 36) - 1)) / FS or 3600.


def place(name, size, t):
    """Byte of a frame that starts at most half a second before time t."""
    p0, _, _, block = head(name); lo, hi = (p0, 0.), (size, length(name))
    if t <= .5: return p0
    for _ in range(14):
        g = int(min(max(lo[0] + (hi[0] - lo[0]) * (t - .25 - lo[1]) / (hi[1] - lo[1]), lo[0]), max(lo[0], hi[0] - 9000))); f = frames(fetch(name, g, min(size, g + 30000)), name)
        if not f: break
        at, u = g + f[0][0], f[0][1] * block / FS
        if t - .5 <= u <= t: return at
        if u < t: lo = at, u
        else: hi = at, u
    return lo[0]


def sound(name, size, a, b):
    """Sound from second a to second b, a little more on both sides: samples, time of the first one."""
    A = place(name, size, a); first = A <= head(name)[0]; A = 0 if first else A; B = size if b >= length(name) - 1 else min(size, place(name, size, b + .6) + 30000)
    return decode(fetch(name, A, B), name, first)


# ---------------------------------------------------------------- clicks
@njit(fastmath=True, cache=True)
def _thin(x, h, q):
    m = len(h); half = m // 2; n = (len(x) - m) // q + 1; y = np.empty(n, np.float32)
    for i in range(n):
        s = np.float32(0.); a = i * q
        for k in range(half): s += h[k] * (x[a + k] + x[a + m - 1 - k])
        y[i] = s
    return y


@njit(fastmath=True, cache=True)
def _high(y, sos):
    z = np.zeros((len(sos), 2), np.float32)
    for i in range(len(y)):
        v = y[i]
        for k in range(len(sos)):
            o = sos[k, 0] * v + z[k, 0]; z[k, 0] = sos[k, 1] * v - sos[k, 4] * o + z[k, 1]; z[k, 1] = sos[k, 2] * v - sos[k, 5] * o; v = o
        y[i] = v


@njit(fastmath=True, cache=True)
def _energy(y, w):
    # After very loud sounds an error of rounding stays in this sum of 32 bits (found by @GusevV1987 in #2975). The published tables come from it, so it stays as it is.
    # For new work run your program through ../gulf-mended/mended.py, which has the same sum in 64 bits.
    n = len(y); e = np.empty(n, np.float32); s = np.float32(0.); f = np.float32(1. / w)
    for i in range(n + w // 2):
        if i < n: s += y[i] * y[i]
        if i >= w: s -= y[i - w] * y[i - w]
        if i >= w // 2: e[i - w // 2] = max(s * f, np.float32(1e-20))
    return e


@njit(cache=True)
def _tops(e, noise, b, ratio, w):
    p = []; r = []; i = w
    while i < len(e) - w:
        k = min(i // b, len(noise) - 1)
        if e[i] < ratio * noise[k]: i += 1; continue
        ok = True
        for j in range(i + w, i - w - 1, -1):
            if e[j] > e[i] or (e[j] == e[i] and j < i): ok = False; break
        if ok: p.append(i); r.append(e[i] / noise[k]); i += w
        else: i += 1
    return np.array(p, np.int64), np.array(r, np.float32)


def clicks(x):
    """L level in quarter dB over the noise, one step every .2432 ms; t, s time and level of the clicks; w their shapes; k their energy in six bands."""
    n = len(x) // (Q * BIN) * BIN; y = _thin(np.concatenate([np.zeros(28, "f4"), x, np.zeros(28, "f4")]), THIN, Q); _high(y, HIGH); e = _energy(y, 10); b = e[:n].reshape(-1, BIN).max(1)
    hop = 1028; m = len(b) // hop + 1; md = np.array([np.median(b[max(0, k * hop - 4 * hop):k * hop + 4 * hop:7]) for k in range(m)]); noise = np.interp(np.arange(len(b)), np.arange(m) * hop, md).astype("f4")
    p, r = _tops(e, noise, BIN, np.float32(10 ** (CLICK_DB / 10)), NEAR); k = (p > PRE) & (p < len(y) - LONG); p, r = p[k], r[k]
    w = y[p[:, None] + np.arange(-PRE, LONG - PRE)] if len(p) else np.zeros((0, LONG), "f4"); w = np.round(127 * w / np.abs(w).max(1, keepdims=True)).astype("i1") if len(p) else w.astype("i1")
    q = np.clip(p * Q - 128, 0, max(0, len(x) - 512)); f = np.fft.rfftfreq(512, 1 / FS); z = np.abs(np.fft.rfft(x[q[:, None] + np.arange(512)] * np.hanning(512).astype("f4"), axis=1)) ** 2 if len(p) else np.zeros((0, 257))
    return dict(L=np.clip(np.round(40 * np.log10(np.maximum(b / noise, 1.))), 0, 255).astype("u1"), t=p / F4, s=10 * np.log10(np.maximum(r, 1.)), w=w, k=np.stack([10 * np.log10(np.maximum(z[:, (f >= a) & (f < c)].sum(1), 1e-20)) for a, c in zip(BANDS, BANDS[1:])], 1).astype("f4"))


# ---------------------------------------------------------------- calls
@njit(fastmath=True, cache=True)
def _pulses(w):
    """Up to two other pulses of a click, at least .55 as high as the main one: distance from it in samples."""
    P = np.zeros((len(w), 2), np.int64)
    for i in range(len(w)):
        for q in range(2):
            v = np.float32(0.); b = 0
            for k in range(10, 400):
                if abs(k - 48) < 30 or (q == 1 and abs(k - 48 - P[i, 0]) < 30): continue
                if abs(w[i, k]) > v: v = abs(w[i, k]); b = k - 48
            if v >= .55 * 127: P[i, q] = b
            else: break
    return P


@njit(fastmath=True, cache=True)
def _at(w, i, j, d):
    s = np.float32(0.); p = np.float32(0.); q = np.float32(0.)
    for k in range(max(10, 10 - d), min(400, 400 - d)): u = w[i, k]; v = w[j, k + d]; s += u * v; p += u * u; q += v * v
    return s / np.sqrt(p * q + np.float32(1e-9))


@njit(fastmath=True, cache=True)
def like(w, P, i, j):
    """Likeness of two clicks, 0 to 1, and the shift that gives it: peak on peak, or the peak of one on another pulse of the other."""
    c = np.float32(-1.); d = 0
    for x in range(-6, 7):
        v = _at(w, i, j, x)
        if v > c: c = v; d = x
    if c < .72:
        for x in (P[j, 0], P[j, 1], -P[i, 0], -P[i, 1]):
            if x == 0: continue
            for y in range(x - 3, x + 4):
                v = _at(w, i, j, y)
                if v > c + .08: c = v; d = y
    return c, d


@njit(cache=True)
def _next(t, s, w, P):
    """For every click the next one of its shape: within .6 s, 9 dB; a clearly better one up to 40 ms later wins."""
    n = len(t); nxt = np.full(n, -1); cn = np.zeros(n); dn = np.zeros(n, np.int64)
    for i in range(n):
        j = i + 1
        while j < n and t[j] - t[i] <= REACH:
            if t[j] - t[i] > .012 and abs(s[j] - s[i]) <= STEP_DB:
                c, d = like(w, P, i, j)
                if c >= LIKE and (nxt[i] < 0 or (t[j] - t[nxt[i]] < .04 and c > cn[i] + .1)): nxt[i] = j; cn[i] = c; dn[i] = d
            j += 1
    prv = np.full(n, -1)
    for i in range(n):
        j = nxt[i]
        if j >= 0 and (prv[j] < 0 or cn[prv[j]] < cn[i]): prv[j] = i
    return nxt, prv, dn


def groups(z, least=4, most=20):
    """Rows of clicks of one shape that stand alone: no other click of that shape within .6 s before or after."""
    t, s, w = z["t"], z["s"].astype("f8"), z["w"].astype("f4"); P = _pulses(w); nxt, prv, dn = _next(t, s, w, P); R = []
    for i in range(len(t)):
        if prv[i] >= 0 or nxt[i] < 0: continue
        c, d = [i], [0]
        while nxt[c[-1]] >= 0 and prv[nxt[c[-1]]] == c[-1]: d.append(d[-1] + dn[c[-1]]); c.append(nxt[c[-1]])
        if not least <= len(c) <= most: continue
        c = np.array(c); T = t[c] + np.array(d) / F4; g = 1e3 * np.diff(T); m = float(np.median(s[c]))
        if not 40 <= np.median(g) <= 300: continue
        a, b = np.searchsorted(t, (T[0] - ALONE, T[-1] + ALONE)); other = [j for j in range(a, b) if (j < c[0] or j > c[-1]) and abs(s[j] - m) <= STEP_DB]
        if any(max(like(w, P, q, j)[0] for q in (c[0], c[len(c) // 2], c[-1])) >= LIKE for j in other): continue
        k = z["k"][c]; jump = np.sort(np.abs(np.diff(np.log(g))))[:-1]
        R.append(dict(i=c, T=T, g=g, s=m, colour=float(np.median(np.maximum(k[:, 4], k[:, 5]) - np.maximum(k[:, 1], k[:, 2]))), jump=float(jump.max()) if len(jump) else 9.))
    return R


def even(g):
    """Evenly spaced, a missed click or two allowed."""
    q = np.log(g / np.median(g)); return bool(np.all((np.abs(q) < EVEN) | (np.abs(q - np.log(2)) < EVEN) | (np.abs(q - np.log(3)) < EVEN)))


def hint(r):
    """A group that may be a call: enough to read on around it."""
    g, m = r["g"], np.median(r["g"]); return bool(r["s"] >= 21 and r["colour"] <= COLOUR and g.min() >= 30 and r["jump"] < .75 and m < 200 and g[:4].sum() <= (SLOWEST if len(g) > 3 else 640) and not (m >= 140 and even(g)))


def kind(r):
    """fast, slower or nothing."""
    g = r["g"]; f = g[:4].sum()
    if not 4 <= len(g) <= 8 or r["s"] < 24 or r["colour"] > COLOUR or g.min() < 30 or g.max() > 500 or r["jump"] >= .75: return ""
    return "fast" if f < FAST else "slower" if f < SLOWEST and not (np.median(g) >= 150 and even(g)) else ""


# ---------------------------------------------------------------- the caller's own echo
@njit(cache=True, fastmath=True)
def _rows(L, at, n, mt, ms, cs, sign):
    """Energy n steps after (sign 1) or before (-1) each click, 2 ms wide, in dB; nothing where another click lies."""
    R = np.empty((len(at), n))
    for q in range(len(at)):
        w = np.empty(n + WIDE)
        for x in range(n + WIDE): k = at[q] + sign * x; w[x] = 10. ** (L[k] / 40.) if 0 <= k < len(L) else np.nan
        for m in range(len(mt)):
            d = (mt[m] - at[q]) * sign
            if abs(d) <= 18: continue
            tail = 123 if ms[m] >= cs - 6. else 62           # 30 ms after a click about as loud, 15 ms after a fainter one
            a, b = (d - 8, d + tail) if sign > 0 else (d - tail, d + 8)
            for x in range(max(0, a), min(n + WIDE, b + 1)): w[x] = np.nan
        for x in range(n):
            s = 0.; c = 0
            for y in range(x, x + WIDE):
                if w[y] == w[y]: s += w[y]; c += 1
            R[q, x] = 10. * np.log10(s / c) - cs if c >= 6 else np.nan
    return R


@njit(cache=True)
def _bump(m, a, b):
    """The highest rise over the median of 5 to 40 ms on either side, among points that are the highest within 3.9 ms either way."""
    top = -9.; at = -1; v = np.empty(400)
    for i in range(a, min(b, len(m))):
        if not m[i] == m[i]: continue
        ok = True
        for x in range(max(57, i - 16), min(len(m), i + 17)):
            if m[x] > m[i]: ok = False; break
        if not ok: continue
        c = 0
        for x in range(max(57, i - 164), max(57, i - 20)):
            if m[x] == m[x]: v[c] = m[x]; c += 1
        for x in range(min(len(m), i + 20), min(len(m), i + 164)):
            if m[x] == m[x]: v[c] = m[x]; c += 1
        if c >= 60:
            h = m[i] - np.median(v[:c])
            if h > top: top = h; at = i
    return at, top


def stack(z, T, s, back=False, reach=.95):
    """Level at each delay after (or before) the clicks of a call, relative to them: the 30% point over the clicks."""
    at = np.array([max(0, i - 3) + int(np.argmax(z["L"][max(0, i - 3):i + 4])) for i in np.round(np.asarray(T) * FB).astype(int)]); k = (z["t"] > T[0] - reach - .1) & (z["t"] < T[-1] + reach + .1) & (z["s"] >= s - 9)
    R = _rows(z["L"], at, int(reach * FB), np.round(z["t"][k] * FB).astype(np.int64), z["s"][k].astype("f8"), float(s), -1 if back else 1); n = np.isfinite(R).sum(0); q = np.maximum(1, np.ceil(SHARE * n - 1e-9)).astype(int)
    m = np.take_along_axis(np.sort(R, 0), (q - 1)[None], 0)[0]; m[n < max(3, np.ceil(.6 * len(T)))] = np.nan; return m


def echo(z, T, s, last):
    """Delay, rise and level of the best echo from FIRST to last ms, the loudest stranger at the same delays before the clicks, share of delays that can be read, the same later on."""
    a, b, e = int(FIRST / 1e3 * FB), int(last / 1e3 * FB), int(.9 * FB); o = {}; m, w = stack(z, T, s), stack(z, T, s, True)
    for name, y, p, q in (("", m, a, b), ("late_", m, b, e), ("back_", w, a, b)):
        i, h = _bump(y, p, q); o[name + "ms"] = round((i + WIDE / 2) / FB * 1e3, 1) if i >= 0 else None; o[name + "rise"] = round(float(h), 2); o[name + "db"] = round(float(y[i]), 2) if i >= 0 else None
    top = lambda y, p, q: round(float(np.nanmax(y[p:q])), 2) if np.isfinite(y[p:q]).any() else None
    o.update(clutter=top(w, a, b), top=top(m, a, b), late_clutter=top(w, b, e), open=round(float(np.isfinite(m[a:b]).mean()), 2)); return o


def loud(z, T, s, last, own):
    """An echo about as loud as the click is a click itself. How many clicks of the call are followed by some other click at one and the same delay, that delay, and the same before the clicks. own: numbers of the caller's clicks."""
    t = z["t"]; other = np.setdiff1d(np.flatnonzero((z["s"] >= s - STEP_DB) & (t > T[0] - 1.3) & (t < T[-1] + 1.3)), own); o = []
    for sign in (1, -1):
        D = sorted((d, i) for i, u in enumerate(T) for d in sign * (t[other] - u) * 1e3 if FIRST <= d <= last); n, at = 0, None
        for d, _ in D:
            k = len({i for e, i in D if d <= e <= d + 2 * SAME})
            if k > n: n, at = k, round(float(d + SAME), 1)
        o += [n, at]
    return dict(loud=o[0], loud_ms=o[1], loud_back=o[2])


def window(depth):
    """Latest delay of a first echo, ms. A later one can be the second bounce of a whale at the surface, which is heard straight to about sqrt(2 x 17 km x depth)."""
    x = 2 * 17000 * depth; return min(400., ((x + 9 * depth ** 2) ** .5 - (x + depth ** 2) ** .5) / 1.5)


def recordings(deployment):
    """Name and bytes of the hourly files in order of time. S9 from 2 April 2020 on holds the sound of S7 of 2018 (#2700) and is left out."""
    o, page = [], ""
    while page is not None:
        q = dict(prefix=PREFIX + deployment + "/audio/", fields="items(name,size,md5Hash),nextPageToken", maxResults=1000, **({"pageToken": page} if page else {}))
        d = json.load(urllib.request.urlopen("https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(q), timeout=60)); page = d.get("nextPageToken")
        o += [(i["name"][len(PREFIX):], int(i["size"]), i["md5Hash"]) for i in d.get("items", []) if i["name"].endswith(".flac")]
    return sorted(x for x in o if not (deployment == "dep04_s9" and stamp(x[0]) >= "20200402"))


def stamp(name): return name[-21:-6]          # 20180709_105500


def clock(name): return datetime.datetime.strptime(stamp(name), "%Y%m%d_%H%M%S").replace(tzinfo=datetime.timezone.utc).timestamp()
