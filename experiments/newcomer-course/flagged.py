"""python3 flagged.py    the tests of plan.md and plan-join.md without the days on which other animals than sperm whales may have clicked. No vote.

@DenisSergeevitch asked for the same on #3173. The flags are those of @lemonleks: ../whale-minutes/days.csv (T-3162), "kind" is "other"."""
import csv

import encounters
import join
from newcomer_course import FIRST, HERE, TEST, load

other = {(r["recorder"][:3].lower() + r["recorder"][-3:], r["day"]) for r in csv.DictReader(open(HERE.parent / "whale-minutes" / "days.csv")) if r["kind"] == "other"}
OUT = {(d[:3] + day) for d, day in other}
LIMIT = join.LIMIT


def kept(C):
    return [c for c in C if c["day"] not in OUT]


if __name__ == "__main__":
    for title, use in (("THE TEST", TEST), ("all seasons, no test", FIRST + TEST)):
        C = load(use)
        gone = [c for c in C if c["day"] in OUT]
        print(f"{title}: {len(gone)} of {len(C)} newcomers left out, on " + ", ".join(sorted({c["day"] for c in gone})))
        encounters.way("1. the common way, all newcomers", kept(C))
        encounters.way("2. hunters 200 m deeper and more", kept(load(use, deeper=200)))
        for t in ("middle", "nearest"):
            encounters.towards(f"3. towards the hunters, {t}. The plan asks for a widened end below {LIMIT:+.2f}", kept(join.cases(use, t)))
