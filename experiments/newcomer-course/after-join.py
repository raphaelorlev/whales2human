"""python3 after-join.py    looks at the second test after its score, without a vote"""
import numpy as np

import join
from newcomer_course import FIRST, OWN, TEST

ALL = join.cases(FIRST + TEST, "middle")
T = join.cases(TEST, "middle")

print("IF THE DISTANCES ARE WRONG, would newcomers that go to the hunters at 0.45 m/s be seen?")
real = join.place
for err in (0, 0.05, 0.1, 0.2):
    S, turn = [], []
    for seed in range(30):
        rng = np.random.default_rng(seed)
        factor = {}
        join.place = lambda x: real(x) * factor.setdefault(tuple(x.values()), 1 + err * rng.normal())             # every distance wrong by its own factor, the direction is then taken from wrong places
        W = join.cases(TEST, "middle")
        join.place = real
        key = {(c["day"], c["h"], c["depth"], tuple(c["b"])): c["d"] for c in T}
        D = []
        for c in W:
            d = key.get((c["day"], c["h"], c["depth"], tuple(c["b"])))
            if d is not None:
                turn.append(np.degrees(np.arccos(np.clip(d @ c["d"], -1, 1))))
                v = 0.8 * c["m"] + 0.45 * d + rng.normal(size=2) * np.sqrt(OWN)
                D.append(dict(c, b=(c["u"].T / (c["e"] ** 2 + OWN)) @ (c["u"] @ v + rng.normal(size=2) * c["e"])))
        S.append(join.fit(D)[0][0])
    print(f"  distances wrong by {err:.0%}: seen {np.mean(S):+.2f} m/s, direction to the hunters off by {np.median(turn):.0f} degrees in the middle")

print("ANGLE BETWEEN THE NEWCOMER'S WAY AND THE HUNTERS, speeds measured to 0.5 m/s, newcomer faster than 0.5 m/s")
for name, C in (("test", T), ("all seasons", ALL)):
    D = [c for c in C if c["e"].max() < 0.5 and np.hypot(*c["v"]) > 0.5]
    v = np.array([c["u"].T @ c["v"] / np.hypot(*c["v"]) for c in D])
    a = np.degrees(np.arccos(np.clip((v * np.array([c["d"] for c in D])).sum(1), -1, 1)))
    print(f"  {name}: {len(a)} newcomers, {len({c['day'] for c in D})} days: within 45 degrees of the hunters {(a < 45).mean():.0%} (chance 25%), 45 to 135 {((a >= 45) & (a <= 135)).mean():.0%} (50%), away from them {(a > 135).mean():.0%} (25%)")

print("WHERE THE HUNTERS ARE, seen from the newcomer, along the common way, where that way is clear")
for name, C in (("test", T), ("all seasons", ALL)):
    D = [c for c in C if np.hypot(*c["m"]) > 0.3]
    a = np.degrees(np.arccos(np.clip([c["d"] @ c["m"] / np.hypot(*c["m"]) for c in D], -1, 1)))
    print(f"  {name}: {len(a)} newcomers: ahead {(a < 45).mean():.0%} (chance 25%), beside {((a >= 45) & (a <= 135)).mean():.0%} (50%), behind {(a > 135).mean():.0%} (25%)")

print("SPEED OF NEWCOMERS over the ground, both parts measured to 0.5 m/s")
for name, C in (("test", T), ("all seasons", ALL)):
    s = [np.hypot(*c["v"]) for c in C if c["e"].max() < 0.5]
    print(f"  {name}: {len(s)} newcomers, in the middle {np.median(s):.2f} m/s, half of them {np.percentile(s, 25):.2f} to {np.percentile(s, 75):.2f}")
