"""By @sergey-nechaev, after the score, no vote (https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8080443997).

Does the change of pace differ more between encounters at the real times than at moved times? Run in experiments/coda-listeners: python3 spread.py > spread.txt"""

import csv
import gzip

import numpy as np

rows = list(csv.DictReader(gzip.open("moves-after.csv.gz", "rt")))
at = {n: i for i, n in enumerate(sorted({(r["recorder"], r["recording"]) for r in rows}))}
change, bouts = np.zeros((2, 1000, len(at)))
for r in rows:
    i = int(r["move"]), at[r["recorder"], r["recording"]]
    change[i], bouts[i] = float(r["change"]), float(r["bouts"])
rest = change - bouts * change[1:].sum(0) / np.maximum(bouts[1:].sum(0), 1)  # less the usual change of the encounter
spread = lambda rest, bouts: (rest**2).sum(-1) / bouts.sum(-1)
s = spread(rest, bouts)
limit = np.quantile(s[1:], 0.95)
rng = np.random.default_rng(0)
print(f"spread per bout {s[0] ** 0.5:.3f}, at moved times {s[1:].mean() ** 0.5:.3f}, p {(1 + (s[1:] >= s[0]).sum()) / 1000:.2f}")
for part in (1, 0.5):
    for d in (0.04, 0.06, 0.08, 0.10):
        sign = rng.choice([-1, 1], rest[1:].shape) * (rng.random(rest[1:].shape) < part)
        print(
            f"{part:.0%} of the encounters change by +{d:.0%} or -{d:.0%}: found in {(spread(rest[1:] + sign * d * bouts[1:], bouts[1:]) > limit).mean():.0%}"
        )
