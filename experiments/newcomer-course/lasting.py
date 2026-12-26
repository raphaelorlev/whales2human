"""New whales of the Gulf (T-3175) and a turn that lasts from the hunters to the new whale, ten minutes: how often is it hidden at the entrance and still enough?

    python3 lasting.py stretches.csv     stretches of the ships of the Gulf (ship_drift.py), for how alike neighbouring ones are

Takes every turn that family.py calls hidden at the entrance, in its three versions, and gives it to strangers in place of the hunters. After the score of
plan-ships-gulf.md, no vote"""
import re
import sys

import numpy as np

import ships_gulf as G

E, T = G.E, G.T

if __name__ == "__main__":
    for lag in T.LAGS:
        who, V = T.neighbours(sys.argv[1], lag, wrong=999)
        r = np.random.default_rng(1)
        c = [np.corrcoef(np.concatenate([V[who == i] for i in r.integers(who.max() + 1, size=who.max() + 1)]).T)[0, 1] for _ in range(4000)]
        print(f"ships, stretches {lag} s apart: {len(V)} pairs in {who.max() + 1} passages, correlation {np.corrcoef(V.T)[0, 1]:+.2f} ({np.nanpercentile(c, 2.5):+.2f} to {np.nanpercentile(c, 97.5):+.2f})")
    C = E.cases(R := E.load([E.HERE.parent / f"{x}.csv.gz" for x in E.INSIDE]))
    u = E.encounters(C, R)
    a, b = E.parts(C)
    s = a.sum() / b.sum()
    done = {}
    for f, name in (("family.txt", "pairs less than 90 degrees apart"), ("family30.txt", "pairs less than 30 degrees apart"), ("familyhalf.txt", "half of the lone pairs opposite")):
        out = []
        for m in re.finditer(r"(\d+)% of recordings, ([\d.]+) degrees a minute: .*(?:hidden at the entrance|hidden from the mean alone)", open(f).read()):
            share, v = int(m[1]) / 100, float(m[2])
            if (share, v) not in done:
                def one(r):
                    t = v * r.choice([-1, 1]) * (r.random() < share)
                    return np.array([t, t])
                done[share, v] = (T.tries(C, u, one, 1000, 41) >= s).mean()
            out.append((done[share, v], share, v))
        top = sorted(out, reverse=True)[:3]
        print(f"{name}: {len(out)} turns hidden from the mean, new whales reached at worst in " + ", ".join(f"{p:.1%} ({h:.0%} of recordings at {v})" for p, h, v in top), flush=True)
