#!/usr/bin/env python3
"""Every stretch of four minutes in which the first reading found a call, read once more with the running sum mended.

    python3 calls.py FOLDER [PROCESSES]        FOLDER: a copy of ../gulf-fast-start. Its calls.csv and whole.csv are replaced

FOLDER/calls.csv, whole.csv    all calls of these stretches, columns as in collect.py. A call that both readings have keeps its published second, so that the words of the blind looks still fit
stretches.csv                  for each stretch: quarter seconds in all, those in which the old sum put the noise more than 1 dB too low or too high, the largest error in dB, calls before and now
changed.csv                    the calls that only one of the two readings has

A call found by both has its first click within 2 ms and the same number of clicks.
"""
import csv, pathlib, sys, tempfile
from multiprocessing import get_context
import numpy as np
import mended
import collect, scan, whale as w
from score import DEPTH

HERE = pathlib.Path(__file__).resolve().parent; OLD = w._energy; ERROR = []


def noise(e, n):
    """The noise as whale.clicks reads it, every quarter second."""
    b = e[:n // w.BIN * w.BIN].reshape(-1, w.BIN).max(1); hop = 1028; return np.array([np.median(b[max(0, k * hop - 4 * hop):k * hop + 4 * hop:7]) for k in range(len(b) // hop + 1)])


def both(y, n):
    """The mended sum, and a note of how far the old one was off."""
    e = mended.right(y, n); m = len(y) - 1; p, q = noise(OLD(y, n), m), noise(e, m); d = 10 * np.log10(np.maximum(p, 1e-20) / np.maximum(q, 1e-20)); ERROR.append((len(d), int((d < -1).sum()), int((d > 1).sum()), round(float(d[np.argmax(np.abs(d))]), 2))); return e


def one(job):
    dep, name, size, k = job; w._energy = both; ERROR.clear()
    with tempfile.TemporaryDirectory() as tmp:
        scan.KEEP = tmp; *_, C = scan.read(job)
        if isinstance(C, str): return job, C, None
        return job, ERROR[0], collect.strong((pathlib.Path(tmp) / dep / f"{w.stamp(name)}_{k:02d}.npz", DEPTH[dep], C)) if C else []


def pieces(a): return a, scan.look(a)[1]


def main(folder, procs=4):
    folder = pathlib.Path(folder); T = {f: list(csv.DictReader(open(folder / f))) for f in ("calls.csv", "whole.csv")}; at = {}
    for f, R in T.items():
        for r in R: at.setdefault((r["deployment"], r["file"], int(float(r["start"]) // scan.STEP)), (f, []))[1].append(r)
    names = {(d, w.stamp(n)): (n, s) for d in sorted({k[0] for k in at}) for n, s, _ in w.recordings(d)}; J = [(d, *names[d, s], k) for d, s, k in sorted(at)]; w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); mended.right(np.ones(100, "f4"), 10); S, X, new = [], [], {f: [] for f in T}
    with get_context("fork").Pool(int(procs)) as pool:
        for i, ((dep, name, size, k), error, C) in enumerate(pool.imap(one, J)):
            if C is None: sys.exit(f"{name} {k}: {error}")
            f, old = at[dep, w.stamp(name), k]; left = list(old)
            for c in sorted(C, key=lambda c: c["start"]):
                r = dict(c, deployment=dep, file=w.stamp(name), clock=round(w.clock(name) + c["start"], 3), gaps=" ".join(f"{g:g}" for g in c["gaps"]), looked=""); m = next((q for q in left if abs(float(q["start"]) - c["start"]) < .002 and int(q["clicks"]) == c["clicks"]), None)
                if m: left.remove(m); r.update(start=m["start"], clock=m["clock"], looked=m["looked"])
                else: X.append(("in", r, (name, size)))
                new[f].append(r)
            X += [("out", r, None) for r in left]; S.append((dep, w.stamp(name), k, *error, len(old), len(C)))
            if i % 100 == 99: print(i + 1, "of", len(J), flush=True)
        L = dict(pool.imap(pieces, sorted({x[2] for x in X if x[2]})))
    for _, r, a in X:
        if a: end = r["start"] + sum(map(float, r["gaps"].split())) / 1e3; r["looked"] = int(any(p[0] <= r["start"] and end <= p[0] + p[1] for p in L[a]))
    def write(path, head, rows):
        with open(path, "w", newline="") as g: o = csv.writer(g, lineterminator="\n"); o.writerow(head); o.writerows(rows)
    for f, R in new.items(): write(folder / f, collect.COLUMNS, [[r[c] for c in collect.COLUMNS] for r in sorted(R, key=lambda r: (r["deployment"], r["file"], float(r["start"])))])
    write(HERE / "stretches.csv", "deployment file stretch quarter_seconds too_low too_high worst_db calls_before calls_now".split(), S); write(HERE / "changed.csv", ["reading", *collect.COLUMNS], [[a, *[r[c] for c in collect.COLUMNS]] for a, r, _ in sorted(X, key=lambda x: (x[0], x[1]["deployment"], x[1]["file"], float(x[1]["start"])))])
    bad = [s for s in S if s[4] + s[5]]; print(f"{len(S)} stretches, {sum(map(len, T.values()))} calls before, {sum(map(len, new.values()))} now, {sum(x[0] == 'out' for x in X)} out, {sum(x[0] == 'in' for x in X)} in\nThe old sum put the noise more than 1 dB wrong in {len(bad)} stretches: too low in {sum(s[4] for s in S) / sum(s[3] for s in S):.2%} of the time, too high in {sum(s[5] for s in S) / sum(s[3] for s in S):.2%}")


if __name__ == "__main__": main(*sys.argv[1:3])
