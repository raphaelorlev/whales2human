"""Gate on old inputs. Fail closed before preparing a single new draw."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import PINS, prepare, read_seven, require
from schedule import identity, opportunities, score


def verify(path, show=True):
    templates, gate = [], []
    for day, tags, lines, unique in read_seven(path):
        t = prepare(day, tags)
        templates.append(t)
        s = score(t, opportunities(t, 0), identity(t))
        m, c = s.means[0]
        gate.append((s.possible[0, 0], s.stops[0, 0], s.hunts[0, 0], m))
        if show:
            print(PINS[day]["datekey"], "rows", lines, "unique", unique, "usual",
                  sum(len(r.t) for r in tags.values()), "movable",
                  [len(k) for k in t.movable.values()])
            print("  M C possible", *s.possible[0], "stops", *s.stops[0], "hunts",
                  *s.hunts[0], "minutes", repr(float(m)), repr(float(c)))
    before, stops, hunts, score_m = np.array(gate).T
    if show:
        print("total M", before.sum(), stops.sum(), hunts.sum(), score_m.mean())
    require(before.sum() == 13, "before requiring another hunt")
    require(np.array_equal(stops, [3, 1, 1, 2, 2, 1, 2]), "stops by date")
    require(hunts.sum() == 11, "distinct recipient hunts")
    means = [-9.07, -18.62, -6.50, -.87, -.66, -5.53, 1.06]
    require(np.array_equal(np.round(score_m, 2), means), "means by date")
    require(np.round(score_m.mean(), 2) == -5.74, "overall duration difference")
    if show:
        print("Reproduction gate passed.")
    return templates


if __name__ == "__main__":
    verify(sys.argv[1])
