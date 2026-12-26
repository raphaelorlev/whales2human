#!/usr/bin/env python3
"""Every pair behind rule 2 with the group it falls in, and a reason for each one that speaks against us. The reasons were set after the count.

    python3 explain.py test-read.csv test-pairs.csv test-second-read.csv every-pair-explained.csv > explain.txt
"""
import csv, datetime, sys
from collections import Counter
import numpy as np
import judge as J

WORDS = {"one, alike": "one voice, one place: as we had expected", "one, unsteady": "one voice, but the echo of one of the two calls is not even like itself (steady below .3)", "one, late": "one voice, but 10 s or more apart: the whale has moved on, or its echo has changed",
         "one, open": "one voice, two places: we do not know why", "two, apart": "two voices, two places: as we had expected", "two, one place": "two voices, one place: two whales side by side, or one that has turned", "two, half": "two voices, and the echoes are half alike (.15 to .25)", "two, judge": "the spacings differ, but the rows of pulses are alike (.3 or more): the judge may have misread one whale"}


def group(C, P, q):
    a, late, low = P["alike"][q], P["apart"][q] >= 10, min(C["steady"][P["i"][q]], C["steady"][P["j"][q]]) < J.STEADY
    if P["off"][q] <= J.SAME: return "one, alike" if a >= J.ALIKE else "one, unsteady" if low else "one, late" if late else "one, open"
    return "two, apart" if a < J.UNLIKE else "two, judge" if P["row"][q] >= .3 else "two, one place" if a >= J.ALIKE else "two, half"


if __name__ == "__main__":
    C, P = J.load(*sys.argv[1:3]); D = {(r["deployment"], r["clock"]): float(r["spacing"]) for r in csv.DictReader(open(sys.argv[3])) if r["spacing"]}; clock = {}; at = 0; n = Counter(); agree = Counter()
    for r in csv.DictReader(open(sys.argv[1])): clock[at] = r["deployment"], r["clock"], r["recording"], r["start"]; at += 1
    w = csv.writer(open(sys.argv[4], "w", newline=""), lineterminator="\n"); w.writerow("deployment recording first_call_s time_utc apart_s spacing_first spacing_second likeness row steady_first steady_second level_first level_second second_reader_first second_reader_second group reason".split())
    for q in sorted(J.spacings(P), key=lambda q: (P["off"][q] >= J.OTHER, -P["alike"][q])):
        i, j = P["i"][q], P["j"][q]; g = group(C, P, q); d = [D.get(clock[c][:2], np.nan) for c in (i, j)]; n[g] += 1; agree[g] += all(abs(x - C["spacing"][c]) <= .1 for x, c in zip(d, (i, j)))
        w.writerow([clock[i][0], clock[i][2], clock[i][3], f"{datetime.datetime.fromtimestamp(C['clock'][i], datetime.timezone.utc):%Y-%m-%d %H:%M:%S}", P["apart"][q], C["spacing"][i], C["spacing"][j], P["alike"][q], P["row"][q], C["steady"][i], C["steady"][j], C["level"][i], C["level"][j], *d, g, WORDS[g]])
    print(f"{sum(n.values())} pairs up to 20 s apart with two clear spacings\n\n group            pairs   both spacings confirmed by the second reader")
    for g in WORDS: print(f" {g:15s} {n[g]:5d}   {agree[g]:5d}      {WORDS[g]}")
