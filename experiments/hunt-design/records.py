"""Bounded input checks and per-run screens for the paired-date design.

Only NumPy and the standard library. No external code, network calls or global
state. S429C is kept outside this repository. See plan.md for credits and units.
"""
from __future__ import annotations

import csv
import hashlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PINS = tuple(csv.DictReader((HERE / "pins.tsv").read_text().splitlines(), delimiter="\t"))
FULL_SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Offsets are absolute only for day 0. Order is the order of the plan.
GROUPS = (
    (dict(a=40164., b=37731., c=38055.),),
    (dict(a=0., b=1870.17),),
    (dict(b=0., c=3833.84),),
    (dict(a=0., b=1224.22, c=2466.84), dict(c=2466.84, d=3053.39)),
    (dict(a=0., b=2011.47),),
    (dict(a=0., b=2093.46),),
    (dict(a=0., b=13570.05),),
)
AGES = np.arange(300, 3601)


def require(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def read_seven(path):
    """Accept a verified full file or a directory of seven pinned byte ranges."""
    path = Path(path)
    if path.is_file():
        with path.open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == FULL_SHA, "full digest")
    require(len(PINS) == len(GROUPS), "number of date keys")
    for day, pin in enumerate(PINS):
        name = pin["datekey"]
        lo, hi = int(pin["byte_start"]), int(pin["byte_stop"])
        if path.is_dir():
            data = (path / (name + ".txt")).read_bytes()
        else:
            with path.open("rb") as f:
                f.seek(lo - 1)
                require(f.read(1) == b"\n", "start boundary")
                data = f.read(hi - lo)
                require(f.readline().split()[2].strip(b'"').decode() == pin["next"], "following row")
        require(len(data) == hi - lo and data.endswith(b"\n"), "range length or end boundary")
        require(hashlib.sha256(data).hexdigest() == pin["sha256"], "range digest " + name)
        order = sorted(set().union(*GROUPS[day]))
        require(pin["suffixes"] == "".join(order), "tag roster")
        times = {}
        lines = data.splitlines()
        require(len(lines) == int(pin["n"]), "line count")
        for n, raw in enumerate(lines, int(pin["row_start"])):
            rid, when, tag, z = raw.split()
            tag = tag.strip(b'"').decode("ascii")
            require(int(rid.strip(b'"')) == n and tag[:-1] == name, "row or id")
            # setdefault preserves the first depth at an exact tie
            times.setdefault(tag[-1], {}).setdefault(float(when), np.nan if z == b"NA" else float(z))
        require(list(times) == order, "tag order")
        runs = {}
        for tag, series in times.items():
            t = np.array(sorted(series), dtype=float)
            runs[tag] = extract(t, np.array([series[u] for u in t]))
        yield day, runs, len(lines), sum(map(len, times.values()))


def window(t, z, end):
    """Inclusive 20-second window ending at each age. Missing values sort last."""
    i = np.searchsorted(t, end - 20, side="left")
    j = np.searchsorted(t, end, side="right")
    count = j - i
    result = np.full(end.shape, np.nan)
    # Sort only windows of identical size, so NA values cannot be confused with padding.
    for k in np.unique(count[count >= 3]):
        which = np.flatnonzero(count == k)
        depths = np.sort(z[i[which, None] + np.arange(k)], axis=1)
        result[which] = (depths[:, (k - 1) // 2] + depths[:, k // 2]) / 2
    return result


@dataclass
class Runs:
    t: np.ndarray
    start: np.ndarray
    end: np.ndarray
    last: np.ndarray
    complete: np.ndarray
    alive: np.ndarray
    length: np.ndarray


def extract(t, z):
    require(len(t) > 0 and np.all(np.diff(t) > 0), "unique times")
    intervals = np.r_[9., np.diff(t), 9.]
    usual = np.minimum(intervals[:-1], intervals[1:]) > .2
    t, z = t[usual], z[usual]
    require(len(t) > 0, "no usual clicks")
    first = np.r_[0, 1 + np.flatnonzero(np.diff(t) >= 480)]
    last = np.r_[first[1:] - 1, len(t) - 1]
    start, end = t[first], t[last]
    length = end - start
    med = np.array([np.median(z[a:b+1]) for a, b in zip(first, last)])
    complete = (length >= 600) & (med >= 200)
    complete[0] &= start[0] >= 480
    complete[-1] = False
    alive = np.zeros((len(first), len(AGES)), dtype=bool)
    for k in np.flatnonzero(complete):
        now = window(t, z, start[k] + AGES)
        then = window(t, z, start[k] + AGES - 60)
        alive[k] = (now >= 200) & (now - then >= -30) & (length[k] > AGES + 10)
    return Runs(t, start, end, z[last], complete, alive, length)


def shared(x, y):
    """Mark all five clicks on x for a matching four-interval pattern on y."""
    marked = np.zeros(x.size, bool)
    a = np.arange(x.size - 4)
    j = np.searchsorted(y, x[a])
    gx, gy = np.diff(x), np.diff(y)
    for step in range(-9, 10):
        b = j + step
        ok = (b >= 0) & (b < y.size - 4)
        i, k = a[ok], b[ok]
        near = np.abs(x[i] - y[k]) < 2.5
        i, k = i[near], k[near]
        same = np.ones(len(i), bool)
        for delta in range(4):
            same &= np.abs(gx[i + delta] - gy[k + delta]) < .002
        marked[i[same, None] + np.arange(5)] = True
    return x[marked]


def beside(times, flags):
    marks = np.r_[-np.inf, np.unique(flags), np.inf]
    position = np.searchsorted(marks, times)
    return np.minimum(marks[position] - times, times - marks[position - 1]) < 60


@dataclass
class Screen:
    low: float
    high: float
    quiet: float
    clear: np.ndarray


@dataclass
class Template:
    day: int
    groups: tuple
    tags: dict
    screen: dict
    movable: dict
    sure: dict


def prepare(day, tags):
    group_list = GROUPS[day]
    sure = {t: np.ones(len(r.start), bool) for t, r in tags.items()}
    screen, movable = {}, {}
    for g, group in enumerate(group_list):
        for tag, delta in group.items():
            r = tags[tag]
            flags = np.array([])
            if day:
                flags = np.concatenate([shared(r.t + delta, tags[b].t + shift) - delta
                                        for b, shift in group.items() if b != tag])
            sure[tag] &= ~beside(r.end, flags)
            lo, hi = 0, np.inf
            if day == 3 and tag == "c":
                lo, hi = (0, 16316) if g == 0 else (16376, np.inf)
            quiet = 55200 - delta if day == 0 else -np.inf
            moment = r.start[:, None] + AGES
            clear = (moment >= quiet) & ~beside(moment, flags)
            screen[g, tag] = Screen(lo, hi, quiet, clear)
            free = np.flatnonzero(r.complete & (r.end >= quiet))
            if tag in movable:
                require(np.array_equal(free, movable[tag]), "clock break changes movable slots")
            movable[tag] = free
    return Template(day, group_list, tags, screen, movable, sure)
