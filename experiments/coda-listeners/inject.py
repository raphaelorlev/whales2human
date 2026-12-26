"""Could the detector alone make a whale seem to react? Real loud codas of the open part are added to the sound at moments without a coda, and everything is heard again.

  python3 inject.py LIST.json OUT.txt JOBS

LIST is the list of hear.py. Only recordings of BLE2018-384 before 1 May 2019 are used. For each hunting whale just before such a moment: does it pause, is it lost, how does its pace
change, with the coda in the sound and without it? The whale cannot react, the coda was not there."""

import json
import multiprocessing
import pathlib
import sys

import listeners
import numpy as np
from listeners import lander, listen

RECORDER, DAYS, EACH, LOUDEST = "BLE2018-384", ("20181129", "20190416"), 8, 40
CUT = 160, 320  # samples taken before and after each click of a coda, at 16 kHz


def hear(x):
    d = lander.usable(lander.detect(x, thr=6.0)[0])
    c, u = lander.directions(d, listen.ARRAYS[RECORDER], 0)
    return c, u


def codas(job):
    """The codas of a recording as four-channel cuts around each click"""
    name, parts = job
    x, rate = listen.sound(parts)
    c, u = hear(x)
    t, level = c[:, 0].astype(float), c[:, 1].astype(float)
    out = []
    for own in listeners.groups(t, level, np.ascontiguousarray(u, float)):
        found = listeners.codas(t[own], level[own], u[own], listen.ARRAYS[RECORDER]["up"])
        if found:
            taper = np.hanning(sum(CUT))
            k = np.round(t[own] * rate).astype(int)
            if k[0] > CUT[0] and k[-1] + CUT[1] < x.shape[1]:
                out.append((float(np.median(level[own])), t[own] - t[own[0]], found[0][2], np.stack([x[:, i - CUT[0] : i + CUT[1]] * taper for i in k])))
    return out


def one(job):
    (name, parts), some = job
    x, rate = listen.sound(parts)
    up, rng = listen.ARRAYS[RECORDER]["up"], np.random.default_rng(int(name.split(".")[1][9:15]))
    c, u = hear(x)
    real = [e[0] for e in listeners.codas(c[:, 0].astype(float), c[:, 1].astype(float), u, up)]
    end, y, events = x.shape[1] / rate, x.copy(), []
    for a in np.arange(20, end - 45, (end - 65) / EACH):  # far enough from each other
        a += rng.uniform(0, 5)
        loud, when, way, cut = some[rng.integers(len(some))]
        if min([abs(a - r) for r in real], default=99) < 20:
            continue
        far = some[
            rng.integers(len(some))
        ]  # its echo off the surface: the same rhythm 40 to 100 ms later, from the direction of another coda, upside down and 6 dB fainter
        echo, part = far[3][0], -0.5 * abs(cut).max() / abs(far[3][0]).max()
        for late, waves in ((0.0, cut), (rng.uniform(0.04, 0.1), [part * echo] * len(cut))):
            for s, w in zip(when, waves):
                k = int((a + s + late) * rate) - CUT[0]
                y[:, k : k + w.shape[1]] += w
        events.append((a, a + when[-1], way, loud))
    c2, u2 = hear(y)
    rows = []
    both = []
    for d, v in ((c, u), (c2, u2)):
        keep = (d[:, 1] > listeners.SNR) & (d[:, 8] < listen.far.KHZ)
        both.append((d[keep, 0].astype(float), np.ascontiguousarray(v[keep], float)))
    again = listeners.codas(c2[:, 0].astype(float), c2[:, 1].astype(float), u2, up)
    for t0, t1, way, loud in events:
        heard = any(abs(e[0] - t0) < 0.3 and e[2] @ way > listeners.SAME for e in again)
        taken = [listeners.bearing(way, up)]
        for g, m in listeners.hunters(*both[0], t0):
            if g @ way < listeners.OTHER and max(listeners.bearing(g, up) @ b for b in taken) < listeners.OTHER:
                taken.append(listeners.bearing(g, up))
                a, b = (listeners.after(*q, g, m, t0, t1) for q in both)
                rows.append((loud, heard, a[0], b[0], a[1], b[1]))
    return rows


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    jobs = [
        (n, parts)
        for r, n, parts in json.loads(pathlib.Path(sys.argv[1]).read_text())
        if r == RECORDER and n.split(".")[1][:8] in DAYS and n.split(".")[1] < "20190501"
    ]
    with multiprocessing.Pool(int(sys.argv[3])) as pool:
        some = sorted((q for r in pool.map(codas, jobs) for q in r), key=lambda q: -q[0])[:LOUDEST]
        rows = np.array([q for r in pool.map(one, [(j, some) for j in jobs]) for q in r], float)
    say = [
        f"{len(jobs)} recordings, the {len(some)} loudest codas ({some[-1][0]:.0f} to {some[0][0]:.0f} dB) added at random, found again as a coda in {rows[:, 1].mean():.0%} of cases"
    ]
    say += [f"{len(rows)} hunting whales just before an added coda"]
    for name, k in (("pause", 1), ("lost", 2)):
        a, b = rows[:, 2] == k, rows[:, 3] == k
        say += [f"{name}: {a.sum()} without the coda, {b.sum()} with it, changed in {(a != b).sum()} ({(b.mean() - a.mean()) * 100:+.1f} points)"]
    k = np.isfinite(rows[:, 4]) & np.isfinite(rows[:, 5])
    d = rows[k, 5] - rows[k, 4]
    say += [
        f"change of log pace: {k.sum()} whales, {d.mean():+.4f} more with the coda (SD {d.std():.4f}); told only without it {(np.isfinite(rows[:, 4]) & ~k).sum()}, only with it {(np.isfinite(rows[:, 5]) & ~k).sum()}"
    ]
    pathlib.Path(sys.argv[2]).write_text("\n".join(say) + "\n")
    print("\n".join(say))
