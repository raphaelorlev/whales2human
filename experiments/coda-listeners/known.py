"""After the score, explorative: the same two questions, asked only at codas that are probably a sperm whale's by their pulses. The idea and the list are by @sergey-nechaev (#3170).

  python3 known.py find KNOWN.csv KNOWN.pkl JOBS KEPT [KEPT ...]   what hunting whales do at these codas, and at 999 moved times. KEPT is what listen.py and hear.py kept, a later folder counts
  python3 known.py moved KNOWN.pkl                                 numbers at moved times only
  python3 known.py real KNOWN.pkl                                  the real times, once

KNOWN.csv is known.csv, the 186 rows of results/blake.csv of #3170 with the times of their clicks, or the longer blake-codas.csv. Rows with pulses of their own (111 of the 186) or beside such a row (15)
count as codas here if a sperm whale was followed within two hours, as @crimeacs asked there. Listeners, moves, pause, pace and their limits are those of listeners.py, unchanged. A bout begins with a coda if none of the rows came in the 30 s before it."""

import collections
import csv
import multiprocessing
import pathlib
import pickle
import sys

import listeners
import numpy as np
from listeners import hush, lander, length, listen, pace_of

NEAR = 2.0  # hours to a sperm whale that was followed


def one(job):
    recorder, path, rows = job
    recording = path.stem.split(".")[1]
    cal = listen.array(recorder, recording)
    with np.load(path) as z:
        d, end = z["d"], float(len(z["noise"]))
        body = [bool(length.spacing(z[k].astype(float))[2]) for k in z.files if k.startswith("pulses")]
    c, u = lander.directions(d, cal, 0)
    t, events, start, lost = c[:, 0].astype(float), [], [], 0
    for times, shown in sorted(((np.array(r["times"].split(), float), r["shown_by"] and float(r["hours"]) <= NEAR) for r in rows), key=lambda v: v[0][0]):
        k = [int(np.argmin(np.abs(t - v))) for v in times]
        k = [i for i, v in zip(k, times, strict=True) if abs(t[i] - v) < 0.002]
        alone = not any(0 < times[0] - s <= listeners.QUIET for s in start)
        start.append(times[0])
        if shown and len(k) >= listeners.CLICKS[0]:
            way = np.median(u[k], 0)
            events.append(((times[0], times[-1], way / np.linalg.norm(way)), alone))
        elif shown:
            lost += 1
    out = {"recorder": recorder, "recording": recording, "number": len(events), "lost": lost, "whales": len(body), "clear": sum(body)}
    if not events:
        return out
    keep = (c[:, 1] > listeners.SNR) & (c[:, 8] < listen.far.KHZ)
    t, u = t[keep], np.ascontiguousarray(u[keep], float)
    rng = np.random.default_rng((listeners.SEED, int(recording[:8]), int(recording[9:15])))
    moves = [0.0, *rng.uniform(0, end, listeners.MOVES)]
    codas = [e for e, _ in events]
    out["codas"] = np.stack([listeners.cases(t, u, cal["up"], codas, m, end) for m in moves])
    out["codas before"] = np.stack([listeners.cases(t, u, cal["up"], codas, m, end, True) for m in moves])
    out["codas bouts"] = np.array([alone for _, alone in events])
    return out


def find(known, found, jobs, *kept):
    rows = collections.defaultdict(list)
    with open(known) as f:
        for r in csv.DictReader(f):
            if not (r["recorder"] == listeners.TWIN[0] and r["recording"] >= listeners.TWIN[1]):  # from then on the other recorder counts
                rows[r["recorder"], r["recording"]].append(r)
    files = {(q.parent.name, q.stem.split(".")[1]): q for f in kept for q in sorted(pathlib.Path(f).glob("*/*Z.npz"))}
    work = [(k[0], files[k], v) for k, v in sorted(rows.items()) if k in files]
    print(sum(map(len, rows.values())), "rows in", len(rows), "recordings,", len(work), "of them at hand", flush=True)
    with multiprocessing.Pool(int(jobs)) as pool:
        out = pool.map(one, work, chunksize=1)
    pathlib.Path(found).write_bytes(pickle.dumps(out))
    print(sum(r["number"] for r in out), "codas,", sum(r["lost"] for r in out), "lost")


def meetings(found):
    """Encounters as in listeners.py. Of its rules only the one about the hunting whales is left: pulses in a quarter of them"""
    out = []
    for r in sorted((r for r in pickle.loads(pathlib.Path(found).read_bytes()) if r["number"]), key=lambda r: r["recording"]):
        if out and listeners.when(r) - listeners.when(out[-1][-1]) < 6 * 3600:
            out[-1].append(r)
        else:
            out.append([r])
    total = lambda g, k: sum(r[k] for r in g)
    for g in out:
        print(
            f"{g[0]['recorder']} {g[0]['recording']}: {len(g)} recordings, {total(g, 'number')} codas, {total(g, 'clear')} of {total(g, 'whales')} hunting whales with clear pulses"
        )
    return [g for g in out if total(g, "clear") >= listeners.PULSES * total(g, "whales") > 0]


def moved(found):
    some = meetings(found)
    a, b = listeners.pauses(some, "codas")[1:], listeners.paces(some, "codas")[1:]
    n, k = a[:, :, 2].sum(1), b[:, :, 1].sum(1)
    print(
        f"{len(some)} encounters count. At moved times {n.mean():.0f} pairs (SD {n.std():.0f}), {100 * a[:, :, 0].sum() / n.sum():.1f}% of them pause, {k.mean():.0f} bouts"
    )
    print(f"SD of the moves: pause {hush.excess(a, a)[0].std():.4f}, log pace {pace_of.excess(b, b)[0].std():.4f}")


def real(found):
    some = meetings(found)
    for name, back in (("codas", False), ("codas before", True)):
        print("after a coda" if not back else "before it, where nobody can react")
        a, b = listeners.pauses(some, name), listeners.paces(some, "codas", back)
        v = hush.show("  pause", a[0], a[1:])
        x, p, half, _ = pace_of.verdict(b[0], b[1:])
        n = b[0].sum(0)
        print(
            f"  pace: {int(n[1])} bouts, {int(n[2])} pairs, {(b[0][:, 1] > 0).sum()} encounters; change {x:+.4f} (95% {x - half:+.4f} to {x + half:+.4f}), p {p:.4f}"
        )
        if not back:
            word = lambda x, half, p, small: (
                "a change" if p <= 0.05 and half < abs(x) else "no change larger than the limit" if p > 0.05 and abs(x) + half <= small else "open"
            )
            print(f"  read by the limits of the plan: pause (8 points) {word(v['x'], v['half'], v['p'], hush.SMALL)}, pace (4%) {word(x, half, p, 0.04)}")
            print(
                f"  hunting listeners at the codas {int(a[0][:, 2].sum())}, at moved times {a[1:, :, 2].sum(1).mean():.0f} (SD {a[1:, :, 2].sum(1).std():.0f})"
            )


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "find" and len(rest) >= 4:
        find(*rest)
    elif step in ("moved", "real") and len(rest) == 1:
        {"moved": moved, "real": real}[step](*rest)
    else:
        sys.exit(__doc__)
