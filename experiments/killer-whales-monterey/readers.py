"""After the score: every encounter that counts, and what is left of both answers where the blind readers saw killer whales. python3 readers.py MINUTES key.csv ONE.csv TWO.csv OUT.csv

MINUTES is the folder with the tables. The plan asks for question 1 with the encounters that both readers take for killer whales, and says that a no rules out a loss of half of the clicking only if six
in ten of the encounters are killer whales, each weighted with what is expected of it. OUT.csv gets what was expected and heard in each encounter."""

import csv
import datetime
import sys

import numpy as np
import silence as s
import tables


def main(scan, key, first_reader, second_reader, out):
    z = tables.read(scan)
    m, first = s.Minutes(z), datetime.datetime.fromisoformat(z["first"])
    with open(key) as f:
        shown = {r["row"]: [int((datetime.datetime.fromisoformat(r[k]) - first).total_seconds() // 60) for k in ("first window", "second", "third")] for r in csv.DictReader(f) if r["kind"] == "encounter"}
    minute = {row: v[2] + 1 for row, v in shown.items()}
    said = dict.fromkeys(sorted(minute.values()), "")
    for name in (first_reader, second_reader):
        with open(name) as f:
            for r in csv.DictReader(f):
                if r["row"] in minute:
                    said[minute[r["row"]]] += r["answer"]
    t = np.array(list(said))
    both, one, no = (np.array([letters.count("K") == k for letters in said.values()]) for k in (2, 1, 0))
    print(f"{len(t)} encounters count for one of the questions. Killer whales seen by both readers in {both.sum()}, by one in {one.sum()}, by none in {no.sum()}")
    print(f"A reader wrote that there are no killer whales in {sum('N' in v for v in said.values())}. In all others that not both saw, at least one could not tell")
    cells = [[f"{first + datetime.timedelta(minutes=int(k)):%Y-%m-%d %H:%M}", v, int((z["whale"][k - 180 : k] == 1).sum())] for k, v in said.items()]
    for q, (shift, long) in s.QUESTIONS.items():
        sticks = s.Yardsticks(m, long, shift=shift)
        ok, got, want, *_ = sticks(t + shift)
        for row, *v in zip(cells, ok, got, want):
            row += [int(v[1]), f"{v[2]:.1f}"] if v[0] else ["", ""]
        most = np.sort(want[ok])[::-1]
        print(f"{q}: the eight encounters with most of it hold {100 * most[:8].sum() / most.sum():.0f}% of the clicking expected")
        for words, k in (("all", both | one | no), ("seen by both", both), ("seen by one at least", both | one), ("seen by none", no)):
            print(f"  {words:22s}{100 * want[ok & k].sum() / most.sum():4.0f}% of what is expected. {s.line(s.compare(m, t[k], shift, long, sticks))}")
    clicks = {v[2] + 1 for v in shown.values() if (z["whale"][v] == 1).any()}
    sums = [sum(float(row[4] or 0) for k, row in zip(said, cells) if k in some) for some in (clicks, said)]
    print(f"Sperm whales click in a minute of a pictured alarm in {len(clicks)} encounters, of which both readers saw {sum(said[k] == 'KK' for k in clicks)}. They hold {100 * sums[0] / sums[1]:.0f}% of the clicking expected after the call")
    whale = z["whale"].reshape(-1, s.DAY)
    share = (whale == 1).sum(1) / np.maximum((whale >= 0).sum(1), 1)
    for words, x in (("All alarms of killer whales", z["orca_call"]), ("Those that count", m.orca)):
        i = np.unique(x // s.TICK)
        print(f"{words}: {(z['whale'][i] == 1).sum()} of {len(i)} minutes hold a sperm whale, {share[i // s.DAY].sum():.0f} by the share of such minutes on the same days")
    with open(out, "w", newline="") as f:
        lines = csv.writer(f, lineterminator="\n")
        lines.writerow(["certain_utc", "readers", "whale_minutes_3_hours_before", "heard_hour_after", "expected_hour_after", "heard_2_hours_around", "expected_2_hours_around"])
        lines.writerows(cells)


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) == 6 else sys.exit(__doc__)
