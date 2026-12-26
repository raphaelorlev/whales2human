"""Does a hunting sperm whale fall silent, or change its pace, when another whale makes a coda? The rules of T-2256 and T-1415 on recorders on the sea floor. See plan.md.

  python3 listeners.py find FOUND.pkl JOBS OUT [OUT ...]     codas, and what hunting whales do at the real and at moved times. OUT holds what listen.py or hear.py kept
  python3 listeners.py gate FOUND.pkl                        numbers and power, moved codas only
  python3 listeners.py rehearse FOUND.pkl                    the whole score with one of the moves in place of the real times
  python3 listeners.py score FOUND.pkl                       once

Caller and listener are told apart by direction alone. A listener is found from clicks before the coda only. The statistics are those of the two programs, imported unchanged."""

import argparse
import datetime
import importlib.util
import multiprocessing
import os
import pathlib
import pickle
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "whale-minutes"), str(HERE.parent / "adeon")]

import length
import listen
import numpy as np
from listen import lander
from numba import njit

SAME, FAINTER, SILENT, PULSE = (
    np.cos(np.radians(4.5)),
    8.0,
    0.5,
    0.025,
)  # a coda: clicks from one direction, dB below the first one, s of silence around it, s of pulses
CLICKS, FIRST, EVEN, LOUD, SPREAD = (5, 14), (0.06, 0.2), 0.15, 15.0, 4.0  # number, mean of the first three gaps in s, change of the log gap, dB, SD in dB
ECHO, WAY = 0.8, np.cos(np.radians(10))  # an echo comes within 0.8 s from the same bearing
GAP, TIMES, AFTER, FORGET = (
    4.0,
    3.0,
    4.0,
    12.0,
)  # T-2256: a silence of 4 s and three own intervals, begun within 4 s after the coda. After 12 s the whale is lost
BEFORE, LEAST = 15.0, 8  # s of history, regular intervals needed in it (both)
WAIT, JUMP, QUIET = 1.0, 0.3, 30.0  # T-1415: s between the coda and the second window, largest change of log pace, s without a coda before a bout
REGULAR, PACE = 0.25, (0.3, 2.0)  # T-1171: share of the median of the eleven intervals around, s
NARROW, TWICE, OTHER = (np.cos(np.radians(x)) for x in (3, 6, 15))  # around a whale, for the next whale, between caller and listener
REPEAT, STEEP, SNR = 0.12, np.sin(np.radians(70)), 11.8  # s between two clicks of one whale, height from which a bearing says nothing, dB
FEW, SURE, PULSES = 5, 3, 0.25  # an encounter needs five codas, three times as many as chance gives, and pulses in the clicks of a quarter of its whales
MOVES, SEED = 999, 20261225
TWIN = "BLE2018-384", "20191028T143956Z"  # from then on BLE2019-705 heard the same whales, 90 m away. It stood upright and stays


@njit(cache=True)
def groups(t, level, u):
    """Clicks from one direction with silence before and after them: lists of row numbers"""
    out = []
    for i in range(len(t)):
        j, last, own = i - 1, t[i], [i]
        while j >= 0 and t[i] - t[j] <= SILENT and not (u[j] @ u[i] > SAME and level[j] > level[i] - FAINTER):
            j -= 1
        if j >= 0 and t[i] - t[j] <= SILENT:
            continue
        j = i + 1
        while j < len(t) and t[j] - last <= SILENT and len(own) <= CLICKS[1]:
            if u[j] @ u[i] > SAME and level[j] > level[i] - FAINTER and t[j] - last > PULSE:
                own.append(j)
                last = t[j]
            j += 1
        if CLICKS[0] <= len(own) <= CLICKS[1]:
            out.append(own)
    return out


def codas(t, level, u, up):
    """(first click, last click, direction) of every coda"""
    out = []
    for own in groups(t, level, np.ascontiguousarray(u, float)):
        gap = np.diff(t[own])
        if (
            FIRST[0] < gap[:3].mean() < FIRST[1]
            and np.median(np.abs(np.diff(np.log(gap)))) < EVEN
            and np.median(level[own]) >= LOUD
            and level[own].std() < SPREAD
        ):
            way = np.median(u[own], 0)
            way /= np.linalg.norm(way)
            if not any(0 < t[own[0]] - c[0] < ECHO and bearing(c[2], up) @ bearing(way, up) > WAY for c in out):
                out.append((t[own[0]], t[own[-1]], way))
    return out


def bearing(v, up):
    v = v - (v @ up) * up
    return v / np.linalg.norm(v)


def deal(t, level, u):
    """The control: within blocks of 20 s the clicks keep their times and swap direction and loudness together"""
    g, block, new = np.random.default_rng(0), (t // 20).astype(int), np.arange(len(t))
    for b in np.unique(block):
        k = np.flatnonzero(block == b)
        new[k] = g.permutation(k)
    return t, level[new], u[new]


@njit(cache=True)
def regular(x):
    """Intervals within a quarter of the median of the eleven around them, that median between 0.3 and 2 s"""
    ok = np.zeros(len(x), np.bool_)
    for k in range(len(x)):
        m = np.median(x[max(0, k - 5) : k + 6])
        ok[k] = PACE[0] < m < PACE[1] and abs(x[k] / m - 1) < REGULAR
    return ok


@njit(cache=True)
def clicks(t, u, g, lo, hi):
    """Clicks within 3 degrees of g from lo to hi, without those that follow another one of them within 120 ms"""
    out, last = [], -9.0
    for k in range(np.searchsorted(t, lo), np.searchsorted(t, hi)):
        if u[k] @ g > NARROW:
            if t[k] - last > REPEAT:
                out.append(t[k])
            last = t[k]
    return np.array(out)


@njit(cache=True)
def hunters(t, u, t0):
    """Whales that click steadily in the 15 s before t0, from these clicks alone: direction and pace"""
    i, j = np.searchsorted(t, t0 - BEFORE), np.searchsorted(t, t0)
    v, out = u[i:j], []
    left = np.ones(len(v), np.bool_)
    while left.sum() > LEAST:
        most, best = 0, 0
        for a in np.flatnonzero(left):
            n = 0
            for b in range(len(v)):
                n += v[a] @ v[b] > NARROW
            if n > most:
                most, best = n, a
        if most <= LEAST:
            break
        near = np.array([b for b in range(len(v)) if v[best] @ v[b] > NARROW])
        g = np.array([np.median(v[near, c]) for c in range(3)])
        g /= np.sqrt((g**2).sum())
        q = clicks(t, u, g, t0 - BEFORE, t0)
        x = np.diff(q)
        ok = regular(x)
        if ok.sum() >= LEAST:
            m = np.median(x[ok])
            if max(x.max(), q[0] - t0 + BEFORE) < max(GAP, TIMES * m) and t0 - q[-1] <= 2 * m:
                out.append((g, m))
        for b in range(len(v)):
            if v[b] @ g > TWICE:
                left[b] = False
        left[best] = False
    return out


@njit(cache=True)
def pace(t, u, g, lo, hi):
    """Log of the median regular interval between lo and hi, from the clicks between them alone"""
    x = np.diff(clicks(t, u, g, lo, hi))
    x = x[regular(x)]
    return np.log(np.median(x)) if len(x) >= LEAST else np.nan


@njit(cache=True)
def after(t, u, g, m, t0, t1):
    """What the whale at g does: 1 pause, 2 lost, 0 none. Then its change of log pace over the coda, and the change that ends where the coda begins (nan if it cannot be told)"""
    q = clicks(t, u, g, t0 - BEFORE, t1 + AFTER + FORGET + 1)
    long, state = max(GAP, TIMES * m), 0
    for k in range(np.searchsorted(q, t0) - 1, len(q)):  # from the last click before the coda
        if q[k] > t1 + AFTER:
            break
        x = q[k + 1] - q[k] if k + 1 < len(q) else np.inf
        if x >= long:
            state = 1 if x <= FORGET else 2
            break
    now = pace(t, u, g, t0 - BEFORE, t0)
    d = pace(t, u, g, t1 + WAIT, t1 + WAIT + BEFORE) - now
    b = now - pace(t, u, g, t0 - 2 * BEFORE - WAIT, t0 - BEFORE - WAIT) if t0 >= 2 * BEFORE + WAIT else np.nan
    return state, d if abs(d) <= JUMP else np.nan, b if abs(b) <= JUMP else np.nan


def cases(t, u, up, events, move, end, early=False):
    """For each event: listeners, pauses, losses, then number and mean of the changes of pace over the coda and before it. early: as if the coda had ended 16 s before it began"""
    out = []
    for t0, t1, way in events:
        long = t1 - t0
        a = (t0 + move) % end - early * (long + AFTER + FORGET)
        n, change = np.zeros(3), []
        if BEFORE <= a and a + (1 + early) * (long + AFTER + FORGET) <= end and abs(way @ up) < STEEP:
            taken = [bearing(way, up)]  # an echo off the surface has the bearing of its whale, so nobody else is taken from there
            for g, m in hunters(t, u, a):
                if abs(g @ up) < STEEP and g @ way < OTHER and max(bearing(g, up) @ b for b in taken) < OTHER:
                    taken.append(bearing(g, up))
                    state, *d = after(t, u, g, m, a, a + long)
                    n += (1, state == 1, state == 2)
                    change.append(d)
        some = [[x for x in v if np.isfinite(x)] for v in np.array(change).reshape(-1, 2).T]
        out.append((*n, *(y for v in some for y in (len(v), np.mean(v or [0.0])))))
    return np.array(out).reshape(-1, 7)


def first(events):
    """T-1415: a bout begins with a coda that has no other in the 30 s before it"""
    starts = [e[0] for e in events]
    return [not any(0 < e[0] - s <= QUIET for s in starts) for e in events]


def one(job):
    recorder, path = job
    cal = listen.array(recorder, path.stem.split(".")[1])
    with np.load(path) as z:
        d, end = z["d"], float(len(z["noise"]))
        body = [bool(length.spacing(z[k].astype(float))[2]) for k in z.files if k.startswith("pulses")]
    if not 60 <= len(d) <= listen.MOST:
        return None
    c, u = lander.directions(d, cal, 0)
    heard = c[:, 0].astype(float), c[:, 1].astype(float), u
    found = {"codas": codas(*heard, cal["up"]), "dealt": codas(*deal(*heard), cal["up"])}
    out = {
        "recorder": recorder,
        "recording": path.stem.split(".")[1],
        "number": len(found["codas"]),
        "chance": len(found["dealt"]),
        "whales": len(body),
        "clear": sum(body),
    }
    if not found["codas"]:
        return out
    keep = (c[:, 1] > SNR) & (c[:, 8] < listen.far.KHZ)
    t, u = heard[0][keep], np.ascontiguousarray(u[keep], float)
    rng = np.random.default_rng((SEED, int(out["recording"][:8]), int(out["recording"][9:15])))
    moves = [0.0, *rng.uniform(0, end, MOVES)]  # the first is the real one. Any point of the circle is as likely as any other
    for name, events in found.items():
        if events:
            out[name] = np.stack([cases(t, u, cal["up"], events, m, end) for m in moves])
            out[name + " bouts"] = np.array(first(events))
    out["codas before"] = np.stack([cases(t, u, cal["up"], found["codas"], m, end, True) for m in moves])
    return out


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


sys.path.append(str(HERE.parent))
pace_of = load("pace_of", HERE.parent / "hawaii_coda_effect.py")
hush = load("hush", HERE.parent / "coda-hush" / "score.py")


def when(r):
    return datetime.datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ").timestamp()


def encounters(rows):
    """Recordings of one place that begin less than six hours after the one before are one encounter. It counts if its codas are more than chance and its hunters are sperm whales"""
    out, place = [], lambda r: r["recorder"][:3]
    for r in sorted(rows, key=lambda r: (place(r), r["recording"])):
        if r["recorder"] == TWIN[0] and r["recording"] >= TWIN[1]:
            continue
        if out and place(out[-1][-1]) == place(r) and when(r) - when(out[-1][-1]) < 6 * 3600:
            out[-1].append(r)
        else:
            out.append([r])
    total = lambda g, k: sum(r[k] for r in g)
    return [g for g in out if total(g, "number") >= max(FEW, SURE * total(g, "chance")) and total(g, "clear") >= PULSES * total(g, "whales") > 0]


def pauses(some, name):
    """Moves (the first is the real one) by encounters by pauses, losses, pairs, codas with a pair: what T-2256 calls run()"""
    out = np.zeros((MOVES + 1, len(some), 4))
    for e, g in enumerate(some):
        for r in g:
            if name in r:
                q = r[name]
                out[:, e] += np.stack([q[:, :, 1].sum(1), q[:, :, 2].sum(1), q[:, :, 0].sum(1), (q[:, :, 0] > 0).sum(1)], 1)
    return out


def paces(some, name, back=False):
    """Moves by encounters by the sum over bouts of the mean change, bouts, pairs: what T-1415 calls together()"""
    n = 5 if back else 3
    out = np.zeros((MOVES + 1, len(some), 3))
    for e, g in enumerate(some):
        for r in g:
            if name in r:
                q = r[name][:, r[name + " bouts"]]
                out[:, e] += np.stack([q[:, :, n + 1].sum(1), (q[:, :, n] > 0).sum(1), q[:, :, n].sum(1)], 1)
    return out


def gate(some):
    a, b = pauses(some, "codas")[1:], paces(some, "codas")[1:]
    print("encounter, recordings, codas, by chance, whales, with pulses | codas moved: pairs, pauses, losses | bouts and pairs with a pace")
    for e, g in enumerate(some):
        n = a[:, e].mean(0)
        k = [sum(r[x] for r in g) for x in ("number", "chance", "whales", "clear")]
        print(
            f"{g[0]['recorder']:12s} {g[0]['recording']} {len(g):3d} {k[0]:4d} {k[1]:3d} {k[2]:4d} {k[3]:4d} | "
            f"{n[2]:6.1f} {n[0] / max(n[2], 1e-9):.3f} {n[1] / max(n[2], 1e-9):.3f} | {b[:, e, 1].mean():5.1f} {b[:, e, 2].mean():5.1f}"
        )
    print(
        f"all: {a[:, :, 2].sum(1).mean():.0f} pairs, {b[:, :, 1].sum(1).mean():.0f} bouts. SD of the moves: pause {hush.excess(a, a)[0].std():.4f}, log pace {pace_of.excess(b, b)[0].std():.4f}"
    )
    rng = np.random.default_rng(1)
    print("planted: more pauses among whales that would not have paused, read as in T-2256")
    for q in (0, 0.03, 0.05, 0.08, 0.1, 0.15, 0.2):
        got = []
        for s in range(300):
            real = a[s].copy()
            real[:, 0] += rng.binomial((real[:, 2] - real[:, 0] - real[:, 1]).astype(int), q)
            v = hush.verdict(real, np.delete(a, s, 0))
            got.append("found" if v["p"] <= 0.05 and v["half"] < v["x"] else "excluded" if v["p"] > 0.05 and abs(v["x"]) + v["half"] <= hush.SMALL else "open")
        print(f"  {q:.2f}: " + ", ".join(f"{k} {got.count(k) / 3:.0f}%" for k in ("found", "excluded", "open")))
    print("planted: a change of pace in every listener, read as in T-1415")
    pace_of.power(b, 300)


def score(some):
    names = [f"{g[0]['recorder']} {g[0]['recording'][:8]}" for g in some]

    def pause(label, name, what=0):
        both = pauses(some, name)
        return hush.show(label, both[0], both[1:], what), both

    v, both = pause("PAUSE after a coda", "codas")
    _, _, base = hush.excess(both[0], both[1:])
    for name, n, b in zip(names, both[0], base):
        if n[2]:
            print(f"   {name}: {int(n[0])} of {int(n[2])}, expected {b * n[2]:.1f}")
    print("   leaving out one encounter: " + ", ".join(f"{x:+.3f}" for x in v["left"]))
    print(f"   listeners at the codas {int(both[0][:, 2].sum())}, at moved times {both[1:, :, 2].sum(1).mean():.0f} (SD {both[1:, :, 2].sum(1).std():.0f})")
    before, _ = pause("pause just before the coda", "codas before")
    chance, _ = pause("pause after a chance coda", "dealt")
    pause("track lost after a coda", "codas", 1)
    pause("track lost just before the coda", "codas before", 1)
    both[:, :, 0] += both[:, :, 1]
    hush.show("pause or track lost after a coda", both[0], both[1:])
    print("READING, T-2256:", hush.reading(v, pauses(some, "codas")[0], before, (chance,), {"p": 1.0, "x": 0.0}))
    seen = {}
    for label, name, back in (("PACE after a coda", "codas", False), ("pace before the coda", "codas", True), ("pace after a chance coda", "dealt", False)):
        both = paces(some, name, back)
        x, p, half, sd = seen[label] = pace_of.verdict(both[0], both[1:])
        n = both[0].sum(0)
        print(
            f"{label}: {int(n[1])} bouts, {int(n[2])} pairs, {(both[0][:, 1] > 0).sum()} encounters; change {x:+.4f} (95% {x - half:+.4f} to {x + half:+.4f}), p {p:.4f}, SD of moves {sd:.4f}"
        )
        if label.startswith("PACE"):
            part = pace_of.excess(both[0], both[1:])[1] / np.maximum(both[0][:, 1], 1)
            print("   " + ", ".join(f"{n} {y:+.3f} ({int(k)})" for n, y, k in zip(names, part, both[0][:, 1]) if k))
            keep = both[0], both[1:]
    a, b, c = seen.values()
    print("READING, T-1415:", pace_of.reading(*keep, b, (c,)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=("find", "gate", "rehearse", "score"))
    p.add_argument("found")
    p.add_argument("rest", nargs="*")
    a = p.parse_args()
    if a.step == "find":
        work = [(q.parent.name, q) for out in a.rest[1:] for q in sorted(pathlib.Path(out).glob("*/*Z.npz"))]
        with multiprocessing.Pool(int(a.rest[0])) as pool:
            rows = [r for r in pool.imap_unordered(one, work, chunksize=4) if r]
        pickle.dump(sorted(rows, key=lambda r: (r["recorder"], r["recording"])), open(a.found, "wb"))
        print(len(work), "recordings,", sum(r["number"] for r in rows), "codas,", sum(r["chance"] for r in rows), "by chance")
    else:
        rows = pickle.load(open(a.found, "rb"))
        if a.step == "rehearse":
            for r in rows:
                r |= {k: np.concatenate([v[1:2], v[1:]]) for k, v in r.items() if getattr(v, "ndim", 0) == 3}
        (gate if a.step == "gate" else score)(encounters(rows))
