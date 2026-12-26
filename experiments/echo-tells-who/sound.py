"""Sound of the Pacific Islands Passive Acoustic Network (doi 10.25921/Z787-9Y54) out of the public NOAA bucket, only the seconds that are asked for.

Taken from experiments/deep-callers/whale.py of T-2994 without a change, only the part that fetches and decodes.
"""
import datetime, http.client, io, json, re, time, urllib.parse, urllib.request, warnings
import numpy as np, soundfile as sf
from numba import njit
from scipy.signal import firwin

warnings.simplefilter("ignore")
PREFIX = "pifsc/audio/pipan_200/"
BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/" + PREFIX
FS, Q = 200000, 4                 # samples a second, thinned by 4
F4 = FS / Q
THIN = firwin(56, 20500, fs=FS, window=("kaiser", 6.)).astype("f4")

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
        b = fetch(name, 0, 200000); p = 4
        while True:
            t = b[p]; n = int.from_bytes(b[p + 1:p + 4], "big")
            if t & 127 == 0: info = b[p + 4:p + 4 + n]
            p += 4 + n
            if t >> 7: break
        HEAD.clear(); HEAD[name] = p, b[p:p + 4], info, int.from_bytes(info[:2], "big")
    return HEAD[name]


def frames(b, name):
    """(place, number) of the frames that start in these bytes. The check sum in the head of a frame decides."""
    _, mark, info, _ = head(name); o = []; i = b.find(mark); more = {12: 1, 13: 2, 14: 2}.get(mark[2] & 15, 0) + {6: 1, 7: 2}.get(mark[2] >> 4, 0)    # rate and block written out at the end of the head
    while 0 <= i < len(b) - 12:
        c = b[i + 4]; n = 1 if c < 0x80 else 2 if c >> 5 == 6 else 3 if c >> 4 == 14 else 4 if c >> 3 == 30 else 0
        if n:
            v = c if n == 1 else c & (0xff >> (n + 1))
            for k in range(1, n): v = v << 6 | b[i + 4 + k] & 63
            s = 0
            for x in b[i:i + 4 + n + more]: s = CRC[s ^ x]
            if i + 4 + n + more < len(b) and s == b[i + 4 + n + more]: o.append((i, v))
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


def silent(name):
    """A file without any sound: no frame of it is longer than 19 bytes, so each holds one and the same value from its first sample to its last."""
    return 0 < int.from_bytes(head(name)[2][7:10], "big") < 20


def sound(name, size, a, b):
    """Sound from second a to second b, a little more on both sides: samples, time of the first one."""
    if silent(name): return np.zeros(int((b - a) * FS), "f4"), a
    A = place(name, size, a); first = A <= head(name)[0]; A = 0 if first else A; B = size if b >= length(name) - 1 else min(size, place(name, size, b + .6) + 30000)
    return decode(fetch(name, A, B), name, first)


@njit(fastmath=True, cache=True)
def _thin(x, h, q):
    m = len(h); half = m // 2; n = (len(x) - m) // q + 1; y = np.empty(n, np.float32)
    for i in range(n):
        s = np.float32(0.); a = i * q
        for k in range(half): s += h[k] * (x[a + k] + x[a + m - 1 - k])
        y[i] = s
    return y


def recordings(deployment):
    """phr_a_04 -> phr_a/pipan_phr_a_04_200/ and all recordings below it, in order of time"""
    o, page = [], ""; place = deployment.rsplit("_", 1)[0]
    while page is not None:
        q = dict(prefix=f"{PREFIX}{place}/pipan_{deployment}_200/", fields="items(name,size,md5Hash),nextPageToken", maxResults=1000, **({"pageToken": page} if page else {}))
        d = json.load(urllib.request.urlopen("https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(q), timeout=60)); page = d.get("nextPageToken")
        o += [(i["name"][len(PREFIX):], int(i["size"]), i["md5Hash"]) for i in d.get("items", []) if i["name"].endswith(".flac")]
    return sorted(o, key=lambda x: stamp(x[0]))


def stamp(name): m = re.findall(r"_(\d{6})_(\d{6})", name.rsplit("/", 1)[-1])[-1]; return "20" + m[0] + "_" + m[1]


def clock(name): return datetime.datetime.strptime(stamp(name), "%Y%m%d_%H%M%S").replace(tzinfo=datetime.timezone.utc).timestamp()
