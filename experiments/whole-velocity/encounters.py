"""python3 encounters.py    the planned score with whole encounters drawn in the place of days. After the score, no vote.

@sergey-nechaev found it (#3166): 10 and 11 September 2018 are one encounter cut by midnight UTC. Written anew, not from the program in that comment.
Runs: dates of one place at most two apart, as ../days-in-a-row advises. Breaks: a new encounter when no whale was tracked for so many hours."""
import datetime

import numpy as np

import velocity as V


def label(F, hours=None):
    """name of the encounter of each recording, from the times at which whales were tracked"""
    out, n, last = {}, 0, None
    for d, day, h in sorted(F, key=lambda q: (q[0][:3], q[2])):
        t = datetime.date(int(day[:4]), int(day[4:6]), int(day[6:]))
        new = last is None or last[0] != d[:3] or ((t - last[1]).days > 2 if hours is None else h - last[2] > hours)
        n, last = n + new, (d[:3], t, h)
        out[d, day, h] = n
    return out


def units(F, L):
    """cases with 'day|encounter' for a day: cases() reads the day name only to label its rows"""
    G = type(F)(F.default_factory)
    for (d, day, h), W in F.items():
        G[d, f"{day}|{L[d, day, h]}", h] = W
    X, name = V.cases(G)
    return X, np.array([x.split("|")[0] for x in name]), np.array([x.split("|")[1] for x in name])


if __name__ == "__main__":
    first, F, E = V.cases(V.load(V.FIRST))[0], V.load(V.TEST), V.load(V.FIRST + V.TEST)
    away = first[first[:, 2] == 0]
    for title, D in (("THE TEST, away from the recorder", F), ("all seasons, no test, away from the recorder", E)):
        print(title)
        for name, hours in (("days, as planned", 0), ("breaks over 3 hours", 3), ("breaks over 6 hours", 6), ("breaks over 12 hours", 12), ("breaks over 24 hours", 24), ("breaks over 48 hours", 48), ("runs of dates", None)):
            X, day, k = units(D, label(D, hours) if hours != 0 else {q: 0 for q in D})
            k = day if hours == 0 else k
            for part, use in (("", X[:, 2] == 0), ("  without days of other animals", (X[:, 2] == 0) & ~V.doubtful(day)), ("  whole velocity", X[:, 2] >= 0)):
                a, g = V.slope(X[use], k[use], V.BASE + [V.SEEN], away if part != "  whole velocity" else first)
                s, lo, hi, l2, h2 = V.interval(a, g)
                print(f"  {name:21s}{part:32s} {len(a):2d} units, heaviest {a.max() / a.sum():.0%}, worth {a.sum() ** 2 / (a ** 2).sum():.1f}: {s:+.2f} ({lo:+.2f} to {hi:+.2f}), widened {l2:+.2f} to {h2:+.2f}", flush=True)
                if hours is None and not part:
                    o = a.argmax()
                    s, lo, hi, l2, h2 = V.interval(np.delete(a, o), np.delete(g, o))
                    print(f"  {'':21s}{'  without the heaviest run':32s} {', '.join(sorted(set(day[use][k[use] == np.unique(k[use])[o]])))}: {s:+.2f} ({lo:+.2f} to {hi:+.2f}), widened {l2:+.2f} to {h2:+.2f}", flush=True)
