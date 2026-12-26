"""python3 flagged.py    both planned scores without the days on which other animals than sperm whales may have clicked. After the scores, no vote.

Asked for by @DenisSergeevitch on #3173. The flags are those of @lemonleks: ../whale-minutes/days.csv (T-3162), column "kind".
"other" is the flag named in the review. The second rule also leaves out days on which JASCO heard pilot whales, as ../which-animal does."""
import csv

import drift
import encounters
import line


def marked(pilots):
    out = set()
    for r in csv.DictReader(open(drift.HERE.parent / "whale-minutes" / "days.csv")):
        if r["kind"] == "other" or (pilots and float(r["jasco_pilot"] or 0) > 0):
            out.add((r["recorder"][:3].lower() + r["recorder"][-3:], r["day"]))
    return out


if __name__ == "__main__":
    runs = encounters.runs
    for title, use in (("THE TEST", drift.TEST), ("all seasons, no test", drift.FIRST + drift.TEST)):
        F = drift.load(use)
        print(title)
        for name, out in (("every day, as planned", set()), ('without days marked "other"', marked(False)), ('without days marked "other" or with pilot whales', marked(True))):
            G = {k: v for k, v in F.items() if k[:2] not in out}
            R, W = drift.rows(G), line.whales(G)
            days = sorted({(r[1].split()[0], r[1].split()[1]) for r in drift.rows(F)} & out), sorted({(r[0], r[1][len(r[0]):]) for r in line.whales(F)} & out)
            print(f"  {name}: " + ("nothing left out" if not out else f"left out of the first score {len(days[0])} days with {len({r[1] for r in drift.rows(F)}) - len({r[1] for r in R})} tracks, "
                  f"of the second {len(days[1])} days with {len(line.whales(F)) - len(W)} tracks: " + ", ".join(" ".join(q) for q in days[1])))
            u = runs([r[0] for r in R])
            for units, Q in (("days", R), ("runs of dates", [(u[r[0]], *r[1:]) for r in R])):
                s, lo, hi, l2, h2, _ = drift.interval(Q)
                print(f"    share by speed, {units:13s} {s:+.3f} ({lo:+.3f} to {hi:+.3f}), widened {l2:+.3f} to {h2:+.3f}, {len({r[1] for r in Q})} tracks, {len({r[0] for r in Q})} units. Below {drift.WATER:+.2f}: {'yes' if h2 < drift.WATER else 'NO'}", flush=True)
            u = runs([r[1] for r in W])
            for units, Q in (("days", W), ("runs of dates", [(r[0], u[r[1]], *r[2:]) for r in W])):
                s, (lo, hi) = line.three(Q, 4000)[2]
                l2, h2, _ = line.widened(Q, s, lo, hi)
                print(f"    line of the place, {units:13s} {s:+.3f} ({lo:+.3f} to {hi:+.3f}), widened {l2:+.3f} to {h2:+.3f}, {len(Q)} tracks, {len({r[1] for r in Q})} units. Below {line.LINE / 2:+.2f}: {'yes' if h2 < line.LINE / 2 else 'NO'}", flush=True)
