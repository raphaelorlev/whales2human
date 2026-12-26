"""After the score: if whales did fall silent after a row, how much of it would the comparison swallow? python3 swallowed.py

The score compares the rows with the same rows at moved times of the same recording. If whales answer, some of these moved times see an answer to another row, or to this one. Then the usual share of
pauses rises, and the difference comes out too small. Found by @abarsegov for T-3198 (#3198). Here is how often a moved time falls on an answer: a pause counts if it begins between the first click of a
row and 4 s after its last one, so each row covers that much of the recording. This takes every whale for a listener of every row, so it is a rough upper number."""

import collections
import csv
import gzip
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
AFTER, USUAL = 4, 539  # s after the row, s of a recording that the tables of T-2986 do not have

end = {}
for name in sorted((HERE.parent / "whale-minutes/recordings").glob("*.csv.gz")):
    with gzip.open(name, "rt") as f:
        end |= {(name.name[:-7], r["recording"]): float(r["seconds"]) for r in csv.DictReader(f)}
covered = collections.defaultdict(list)
with gzip.open(HERE / "callers.csv.gz", "rt") as f:
    for r in csv.DictReader(f):
        if r["echo"] == "0":
            t = r["times"].split()
            covered[r["recorder"], r["recording"]].append(float(t[-1]) - float(t[0]) + AFTER)
share = np.array([sum(v) / end.get(k, USUAL) for k, v in covered.items()])
rows = np.array([len(v) for v in covered.values()])
part = (share * rows).sum() / rows.sum()
print(f"{rows.sum()} rows in {len(rows)} recordings. A moved time sees {100 * part:.0f}% of the answers, each row the same")
print("measured difference in points and what it would be without that: " + ", ".join(f"{x:+.1f} is {x / (1 - part):+.1f}" for x in (-4.2, -0.7, 2.8, 8.0)))
