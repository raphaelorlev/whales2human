"""How fast is the water where the whales hunt, by the ocean model already in ../adeon/current-snapshots.csv? No whale in here.

    python3 current.py"""
import csv
from pathlib import Path

import numpy as np

for site in ("ble", "sav", "wil"):
    for cell in ("nearest", "strongest"):
        R = [r for r in csv.DictReader(open(Path(__file__).parent.parent / "adeon" / "current-snapshots.csv")) if r["site"] == site and r["cell"] == cell]
        t = []
        for d in (300, 400, 600, 800):
            v = np.array([np.hypot(float(r[f"u{d}"]), float(r[f"v{d}"])) for r in R if r[f"u{d}"] and r[f"v{d}"]]) / 100
            if len(v):
                t.append(f"{d} m: middle {np.median(v):.2f}, 99% below {np.percentile(v, 99):.2f}, fastest {v.max():.2f}")
        print(f"{site} {cell:9s} {len(R)} moments, m/s | " + " | ".join(t))
