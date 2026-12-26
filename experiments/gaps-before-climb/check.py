"""Independent T-3357 replay. Scalar windows, sorted delays and augmented least squares."""
import argparse
import csv
import hashlib
import math
import os
from bisect import bisect_left as left, bisect_right as right
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from statistics import median

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from scipy.io import loadmat
from scipy.linalg import lstsq
from scipy.stats import t as student

# centisecond offsets, analysis block, sensitivity block
VIEW = {
    "sw14_106a": (0, 1, 1), "sw14_106b": (1289800, 1, 1),
    "sw14_114a": (0, 2, 2), "sw14_114b": (428600, 2, 2),
    "sw14_119a": (0, 3, 3), "sw14_119b": (187017, 3, 3),
    "sw15_061b": (0, 4, 4), "sw15_061c": (383384, 4, 4),
    "sw15_078a": (0, 5, 3), "sw15_078b": (122422, 5, 3), "sw15_078c": (246684, 5, 3),
    "sw15_090a": (0, 6, 3), "sw15_090b": (144972, 6, 3),
    "sw15_091a": (0, 6, 3), "sw15_091b": (201147, 6, 3),
    "sw15_100a": (0, 7, 2), "sw15_100b": (275100, 7, 2),
}
# Raw 10 Hz indices, beyond the start-of-record buffer.
BAD = {"sw14_114a": [(119733, 119754)], "sw14_119b": [(10212, 10213), (28198, 28198)],
       "sw15_078a": [(39991, 39991)], "sw15_078b": [(35240, 35276)]}
M = 10**6


def verify(file, digest, text=False):
    with file.open("rb") as f:
        h = (hashlib.sha256(f.read().replace(b"\r\n", b"\n")) if text
             else hashlib.file_digest(f, "sha256"))
    if h.hexdigest() != digest:
        raise ValueError(f"{file.name} differs")


def load(d):
    folder = Path(__file__).resolve().parents[1] / "behaviour-labels"
    wear = folder / "deployments.csv"
    manifest = folder / "inputs.sha256"
    verify(wear, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    verify(manifest, "81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f", True)
    hashes = {k: v for v, k in map(str.split, manifest.read_text().splitlines())}
    with wear.open() as f:
        span = {r[0]: tuple(map(int, r[1:3])) for r in list(csv.reader(f))[1:]}
    z, marks = {}, {k: set() for k in VIEW}
    verify(d / "clall.txt", "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    with (d / "clall.txt").open(encoding="ascii") as f:
        next(f)
        for line in f:
            parts = line.split()
            tag = parts[2].strip('"')
            if tag in marks:
                tick = int(Decimal(parts[1]).scaleb(6).to_integral_value())
                if tag != "sw15_078c" or tick < 16346*M:
                    marks[tag].add(tick)
    for k in VIEW:
        file = d / "S06" / (k+"prh10.mat")
        verify(file, hashes[file.name])
        m = loadmat(file, variable_names=["p", "fs"], squeeze_me=True)
        if m["fs"] != 10:
            raise ValueError("unexpected sampling rate")
        p = m["p"].astype(float)
        on, off = span[k]
        stop = 16346 if k == "sw15_078c" else off + 11*int(k == "sw15_091a")
        z[k] = [None]*(stop+1)
        for e in range(on+31, stop+1):
            if k == "sw15_091a" and 6432 < e < 6445:
                continue
            j = 10*(e-1) - 112*int(k == "sw15_091a" and e >= 6445)
            if j+10 > min(len(p), 10*(off-30)):
                break
            if any(j <= hi+10 and j+9 >= lo-10 for lo, hi in BAD.get(k, [])):
                continue
            depth = math.fsum(p[j:j+10])/10
            if math.isfinite(depth):
                z[k][e] = depth
    return z, {k: sorted(v) for k, v in marks.items()}


def screened(a, b, strict):
    """Integer microseconds relative to A's common cutoff. Include possible echoes."""
    for edge in (-120, -90, -60, -30):
        x = [v for v in a if edge*M <= v < (edge+30)*M]
        y = b[left(b, (edge-6)*M):left(b, (edge+36)*M)]
        lag = sorted(p-q for p in x for q in y if abs(p-q) <= 6*M)
        need = max(3 if strict else 4, math.ceil(min(len(x), len(y))/(10 if strict else 5)))
        if any(lag[i+need-1]-lag[i] <= 4000 for i in range(len(lag)-need+1)):
            return True
    for i, t in enumerate(a[:-4]):
        for j in range(left(b, t-6*M), min(len(b)-4, right(b, t+6*M))):
            if all(abs((a[i+k]-b[j+k])-(a[i+k-1]-b[j+k-1])) <= 2000 for k in range(1, 5)):
                return True
    return False


def reconstruct(z, marks, offset=0, strict=False, steady=False):
    @lru_cache(None)
    def history(k, e):
        p = z[k]
        if e < 300 or e >= len(p) or (p[e] or 0) < 200:
            return None
        i = e
        while i > 0 and (p[i-1] or 0) >= 100:
            i -= 1
        if e-i < 299:
            return None
        x = marks[k]
        x = [v-e*M for v in x[left(x, (e-120)*M):left(x, e*M)]]
        if not x or x[0] >= -115*M or x[-1] < -5*M:
            return None
        medians = []
        for half in (x[:left(x, -60*M)], x[left(x, -60*M):]):
            good = [v-u for u, v in zip(half, half[1:]) if 250000 <= v-u <= 2500000]
            if len(half) < 10 or not good:
                return None
            medians.append(median(good)/M)
        gaps = [(u, v) for u, v in zip(x, x[1:]) if v-u > 2500000]
        early = sum(max(0, min(-60*M, v)-u) for u, v in gaps)
        late = sum(max(0, v-max(-60*M, u)) for u, v in gaps)
        peak = max(p[i:e+1])
        minutes = (e+1-i)/60
        features = [p[e], p[e-20]-p[e], p[e-60]-p[e], p[e-120]-p[e], p[e-299]-p[e],
                    peak, p[e]/peak, minutes, *(max(minutes-v, 0) for v in [20, 30, 40]),
                    len(x), -x[-1]/M, len(gaps), (late+early)/M, *medians]
        moving = (features[2] > 5 or features[3] > 5 or
                  min(p[e-20]-p[e-10], p[e-10]-p[e]) >= 3)
        return i, (late-early)/M, features, moving, x

    keys = {}
    for b in sorted(VIEW):
        p = z[b]
        companions = sorted(a for a in VIEW if b[:-1] == a[:-1] and a != b)
        for t in range(120, len(p), 120):
            own = history(b, t)
            if own is None or own[3]:
                continue
            for a in companions:
                diff = VIEW[a][0] + offset*100 - VIEW[b][0]
                u = (100*(t-10) - diff)//100
                donor = history(a, u)
                if donor is None or abs(donor[1]) < 2.5 or (steady and donor[3]):
                    continue
                end = u*M + diff*10000
                start = left(marks[b], end-126*M)
                y = [v-end for v in marks[b][start:left(marks[b], end+6*M)]]
                if screened(donor[4], y, strict):
                    continue
                if t+120 < len(p) and None not in p[t+1:t+121]:
                    features = own[2] + [own[1]] + donor[2] + [abs(own[2][0]-donor[2][0])]
                    keys[b, t, a] = (own[0], donor[0], donor[1], features, p[t]-p[t+120])
                break
    return keys


def replay(records, label, packet=None):
    """Refit with an explicit intercept and penalty as extra observations."""
    keys = list(records)
    group = np.array([VIEW[b][2 if label == "wearers" else 1] for b, t, a in keys])
    x = np.array([r[3] for r in records.values()])
    y = np.array([r[4] for r in records.values()])
    s = np.sign([r[2] for r in records.values()])
    blocks = sorted(set(group[s > 0]) & set(group[s < 0]))
    if len(blocks) < 2:
        print(label, "insufficient for a balanced comparison")
        return

    def fit(cols, drop=None):
        out = np.zeros(len(y))
        for test in sorted(set(group)):
            if test == drop:
                continue
            use = (group != test) & (group != drop)
            train = x[use, :cols]
            mult = Counter(group[use])
            w = np.array([1 / (len(mult)*mult[k]) for k in group[use]])
            centre = np.average(train, weights=w, axis=0)
            scale = np.sqrt(np.average((train-centre)**2, weights=w, axis=0))
            scale[scale < 1e-9] = 1
            X = np.c_[np.ones(len(y)), (x[:, :cols]-centre)/scale]
            L = np.c_[np.zeros(cols), np.eye(cols)*math.sqrt(.1)]
            beta = lstsq(np.vstack((np.sqrt(w[:, None])*X[use], L)),
                         np.r_[np.sqrt(w)*y[use], np.zeros(cols)], lapack_driver="gelsy")[0]
            out[group == test] = X[group == test] @ beta
        return out

    def avg(v, drop=None):
        return np.mean([np.mean(v[(s == h) & (group == k)])
                        for k in blocks if k != drop for h in [-1, 1]])

    bpred, c = fit(18), fit(x.shape[1])
    residual = y-c
    mse = [avg((y-p)**2) for p in (bpred, c, c+10*s, c-10*s)]
    bins = defaultdict(list)
    for i, key in enumerate(keys):
        b, t, a = key
        bins[b, a, *records[key][:2]].append(i)
    rotated = np.zeros(len(keys))
    for ids in bins.values():
        for j in range(len(ids)):
            rotated[ids] += (residual[ids] - 10*np.roll(s[ids], j))**2 / len(ids)
    print(label, "cases", len(keys), "B/context/step/reversed/shift",
          *(f"{v:.6f}" for v in [*mse, avg(rotated)]), "Z", f"{avg(s*residual):+.6f}")
    if label == "nominal" and len(blocks) > 2:
        v = [avg(s*(y-fit(x.shape[1], k)), k) for k in blocks]
        G = len(blocks)
        se = math.sqrt((G-1)/G * sum((a-np.mean(v))**2 for a in v))
        print("deletions", *(f"{a:+.6f}" for a in v))
        print("Z interval", *(f"{avg(s*residual)+q*se:.6f}"
                              for q in student.interval(.95, G-1)))
        for tag in sorted(set(k[0] for k in keys)):
            ids = [idx for idx, k in enumerate(keys) if k[0] == tag]
            gap = (residual-10*s)**2 - residual**2
            print(tag, "issues, late, B bouts, worst ordinal and excess loss",
                  len(ids), sum(s[ids] > 0), len({records[keys[i]][0] for i in ids}),
                  int(gap[ids].argmax())+1, f"{max(gap[ids]):.4f}")
    if packet is not None:
        if set(packet) != set(keys) or len(keys) != len(packet):
            raise ValueError(f"{label}: different cases")
        actual, expected = [], []
        for i, key in enumerate(keys):
            r = packet[key]
            actual.append([float(r[k]) for k in "b_start a_start s d y own context bet weight".split()])
            weight = 0 if group[i] not in blocks else 0.5/len(blocks)/sum((group == group[i]) & (s == s[i]))
            expected.append([*records[key][:2], s[i], records[key][2], y[i],
                             bpred[i], c[i], c[i]+10*s[i], weight])
        np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-8)
        print("matched, max absolute difference", f"{np.max(np.abs(np.subtract(actual, expected))):.2e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("D", type=Path)
    parser.add_argument("--cases", type=Path, help="optionally compare with the private scorer output")
    args = parser.parse_args()
    saved = defaultdict(dict)
    if args.cases:
        with args.cases.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                key = r["b"], int(r["t"]), r["a"]
                if key in saved[r["panel"]]:
                    raise ValueError("duplicate key")
                saved[r["panel"]][key] = r
    depth, clicks = load(args.D)
    for name, options in [("nominal", {}), ("earlier", dict(offset=-3)), ("later", dict(offset=3)),
                          ("strict", dict(strict=True)), ("steady", dict(steady=True)), ("wearers", {})]:
        cases = reconstruct(depth, clicks, **options)
        replay(cases, name, saved[name] if args.cases else None)
