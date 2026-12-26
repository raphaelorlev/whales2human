#!/usr/bin/env python3
"""How much does rule 2 hang on the way the spacing is read? Twelve settings on the two known recorders. The one in use is marked.

    python3 settings.py KEEP known-read.csv known-pairs.csv > settings.txt
"""
import sys
import numpy as np
import judge as J, read as r

keep, one, two = sys.argv[1:4]; C, P = J.load(one, two); curves = [r.follow(x) if len(x) >= 3 else None for d in dict.fromkeys(C["deployment"]) for x in r.load(keep, d)[1]]; i, j = P["i"], P["j"]; seen = []
print("running middle, end of the scatter, height asked   calls with a clear spacing   pairs with one, two   told apart at equal age")
for course in (61, 101):
    for end in (302, 330):
        T = np.array([[v for c in q[:3] for v in r.spacing(c, end, course)] if q else [np.nan] * 6 for q in curves]).round(2)
        for height in (3., 3.5, 4.): clear = (T[:, 1].round(1) >= height) & (np.abs(T[:, 2] - T[:, 4]) <= J.HALVES); P["clear"], P["off"] = clear[i] & clear[j], np.abs(T[i, 0] - T[j, 0]); k = J.spacings(P); seen.append(J.rule2(P)(k)); print(f"   {course * .02:.1f} ms   {(end - 50) * .02:.1f} ms   {height}  {'<- in use' if (course, end, height) == (101, 330, J.HUMP) else '         '}               {100 * clear.mean():3.0f}%                      {(P['off'][k] <= J.SAME).sum():4d} {(P['off'][k] >= J.OTHER).sum():4d}            {seen[-1]:.2f}")
print(f"All twelve: {min(seen):.2f} to {max(seen):.2f}, {np.median(seen):.2f} in the middle")
