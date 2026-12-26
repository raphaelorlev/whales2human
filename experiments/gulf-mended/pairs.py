#!/usr/bin/env python3
"""Are two lines at one moment two whales, or one whale twice? (left open by #3117 and #3122)

    KEEP=folder python3 pairs.py      writes pairs.csv, then the count. KEEP: levels and clicks of every four minutes, read with mended.py
    python3 pairs.py count

One whale puts both echoes behind the same clicks, two whales put them behind different ones. So for every click of the 20 minutes before a bout: how clear is the echo at the delay of the one line, and how clear at the delay of the other? Their likeness over the clicks of the same half minute is above zero for one whale and below zero for two. All pairs of lines at every bout of the test, also those closer than 30 ms; empty is the likeness of the lower line and of 20 delays where no line runs.
"""
import csv, os, pathlib, sys
import numpy as np
from multiprocessing import Pool

HERE = pathlib.Path(__file__).resolve().parent; OLD = HERE.parent / "after-a-call"; sys.path[:0] = [str(OLD), str(HERE.parent / "gulf-fast-start")]
COLUMNS, HALF = "encounter call low high clicks likeness empty".split(), 30.      # s


def like(a, b, w):
    """Likeness of two rows of values over the clicks, each half minute less its own mean, and the number of clicks."""
    k = np.isfinite(a) & np.isfinite(b); u, i, n = np.unique(w[k], return_inverse=True, return_counts=True); a, b = (x[k] - (np.bincount(i, x[k]) / n)[i] for x in (a, b)); m = n[i] >= 8
    return (float((a[m] * b[m]).sum() / np.sqrt((a[m] ** 2).sum() * (b[m] ** 2).sum())), int(m.sum() - (n >= 8).sum())) if m.sum() > 50 else (np.nan, 0)


def job(a):
    import follow as f, leaving as l, listeners as L
    from score import key
    e, C = a; on, _ = L.moments(C); a0 = C[0]["clock"] - L.AROUND; long = C[-1]["clock"] + L.AROUND - a0; z = L.sound(C[0]["deployment"], a0, long); calls = L.clicks(C, a0); T = L.table(z, long, calls); nd = T[0].shape[1]; n = int(L.SIDE / l.COLUMN); t, s = z["t"], z["s"]; i = np.searchsorted(calls, t); free = np.minimum(np.abs(t - calls[np.maximum(i - 1, 0)]), np.abs(calls[np.minimum(i, len(calls) - 1)] - t)) >= .003; g = np.random.default_rng(e); o = []
    for at, _, r in on:
        k = int((at - a0) / l.COLUMN); A, N = L.scaled(*T, k - n, 2 * n); V = f.values(A, N); H = sorted(((f.after(V, h, n)["delay"], {int(q[0]): q[1] for q in h}) for h in f.listeners(A, N, n)), key=lambda x: x[0])
        if len(H) < 2: continue
        ways = np.array([d for d, _ in H]) / l.BIN; empty = [[d for d in g.integers(-1500, 1500, 4000) if np.abs(w + d - ways).min() > 80 and 80 < w + d < nd - 80][:20] for w in ways]; Y, W, Z = [], [], [[] for _ in H]
        for b in range(0, n, 60):
            ta = (k - n + b) * l.COLUMN; q = np.flatnonzero((t >= ta) & (t < ta + 300) & free); near = (t > ta - 1.2) & (t < ta + 301.2)
            if len(q) < 8: continue
            R = l.rows(z["L"], t[q], s[q], t[near], s[near], nd, 1); K = np.pad(R / np.sqrt(np.nanmean(R[:, 22:] ** 2)), ((0, 0), (1, 1)), constant_values=np.nan)
            with np.errstate(all="ignore"): R = np.nanmean(np.stack([K[:, :-2], K[:, 1:-1], K[:, 2:]]), 0)
            for j, x in enumerate((t[q] / l.COLUMN).astype(int) - (k - n)):
                d = [int(p[x] + .5) if x in p else -1 for _, p in H]; get = lambda v: R[j, v] if 0 <= v < nd else np.nan; Y.append([get(v) if v >= 0 else np.nan for v in d]); W.append(int(t[q[j]] / HALF)); [Z[m].append([get(v + u) if v >= 0 else np.nan for u in empty[m]]) for m, v in enumerate(d)]
        Y, W = np.array(Y), np.array(W); none = [np.nanmean([like(Y[:, m], np.array(Z[m])[:, u], W)[0] for u in range(len(empty[m]))]) if empty[m] else np.nan for m in range(len(H))]
        for m in range(len(H)):
            for h in range(m + 1, len(H)): c, q = like(Y[:, m], Y[:, h], W); o.append(dict(encounter=e, call=key(r), low=round(H[m][0], 4), high=round(H[h][0], 4), clicks=q, likeness=round(c, 4), empty=round(float(none[m]), 4)))
    return o


def make():
    import listeners as L
    E = [(e, C) for e, taught, C in L.encounters() if not taught]; E.sort(key=lambda x: x[1][0]["clock"] - x[1][-1]["clock"])
    with Pool(4) as p: L.write(HERE / "pairs.csv", sorted((r for o in p.imap_unordered(job, E, chunksize=1) for r in o), key=lambda r: (r["encounter"], r["call"], r["low"], r["high"])), COLUMNS)


def count():
    out = {r["call"] for r in csv.DictReader(open(OLD / "looks.csv")) if r["eye"] == "not"}; own = {(r["call"], r["delay"]) for r in csv.DictReader(open(HERE / "after-a-call" / "listeners.csv")) if r["own_ms"]}; R = [r for r in csv.DictReader(open(HERE / "pairs.csv")) if r["call"] not in out and int(r["clicks"]) and not {(r["call"], r["low"]), (r["call"], r["high"])} & own]; D = {}
    for r in R: D.setdefault(r["call"], []).append(r)
    ends = [q[int(np.argmax([float(r["high"]) - float(r["low"]) for r in q]))] for q in D.values()]; wide = [r for r in ends if float(r["high"]) - float(r["low"]) >= 30]
    def tell(Q, words):
        c, m, e = (np.array([float(r[k]) for r in Q]) for k in ("likeness", "clicks", "empty")); z = np.arctanh(c) * np.sqrt(m - 3); print(f"{words}: {len(Q)} pairs at {len({r['call'] for r in Q})} bouts. Likeness {np.median(c):+.3f} in the middle, {c.min():+.3f} to {c.max():+.3f}. Two whales, below zero by two standard errors or more: {(z <= -2).sum()}; one whale, above zero by as much: {(z >= 2).sum()}; open: {(abs(z) < 2).sum()}. Against empty delays {np.nanmedian(e):+.3f}")
    tell(wide, "Lowest and highest line of a bout, 30 ms or more apart"); print("\nAll pairs by the distance of their lines")
    for a, b in ((0, 5), (5, 14), (14, 30), (30, 100), (100, 1000)):
        Q = [r for r in R if a <= float(r["high"]) - float(r["low"]) < b]
        if Q: tell(Q, f"   {a} to {b} ms")


if __name__ == "__main__":
    if sys.argv[1:] != ["count"]: make()
    count()
