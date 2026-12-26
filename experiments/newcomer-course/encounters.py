"""python3 encounters.py    both tests with whole encounters drawn, and turned, in the place of days and hours. No vote.

@sergey-nechaev showed on #3166 that 10 and 11 September 2018 are one encounter cut by midnight UTC. Days are then no units of their own, and
newcomers of one encounter share a course for longer than the 1.5 hours that shared one random turn in the plan.
Runs: dates of one place at most two apart (../days-in-a-row). Encounters: newcomers of one place with no break longer than so many hours."""
import datetime

import numpy as np

import join
from newcomer_course import FIRST, TEST, arrays, load, slope, widening


def runs(C):
    """number of the run of dates each case belongs to"""
    n, last, out = -1, None, {}
    for place, d in sorted({(c["day"][:3], c["day"][3:]) for c in C}):
        t = datetime.date(int(d[:4]), int(d[4:6]), int(d[6:]))
        n += last is None or place != last[0] or (t - last[1]).days > 2
        out[place + d], last = n, (place, t)
    return np.array([out[c["day"]] for c in C])


def broken(C, hours):
    order = sorted(range(len(C)), key=lambda i: (C[i]["place"], C[i]["h"]))
    out, n = np.zeros(len(C), int), -1
    for a, i in enumerate(order):
        j = order[a - 1]
        n += a == 0 or C[i]["place"] != C[j]["place"] or C[i]["h"] - C[j]["h"] > hours
        out[i] = n
    return out


def units(C):
    return (("days, as planned", np.unique([c["day"] for c in C], return_inverse=True)[1]), ("breaks over 12 hours", broken(C, 12)), ("breaks over 24 hours", broken(C, 24)),
            ("breaks over 48 hours", broken(C, 48)), ("runs of dates", runs(C)))


def way(name, C, floor=None):
    print(name)
    for what, k in units(C):
        k = np.unique(k, return_inverse=True)[1]
        g, a = (np.bincount(k, x) for x in ([c["m"] @ c["b"] for c in C], [c["m"] @ c["A"] @ c["m"] for c in C]))
        q = np.random.default_rng(1).integers(len(a), size=(4000, len(a)))
        s, (lo, hi), f = g.sum() / a.sum(), np.percentile(g[q].sum(1) / a[q].sum(1), [2.5, 97.5]), widening(a)
        p = slope([dict(c, time=t) for c, t in zip(C, k)])[1] if what[0] != "d" else slope(C)[1]
        print(f"  {what:22s} {len(a):2d} units, heaviest {a.max() / a.sum():.0%}, worth {a.sum() ** 2 / (a ** 2).sum():.1f}: slope {s:+.2f} ({lo:+.2f} to {hi:+.2f}), widened {s - f * (s - lo):+.2f} to {s + f * (hi - s):+.2f}, p {p:.4f}"
              + (" (one turn for each 1.5 hours)" if what[0] == "d" else " (one turn for each unit)"), flush=True)


def towards(name, C):
    print(name)
    for what, k in units(C):
        s, lo, hi, w = join.fit([dict(c, day=int(t)) for c, t in zip(C, k)])
        f = widening(w)
        print(f"  {what:22s} {len(w):2d} units, heaviest {w.max() / w.sum():.0%}, worth {w.sum() ** 2 / (w ** 2).sum():.1f}: towards the hunters {s[0]:+.2f} m/s ({lo:+.2f} to {hi:+.2f}), widened {s[0] - f * (s[0] - lo):+.2f} to {s[0] + f * (hi - s[0]):+.2f}", flush=True)


if __name__ == "__main__":
    way("1. THE COMMON WAY, all newcomers of the test", load(TEST))
    way("2. hunters 200 m deeper and more", load(TEST, deeper=200))
    way("2018-2019", load(FIRST))
    way("all seasons, no test", load(FIRST + TEST))
    C = load(TEST)
    k = runs(C)
    w = np.bincount(k, [c["m"] @ c["A"] @ c["m"] for c in C])
    print("heaviest run:", sorted({c["day"] for c, q in zip(C, k) if q == w.argmax()}))
    way("1. without the heaviest run", [c for c, q in zip(C, k) if q != w.argmax()])
    for t in ("middle", "nearest"):
        towards(f"3. TOWARDS THE HUNTERS, {t}, the test", join.cases(TEST, t))
        towards(f"   {t}, all seasons, no test", join.cases(FIRST + TEST, t))
