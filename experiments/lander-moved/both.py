"""The same whales on two landers side by side, 28 October to 16 November 2019: do both put them at one depth? See README.md.

    python3 both.py match TRACKS_384.pkl CLICKS_384 TRACKS_705.pkl CLICKS_705 both.csv.gz
    python3 both.py compare both.csv.gz verticals.json"""
import csv
import datetime as dt
import gzip
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "adeon"))
import lander                                                                                    # noqa: E402
from moved import middle                                                                         # noqa: E402

H = 868.0                       # m of water over AMAR384, and over AMAR705 as in our tracks
LISTED = 900.0                  # m over AMAR705 in its metadata at NOAA. AMAR508, 28 m from the same place, is listed at 867 m

SAME = 0.006                                                                    # s, clicks of one whale on both clocks


def when(stem):
    return dt.datetime.strptime(stem.split(".")[1], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc).timestamp()


def whales(tracks, clicks, first, last):
    x = pickle.loads(Path(tracks).read_bytes())
    out = {}
    for name in x["files"]:
        stem = name.split("/")[-1].replace(".flac", "")
        if not first <= stem.split(".")[1][:8] <= last or not x["files"][name][0]:
            continue
        with np.load(Path(clicks) / f"{stem}.npz") as q:
            new, more = lander.whales(q["d"], x["cal"], H)
        az, el = lander.azel(more["direct"], x["cal"]["up"])
        place = {(float(a), float(b)): i for i, (a, b) in enumerate(zip(az, el))}
        for w in new:
            m = np.flatnonzero(w["paired"])
            i = np.array([place[float(a), float(b)] for a, b in zip(w["raw_az"][m], w["raw_el"][m])], int)
            out.setdefault(stem, []).append(dict(t=w["t"], paired=w["paired"], d=more["direct"][i], e=more["echo"][i], g=more["delay"][i]))
    return x["cal"]["up"], out


def shift(a, b, most=90.0):
    """the shift at which most clicks fall together, their number, and that of the next best shift"""
    d = (a[:, None] - b[None]).ravel()
    d = np.sort(d[abs(d) < most])
    if len(d) < 8:
        return 0, 0, 0
    n = np.searchsorted(d, d + 2 * SAME) - np.arange(len(d))
    i = n.argmax()
    far = abs(d - d[i]) > 0.05
    return np.median(d[i:i + n[i]]), n[i], n[far].max() if far.any() else 0


def match(t1, c1, t2, c2, out):
    up1, A = whales(t1, c1, "20191028", "20191116")
    up2, B = whales(t2, c2, "20191028", "20191116")
    rows, number, clocks = [], 0, []
    for a in sorted(A):
        for b in sorted(B):
            gap = when(a) - when(b)
            if not 0 < gap < 540:
                continue
            found = []
            for i, w in enumerate(A[a]):
                for j, v in enumerate(B[b]):
                    x, y = w["t"] + gap, v["t"][v["t"] > gap - 100]
                    x = x[x < 640]
                    if len(x) >= 15 and len(y) >= 15:
                        s, n, m = shift(x, y)
                        if n >= 12 and n >= 2 * m and 49 < s < 53:               # the names of the files give the two clocks about 51 s apart
                            found.append((n, s, i, j))
            one, two = set(), set()
            for n, s, i, j in sorted(found, reverse=True):
                if i in one or j in two:
                    continue
                one.add(i), two.add(j), clocks.append(s)
                w, v = A[a][i], B[b][j]
                x, y = (w["t"] + gap - s)[w["paired"]], v["t"][v["paired"]]
                if not len(x) or not len(y):
                    continue
                p = abs(x[:, None] - y[None]).argmin(1)
                ok = np.flatnonzero(abs(x - y[p]) < SAME)
                if len(ok) < 6:
                    continue
                for q in np.unique(x[ok] // 30):
                    k = ok[x[ok] // 30 == q]
                    if len(k) >= 5:
                        rows.append([number, a, b, len(k)] + [f"{f:.4f}" for f in (*middle(w["d"][k]), *middle(w["e"][k]))] + [f"{np.median(w['g'][k]):.5f}"]
                                    + [f"{f:.4f}" for f in (*middle(v["d"][p[k]]), *middle(v["e"][p[k]]))] + [f"{np.median(v['g'][p[k]]):.5f}"])
                number += 1
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("whale recording_384 recording_705 n dx1 dy1 dz1 ex1 ey1 ez1 delay1 dx2 dy2 dz2 ex2 ey2 ez2 delay2".split())
        w.writerow(["season", "", "", ""] + [f"{v:.5f}" for v in up1] + [""] * 4 + [f"{v:.5f}" for v in up2] + [""] * 4)
        w.writerows(rows)
    print(f"{number} whales on both, clocks apart by {np.median(clocks):.2f} s ({min(clocks):.2f} to {max(clocks):.2f})")


def load(path):
    with gzip.open(path, "rt") as f:
        rows = list(csv.reader(f))[1:]
    up2 = np.array(rows[0][11:14], float)
    a = np.array([r[4:] for r in rows[1:]], float)
    whale, day = np.array([int(r[0]) for r in rows[1:]]), np.array([r[1].split(".")[1][:8] for r in rows[1:]])
    return whale, day, a, up2


def place(d, e, g, up, water=H):
    low, high = (np.degrees(np.arcsin(np.clip(v @ up, -1, 1))) for v in (d, e))
    r, z = lander.locate(low, g, water)
    return r, z, abs(high - np.degrees(np.arctan2(water + z, r))) < 5            # the check of echo_check.py


def depths(whale, a, up1, up2, most=np.inf, water=H):
    """one depth for each whale by either lander, middle of its windows"""
    r1, z1, ok1 = place(a[:, :3], a[:, 3:6], a[:, 6], up1)
    r2, z2, ok2 = place(a[:, 7:10], a[:, 10:13], a[:, 13], up2, water)
    k = ok1 & ok2 & (np.maximum(r1, r2) < most)
    return (np.array([np.median(z[k & (whale == i)]) for i in np.unique(whale[k])]) for z in (z1, z2))


def compare(path, verticals, water=H):
    whale, day, a, up2 = load(path)
    ups = json.loads(Path(verticals).read_text())
    print(f"{len(a)} windows of {len(set(whale))} whales on {len(set(day))} days. Depth by AMAR384 less depth by AMAR705, one value for each whale. Water over AMAR705 {water:.0f} m")
    first, last = "from 28 October 2019", "from 5 November 2019"
    for title, k, names in (("28 October to 4 November", day < "20191105", (("published vertical", "season"), ("that to 25 September", "to 25 September 2019"), ("its own, by echoes", first))),
                            ("from 5 November", day >= "20191105", (("published vertical", "season"), ("that of 28 October", first), ("its own, by this lander", last)))):
        print(f"{title}, {len(set(whale[k]))} whales")
        for label, name in names:
            for reach, most in (("all", np.inf), ("within 4 km", 4000), ("within 2.5 km", 2500)):
                x, y = depths(whale[k], a[k], np.array(ups[name]), up2, most, water)
                if len(x) > 3:
                    print(f"  {label:26s}{reach:15s}{len(x):4d} whales   more than 100 m apart {100 * (abs(x - y) > 100).mean():3.0f}%   half of them within {np.median(abs(x - y)):3.0f} m   middle {np.median(x - y):+4.0f} m"
                          + (f"   correlation {np.corrcoef(x, y)[0, 1]:.2f}" if len(x) > 9 else ""))


if __name__ == "__main__":
    if sys.argv[1] == "match":
        match(*sys.argv[2:7])
    else:
        compare(*sys.argv[2:4])
        print()
        compare(*sys.argv[2:4], LISTED)
