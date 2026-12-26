"""No whale is below the sea floor. Which vertical puts fewer sounds there? No echoes needed. See README.md.

    python3 horizon.py read TRACKS.pkl CLICKS_DIR verticals.json horizon.csv
    python3 horizon.py show horizon.csv"""
import csv
import json
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "adeon"))
import lander                                                                                    # noqa: E402

UNDER = -3.0                                                                    # degrees, error of one direction allowed for
LOUD = 14.0                                                                     # dB, as for the tracks
KEYS = ("season", "to 25 September 2019", "3 to 23 October 2019", "from 28 October 2019", "from 5 November 2019")


def read(tracks, clicks, verticals, out):
    cal = pickle.loads(Path(tracks).read_bytes())["cal"]
    ups = json.loads(Path(verticals).read_text())
    rows = []
    for p in sorted(Path(clicks).glob("*.npz")):
        with np.load(p) as q:
            d = q["d"]
        if len(d) < 20:
            continue
        u = lander.directions(d, cal, LOUD)[1]
        if len(u) >= 10:
            rows.append([p.stem, p.stem.split(".")[1][:8], len(u)] + [int((np.degrees(np.arcsin(np.clip(u @ np.array(ups[k]), -1, 1))) < UNDER).sum()) for k in KEYS])
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recording day sounds season first second third fourth".split())
        w.writerows(rows)


def show(path):
    rows = list(csv.DictReader(open(path)))
    print(f"{len(rows)} recordings. Share of sounds more than 3 degrees below the horizon, mean of the recordings, by the vertical of")
    print(f"{'':20s}{'recordings':>11s}{'season':>9s}{'first':>8s}{'second':>8s}{'third':>8s}{'fourth':>8s}   recordings better by the first : by the third, by the third : by the fourth")
    for label, a, b in (("November 2018", "20181101", "20181130"), ("Dec to March", "20181201", "20190331"), ("April to June", "20190401", "20190630"), ("July, August", "20190701", "20190831"),
                        ("September", "20190901", "20190930"), ("3 and 4 October", "20191001", "20191008"), ("9 to 14 October", "20191009", "20191014"), ("15 to 23 October", "20191015", "20191027"),
                        ("28 to 31 October", "20191028", "20191031"), ("1 to 4 November", "20191101", "20191104"), ("5 to 12 November", "20191105", "20191130")):
        q = [r for r in rows if a <= r["day"] <= b]
        s = np.array([[int(r[k]) / int(r["sounds"]) for k in ("season", "first", "second", "third", "fourth")] for r in q])
        print(f"{label:20s}{len(q):11d}" + "".join(f"{100 * v:8.1f}%"[(0 if i == 0 else 1):] for i, v in enumerate(s.mean(0))) + f"   {(s[:, 1] < s[:, 3] - 0.02).sum():4d} : {(s[:, 3] < s[:, 1] - 0.02).sum()}, {(s[:, 3] < s[:, 4] - 0.02).sum():4d} : {(s[:, 4] < s[:, 3] - 0.02).sum()}")


if __name__ == "__main__":
    read(*sys.argv[2:6]) if sys.argv[1] == "read" else show(sys.argv[2])
