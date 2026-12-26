#!/usr/bin/env python3
"""The listeners of after-a-call counted once more with near lines left out: a conservative check, and no count of animals.

    python3 once.py listeners.csv once.csv

A whale can give two lines, its echo and a copy of that echo off the ground, up to 13.3 ms later (#2959). So of every two lines of one moment that lie 14 ms apart or less only the clearer one stays, at calls and at quiet moments alike. Nearness alone decides this. At calls pairs.csv says for every line that goes whether it stands behind the same clicks as the line that stays (one whale) or behind others (two whales). At quiet moments the clicks were not compared. Pairs that pairs.csv shows to be one whale by its clicks lose the fainter line too, however far apart they lie. Then the count of listeners.py. How many single whales stand behind the lines stays open.
"""
import csv, pathlib, sys
from collections import Counter
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; OLD = HERE.parent / "after-a-call"; sys.path[:0] = [str(OLD), str(HERE.parent / "gulf-fast-start")]
COPY, SURE = 14., 2.                              # ms, the copy off the ground; standard errors from which two lines follow the same clicks


def main(source, target):
    import listeners as L
    R = list(csv.DictReader(open(source))); told = {}; D = {}
    for r in csv.DictReader(open(HERE / "pairs.csv")):
        z = np.arctanh(float(r["likeness"])) * np.sqrt(float(r["clicks"]) - 3); told.setdefault(r["call"], []).append((float(r["low"]), float(r["high"]), "one whale" if z >= SURE else "two whales" if z <= -SURE else "open"))
    for i, r in enumerate(R):
        if r["delay"]: D.setdefault((r["encounter"], r["what"], r["moment"]), []).append(i)
    gone = {}
    for (e, what, moment), Q in D.items():
        pairs = told.get(R[Q[0]]["call"], []) if what == "bout" else []; stay = []
        for i in sorted(Q, key=lambda i: -float(R[i]["strength"])):
            d = float(R[i]["delay"]); word = lambda x: next((w for a, b, w in pairs if abs(min(d, x) - a) < .01 and abs(max(d, x) - b) < .01), "not compared")
            twin = next(((abs(d - x) <= COPY, word(x)) for x in stay if abs(d - x) <= COPY or word(x) == "one whale"), None)
            if twin: gone[i] = twin
            else: stay.append(d)
    out = {r["call"] for r in csv.DictReader(open(OLD / "looks.csv")) if r["eye"] == "not"}; used = lambda i, what: R[i]["training"] == "0" and R[i]["what"] == what and R[i]["call"] not in out and not R[i]["own_ms"]
    print("Near lines left out, a conservative check and no count of animals. How many single whales listen stays open.")
    for what, words in (("bout", "at calls"), ("quiet", "at quiet moments")):
        G = [gone[i] for i in gone if used(i, what)]; near = Counter(w for n, w in G if n); print(f"   {words} {len(G)} of {sum(used(i, what) and bool(R[i]['delay']) for i in range(len(R)))} lines go: {sum(near.values())} lie within {COPY:.0f} ms of a clearer line (by their clicks: {', '.join(f'{w} {near[w]}' for w in ('two whales', 'one whale', 'open', 'not compared') if near[w])}), {sum(not n for n, _ in G)} lie further away and stand behind the same clicks as a clearer line")
    print()
    with open(target, "w", newline="") as f: o = csv.DictWriter(f, R[0], lineterminator="\n"); o.writeheader(); o.writerows(r for i, r in enumerate(R) if i not in gone)
    L.count(str(pathlib.Path(target).resolve()))


if __name__ == "__main__": main(*sys.argv[1:3])
