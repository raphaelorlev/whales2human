"""What the plan reports without a vote: python3 more.py FOUND-TEST.pkl FOUND-OPEN.pkl > more.txt

The same two numbers for parts of the test, for the open and the test part together, and for both seas together. Nothing here decides anything."""

import pickle
import sys

import numpy as np
from scipy.stats import t as student

from listeners import encounters, hush, pace_of, paces, pauses

test, opened = (encounters(pickle.load(open(p, "rb"))) for p in sys.argv[1:3])
machine = lambda g: g[0]["recorder"] == "WIL2019-532" and g[0]["recording"][:8] == "20200818"
blake = lambda g: g[0]["recorder"][:3] == "BLE"
PARTS = {
    "the test part, as scored": test,
    "without WIL2019-532 of 18 August 2020, where a machine was heard": [g for g in test if not machine(g)],
    "without Blake Escarpment": [g for g in test if not blake(g)],
    "Blake Escarpment alone": [g for g in test if blake(g)],
    "the open and the test part together": opened + test,
}
for label, some in PARTS.items():
    print(label)
    a, b = pauses(some, "codas"), paces(some, "codas")
    v = hush.show("  pause", a[0], a[1:])
    x, p, half, sd = pace_of.verdict(b[0], b[1:])
    n = b[0].sum(0)
    print(
        f"  pace: {int(n[1])} bouts, {int(n[2])} pairs, {(b[0][:, 1] > 0).sum()} encounters; change {x:+.4f} (95% {x - half:+.4f} to {x + half:+.4f}), p {p:.4f}"
    )
    print(f"  hunting listeners at the codas {int(a[0][:, 2].sum())}, at moved times {a[1:, :, 2].sum(1).mean():.0f} (SD {a[1:, :, 2].sum(1).std():.0f})")
    if label.startswith("the test"):
        ours = v, int(a[0][:, 0].sum()), int(a[0][:, 2].sum()), (a[0][:, 2] > 0).sum()

v, k, n, e = ours
here, there = (
    (v["x"], v["half"] / student.ppf(0.975, e - 1)),
    (-0.009, 0.061 / student.ppf(0.975, 5)),
)  # T-2256: 71 of 451 in six encounters, -0.9 points (-7.0 to +5.2)
w = np.array([1 / here[1] ** 2, 1 / there[1] ** 2])
x, se = (w * [here[0], there[0]]).sum() / w.sum(), w.sum() ** -0.5
print(f"both seas together, by their errors: {k + 71} of {n + 451} pairs; excess {x:+.4f} (95% {x - 1.96 * se:+.4f} to {x + 1.96 * se:+.4f})")
