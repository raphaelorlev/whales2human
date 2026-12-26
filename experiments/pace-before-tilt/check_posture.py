"""Recount via Decimal segments and a direct projection onto the forward axis."""
import csv
import hashlib
import sys
from decimal import Decimal
from math import degrees
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recount


def project(root, traces):
    path = HERE.parent / "nose-axis" / "stays.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82"):
        raise ValueError("Check stays.csv")
    with path.open() as f:
        stays = list(csv.DictReader(f))
    for key, (p, pitch) in traces.items():
        name = ("sw14_" if key.startswith("119") else "sw15_") + key
        a = loadmat(root / "S06" / (name+"prh10.mat"), variable_names=["A"])["A"]
        for row in stays:
            if row["tag"] != name or (row["drifts"] != "1" and float(row["off"]) < 20):
                continue
            start, end = [int(float(row[s])*10) for s in ("from_s", "to_s")]
            x, y, z = a[start:min(end, len(p))].T
            u, v, w = [float(row["forward_"+axis]) for axis in "xyz"]
            forward = u*x+v*y+w*z
            right = sum(float(row["right_"+axis])*r for axis, r in zip("xyz", (x, y, z)))
            up = sum(float(row["up_"+axis])*r for axis, r in zip("xyz", (x, y, z)))
            pitch[start:end] = np.arctan2(forward, np.hypot(right, up))


def verify(data, bounds):
    grid = list(recount.segments(data, Decimal("11.23"), Decimal("11.23")))
    worn, early, rows = recount.restrict(data, grid, bounds)
    print("counts", *map(len, (grid, worn, early, rows)))
    print("Brier", recount.evaluate(rows))
    dev = [r for r in rows if not r.b.startswith("091")]
    series = {}
    for r, (p, _, f, _) in zip(rows, recount.ref.forecasts(dev, rows)):
        series.setdefault(r.checks[0], []).append(int(r.fast))
        j = 10*r.sec
        pitch = data[0][r.b][1]
        low = min(degrees(sum(pitch[i-9:i+1])/10) for i in range(j-250, j+1))
        print("decision", r.b, r.sec, int(r.fast), r.tick, f"{p:.9f}", f"{f:.9f}",
              "min P %.3f prior %.3f" % (low, r.checks[-1]))
    for a, flags in sorted(series.items()):
        shifts = {tuple(flags[i:]+flags[:i]) for i in range(len(flags))}
        print("sender", a, flags, "distinct", len(shifts))
    return rows


def main(root):
    path = root / "deployments.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"):
        raise ValueError("Check S1639B")
    with path.open() as f:
        bounds = {r["tag"][-4:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                  for r in csv.DictReader(f)}
    if not __debug__:
        raise RuntimeError("Run without -O so the reader checks its source hashes")
    data = recount.ref.read(root)
    first = verify(data, bounds)
    project(root, data[0])
    verify(data, bounds)
    for row in first:
        j = row.sec*10
        trace = data[0][row.b]
        low = min(recount.ref.motion(trace, k)[2] for k in range(j-250, j+1))
        if low < -5:
            print("rejected", row.b, row.sec, "%.3f" % low)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
