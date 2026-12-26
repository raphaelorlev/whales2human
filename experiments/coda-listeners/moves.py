"""The score again, without the sound

python3 moves.py make FOUND.pkl     what was counted at the real time and at each of the 999 moves, to moves-after.csv.gz, moves-before.csv.gz and moves-chance.csv.gz
python3 moves.py score              the score from these three tables. Prints score-test.txt"""

import csv
import gzip
import pathlib
import pickle
import sys

import numpy as np

import listeners

HERE = pathlib.Path(__file__).resolve().parent
KINDS = {
    "after": ("codas", False, "codas"),
    "before": ("codas before", True, "codas"),
    "chance": ("dealt", False, "dealt"),
}  # events for the pause, looking back for the pace, events for it
HEAD = ["move", "recorder", "recording", "pauses", "lost", "pairs", "codas", "change", "bouts", "paced"]


def make(found):
    some = listeners.encounters(pickle.load(open(found, "rb")))
    for kind, (name, back, paced) in KINDS.items():
        a, b = listeners.pauses(some, name), listeners.paces(some, paced, back)
        rows = []
        for m, e in zip(*np.nonzero(a.any(2) | b.any(2)), strict=True):
            x, y = a[m, e].astype(int), b[m, e]
            rows.append((m, some[e][0]["recorder"], some[e][0]["recording"], *x, f"{y[0]:.6f}".rstrip("0").rstrip("."), int(y[1]), int(y[2])))
        if kind == "after":  # encounters without any listener are there too
            rows += [(0, g[0]["recorder"], g[0]["recording"], *[0] * 7) for e, g in enumerate(some) if not (a[0, e].any() or b[0, e].any())]
        with (HERE / f"moves-{kind}.csv.gz").open("wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z:
            z.write("\n".join([",".join(HEAD), *(",".join(map(str, r)) for r in rows)]).encode() + b"\n")
        print(kind, len(rows), "rows")


def score():
    tables = {k: list(csv.DictReader(gzip.open(HERE / f"moves-{k}.csv.gz", "rt"))) for k in KINDS}
    names = sorted({(r["recorder"], r["recording"]) for r in tables["after"] if r["move"] == "0"}, key=lambda n: (n[0][:3], n[1]))
    at, counts = {n: i for i, n in enumerate(names)}, {}
    for kind, (name, back, paced) in KINDS.items():
        a, b = np.zeros((listeners.MOVES + 1, len(names), 4)), np.zeros((listeners.MOVES + 1, len(names), 3))
        for r in tables[kind]:
            i = int(r["move"]), at[r["recorder"], r["recording"]]
            a[i], b[i] = [float(r[k]) for k in ("pauses", "lost", "pairs", "codas")], [float(r[k]) for k in ("change", "bouts", "paced")]
        counts["pause", name], counts["pace", paced, back] = a, b
    listeners.pauses = lambda some, name: counts["pause", name].copy()
    listeners.paces = lambda some, name, back=False: counts["pace", name, back].copy()
    listeners.score([[{"recorder": r, "recording": s}] for r, s in names])


if __name__ == "__main__":
    make(sys.argv[2]) if sys.argv[1] == "make" else score()
