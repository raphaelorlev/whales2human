"""Asked for by a check after the score, no vote: python3 after.py > after.txt. Needs only the tables of moves.py

1. What the test could see if one coda in six is none. The gate planted a reaction to every coda
2. The score without the encounters that have a hundred codas or more but at most four whales that click long enough to be told apart. Chosen after the score"""

import csv
import gzip
import re

import numpy as np

import listeners
from moves import HERE

FALSE = 1 / 6  # 1,200 of the 6,944 codas are expected by chance
hush, pace_of = listeners.hush, listeners.pace_of


def tables():
    rows = list(csv.DictReader(gzip.open(HERE / "moves-after.csv.gz", "rt")))
    names = sorted({(r["recorder"], r["recording"]) for r in rows if r["move"] == "0"}, key=lambda n: (n[0][:3], n[1]))
    a, b = np.zeros((listeners.MOVES + 1, len(names), 4)), np.zeros((listeners.MOVES + 1, len(names), 3))
    for r in rows:
        i = int(r["move"]), names.index((r["recorder"], r["recording"]))
        a[i], b[i] = [float(r[k]) for k in ("pauses", "lost", "pairs", "codas")], [float(r[k]) for k in ("change", "bouts", "paced")]
    return names, a, b


def planted(a, b, tries=300):
    rng = np.random.default_rng(1)
    for real in (1, 1 - FALSE):
        print(f"planted after {'every coda' if real == 1 else 'five of six codas'}")
        for q in (0.05, 0.08, 0.10):
            found, more = 0, []
            for s in range(1, tries + 1):
                x = a[s].copy()
                extra = rng.binomial((x[:, 2] - x[:, 0] - x[:, 1]).astype(int), q * real)
                x[:, 0] += extra
                v = hush.verdict(x, np.delete(a[1:], s - 1, 0))
                found += v["p"] <= 0.05 and v["half"] < v["x"]
                more.append(extra.sum() / x[:, 2].sum())
            print(f"  {q:.0%} of those that would neither pause nor be lost fall silent, {np.mean(more):.1%} of all: found in {found / tries:.0%}")
        for change in (0.02, 0.04):
            found = 0
            for s in range(1, tries + 1):
                x = b[s].copy()
                x[:, 0] += change * rng.binomial(x[:, 1].astype(int), real)
                v, p, half, _ = pace_of.verdict(x, np.delete(b[1:], s - 1, 0))
                found += p <= 0.05 and half < abs(v)
            print(f"  the time between clicks {change:.0%} longer or shorter: found in {found / tries:.0%}")


names, a, b = tables()
planted(a, b)
few = set()
for line in (HERE / "gate-test.txt").read_text().splitlines():
    m = re.match(r"^(\S+)\s+(\d{8}T\d{6}Z)\s+\d+\s+(\d+)\s+\d+\s+(\d+)\s", line)
    if m and int(m[3]) >= 100 and int(m[4]) <= 4:
        few.add((m[1], m[2]))
keep = [i for i, n in enumerate(names) if n not in few]
print(f"without {len(few)} encounters with a hundred codas or more and at most four whales")
hush.show("  pause", a[0][keep], a[1:][:, keep])
x, p, half, _ = pace_of.verdict(b[0][keep], b[1:][:, keep])
print(f"  pace: {int(b[0][keep][:, 1].sum())} bouts; change {x:+.4f} (95% {x - half:+.4f} to {x + half:+.4f}), p {p:.4f}")
