"""python3 encounters.py    both planned scores with runs of dates as units in the place of days. After the scores, no vote.

@sergey-nechaev showed on #3166 that 10 and 11 September 2018 are one encounter cut by midnight UTC. A run: dates of one place at most two apart (../days-in-a-row)."""
import datetime

import drift
import line


def runs(days):
    """day name -> name of the first day of its run"""
    out, last = {}, None
    for q in sorted(set(days)):
        t = datetime.date(int(q[-8:-4]), int(q[-4:-2]), int(q[-2:]))
        first = q if last is None or last[0] != q[:-8] or (t - last[1]).days > 2 else first
        out[q], last = first, (q[:-8], t)
    return out


if __name__ == "__main__":
    for title, use in (("THE TEST", drift.TEST), ("all seasons, no test", drift.FIRST + drift.TEST)):
        F = drift.load(use)
        R = drift.rows(F)
        u = runs([r[0][:3] + r[0][-8:] for r in R])
        print(title)
        drift.say("  share by speed, days as planned", R)
        drift.say("  share by speed, runs of dates", [(u[r[0][:3] + r[0][-8:]], *r[1:]) for r in R])
        W = line.whales(F)
        u = runs([r[1] for r in W])
        for name, Q in (("days as planned", W), ("runs of dates", [(r[0], u[r[1]], *r[2:]) for r in W])):
            s, (lo, hi) = line.three(Q, 4000)[2]
            print(f"  same line, 3 days apart or more, {name:18s} {s:+.3f} ({lo:+.3f} to {hi:+.3f}), widened", " to ".join(f"{x:+.3f}" for x in line.widened(Q, s, lo, hi)[:2]) + f", {len({r[1] for r in Q})} units", flush=True)
