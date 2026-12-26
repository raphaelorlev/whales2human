"""T-3357. Build forecasts from two tag histories, before grading future pressure."""
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

US = 1_000_000
HOME = Path(__file__).resolve().parents[1]
# suffix order, seconds to common clock, analysis block, repeated-wearer sensitivity
DATES = {
    "sw14_106": ("ab", (0, 12898), 1, 1),
    "sw14_114": ("ab", (0, 4286), 2, 2),
    "sw14_119": ("ab", (0, 1870.17), 3, 3),
    "sw15_061": ("bc", (0, 3833.84), 4, 4),
    "sw15_078": ("abc", (0, 1224.22, 2466.84), 5, 3),
    "sw15_090": ("ab", (0, 1449.72), 6, 3),
    "sw15_091": ("ab", (0, 2011.47), 6, 3),
    "sw15_100": ("ab", (0, 2751), 7, 2),
}
CLICK_HASH = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def checked(path, expected, text=False):
    if text:
        raw = path.read_bytes().replace(b"\r\n", b"\n")
        digest = hashlib.sha256(raw).hexdigest()
    else:
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != expected:
        raise ValueError(f"{path.name}: unexpected SHA-256 {digest}")
    if text:
        return raw.decode().splitlines()


@dataclass
class Tag:
    name: str
    block: int
    merged: int
    offset: int                 # microseconds
    z: np.ndarray               # z[e] is the second ending at e, 0 missing
    marks: np.ndarray           # microseconds

    def __post_init__(self):
        # One past the last invalid or shallow reading. No use of a future dive end.
        self.start = np.maximum.accumulate(np.where(self.z >= 100, 0, np.arange(len(self.z)) + 1))

    def deep(self, e):
        return 300 <= e < len(self.z) and self.z[e] >= 200 and e - self.start[e] >= 299

    def rising(self, e):
        z = self.z
        return (max(z[e-60], z[e-120]) - z[e] > 5 or
                (z[e-20] - z[e-10] >= 3 and z[e-10] - z[e] >= 3))

    def motion(self, e):
        i = self.start[e]
        peak = self.z[i:e+1].max()
        age = (e - i + 1) / 60
        return (self.z[e], *(self.z[e-k] - self.z[e] for k in (20, 60, 120, 299)),
                peak, self.z[e] / peak, age, *(max(0, age-k) for k in (20, 30, 40)))

    def prefix(self, e):
        """Remove everything later and put a click exactly at the exclusive cutoff."""
        before = self.marks[:self.marks.searchsorted(e*US)]
        return Tag(self.name, self.block, self.merged, self.offset,
                   self.z[:e+1], np.append(before, e*US))


def pressure(path, tag, on, off, faults):
    m = loadmat(path, variable_names=["p", "fs"])
    if float(m["fs"].item()) != 10:
        raise ValueError("unexpected pressure rate")
    p = m["p"].ravel().astype(float)
    i = np.arange(len(p))
    good = (i >= (on+30)*10) & (i < (off-30)*10) & np.isfinite(p)
    for lo, hi in faults:
        good &= (i < lo-10) | (i > hi+10)
    tick = i * 10  # centiseconds
    if tag == "sw15_091a":
        tick[i >= 64320] += 1123
        off += 11  # floor of off + 11.23
    if tag == "sw15_078c":
        off = min(off, 16346)
    good &= tick < off * 100
    e = tick[good] // 100 + 1
    z = np.bincount(e, weights=p[good], minlength=off+1) / 10
    z[np.bincount(e, minlength=off+1) != 10] = np.nan
    return z


def read(root):
    folder = HOME / "behaviour-labels"
    lines = checked(folder / "inputs.sha256",
                    "81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f", True)
    pins = {name: h for h, name in map(str.split, lines)}
    wear = checked(folder / "deployments.csv",
                   "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    spans = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(wear)}
    faults = defaultdict(list)
    for r in csv.DictReader(checked(HOME / "pressure-faults/faults.csv",
                                   "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2", True)):
        faults[r["tag"]].append((round(float(r["start_s"])*10), round(float(r["end_s"])*10)))
    paths = {d+c: root / "S06" / (d+c+"prh10.mat")
             for d, (suffixes, *_) in DATES.items() for c in suffixes}
    for path in paths.values():
        checked(path, pins[path.name])
    table = root / "clall.txt"
    checked(table, CLICK_HASH)
    marks = {name.encode(): [] for name in paths}
    with table.open("rb") as f:
        next(f)
        for line in f:
            _, seconds, key, _ = line.split()
            key = key.strip(b'"')
            if key in marks:
                marks[key].append(round(Decimal(seconds.decode())*US))
    days = []
    for day, (letters, offsets, g, h) in DATES.items():
        group = []
        for c, offset in zip(letters, offsets):
            tag = day+c
            times = marks[tag.encode()]
            clicks = np.unique(np.array(times, dtype=np.int64))
            n = len(clicks)
            if tag == "sw15_078c":
                clicks = clicks[clicks < 16346*US]
            z = pressure(paths[tag], tag, *spans[tag], faults[tag])
            print(tag, "marks/unique/kept, valid pressure seconds",
                  len(times), n, len(clicks), np.isfinite(z).sum())
            group.append(Tag(tag, g, h, round(offset*US), z, clicks))
        days.append(group)
    return days


def between(x, lo, hi):
    return x[x.searchsorted(lo):x.searchsorted(hi)]


def sound(tag, end):
    e = end * US
    x = between(tag.marks, e-120*US, e)
    k = x.searchsorted(e-60*US)
    if min(k, len(x)-k) < 10 or x[0] >= e-115*US or x[-1] < e-5*US:
        return None
    med = []
    for half in (x[:k], x[k:]):
        gaps = np.diff(half)
        normal = gaps[(gaps >= US//4) & (gaps <= 5*US//2)]
        if not len(normal):
            return None
        med.append(np.median(normal)/US)
    breaks = np.diff(x) > 5*US//2
    left, right = x[:-1][breaks], x[1:][breaks]
    split = np.clip(e-60*US, left, right)
    total = int((right-left).sum())
    d = total - 2*int((split-left).sum())
    return x, (len(x), (e-x[-1])/US, len(left), total/US, *med), d/US


def copy_screen(x, y, end, strict):
    """Both arrays in the same frame. x is A's window, y is B extended by 6 s."""
    for lo in range(end-120*US, end, 30*US):
        a = between(x, lo, lo+30*US)
        b = between(y, lo-6*US, lo+36*US)
        n = min(len(a), len(b))
        need = max(3, (n+9)//10) if strict else max(4, (n+4)//5)
        lag = a[:, None] - b
        lag = np.sort(lag[np.abs(lag) <= 6*US])
        if len(lag) >= need and (lag[need-1:] - lag[:len(lag)-need+1] <= 4000).any():
            return "lag"
    # Four successive matching gaps with the same alignment, not four arbitrary matches.
    if min(len(x), len(y)) >= 5:
        hit = np.abs(x[:-4, None] - y[:-4]) <= 6*US
        a, b = np.diff(x), np.diff(y)
        for k in range(4):
            hit &= np.abs(a[k:k+len(x)-4, None] - b[k:k+len(y)-4]) <= 2000
        if hit.any():
            return "run"
    return ""


@dataclass(frozen=True)
class Issue:
    b: str
    t: int
    a: str
    b_start: int
    a_start: int
    group: int
    merged: int
    d: float
    own: tuple
    other: tuple
    prior: float
    a_rising: bool

    @property
    def key(self):
        return self.b, self.t, self.a

    @property
    def sign(self):
        return 1 if self.d > 0 else -1


def issue(a, b, t, shift=0, strict=False):
    """All decisions, including source vetoes, depend on the prefix only."""
    delta = a.offset + shift*US - b.offset
    u = t - 10 + (-delta)//US
    if not b.deep(t):
        return "B_depth"
    if not a.deep(u):
        return "A_depth"
    if b.rising(t):
        return "B_rising"
    sb = sound(b, t)
    if sb is None:
        return "B_train"
    sa = sound(a, u)
    if sa is None:
        return "A_train"
    x, features, d = sa
    if abs(d) < 2.5:
        return "little_difference"
    end = u*US + delta
    y = between(b.marks, end-126*US, end+6*US)
    veto = copy_screen(x+delta, y, end, strict)
    if veto:
        return veto
    own = (*b.motion(t), *sb[1], sb[2])
    other = (*a.motion(u), *features, abs(a.z[u] - b.z[t]))
    return Issue(b.name, t, a.name, b.start[t], a.start[u], b.block, b.merged,
                 d, own, other, b.z[t-260]-b.z[t-140], a.rising(u))


def scan(days, shift=0, strict=False, steady=False, audit=False):
    """Lock one eligible donor per B tick. No substitutions after losses."""
    count, data = Counter(), []
    for day in days:
        roster = defaultdict(list)
        for b, a in permutations(day, 2):
            for t in range(120, len(b.z), 120):
                count["tried"] += 1
                row = issue(a, b, t, shift, strict)
                if audit and isinstance(row, Issue):
                    u = t - 10 + (b.offset-a.offset-shift*US)//US
                    if row != issue(a.prefix(u), b.prefix(t), t, shift, strict):
                        raise AssertionError("cutoff replay changed inputs")
                    count["prefix_checks"] += 1
                if isinstance(row, str):
                    count[row] += 1
                elif steady and row.a_rising:
                    count["A_rising"] += 1
                else:
                    roster[b.name, t].append((row, b))
        for options in roster.values():
            count["other_donor"] += len(options)-1
            r, b = min(options, key=lambda pair: pair[0].a)
            t = r.t
            if t+120 >= len(b.z) or not np.isfinite(b.z[t+1:t+121]).all():
                count["missing+" if r.sign > 0 else "missing-"] += 1
                continue
            count["late" if r.sign > 0 else "early"] += 1
            data.append((r, b.z[t] - b.z[t+120]))
    return sorted(data, key=lambda pair: pair[0].key), count
