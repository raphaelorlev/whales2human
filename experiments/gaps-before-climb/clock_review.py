"""Reproduce the published clock review of T-3357. See diagnostics.md for credit."""
import argparse
import csv
import sys
from collections import defaultdict
from math import fsum
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


def swap(path):
    panels = defaultdict(dict)
    with path.open(encoding="utf-8") as stream:
        for r in csv.DictReader(stream):
            key = r["b"], int(r["t"]), r["a"]
            panels[r["panel"]][key] = (float(r["weight"]), int(r["s"]),
                                       float(r["y"])-float(r["context"]))
    p, q = panels["nominal"], panels["earlier"]
    if (len(p), len(q)) != (225, 236):
        raise ValueError("use the full case list verified by check.py")
    common = sorted(p.keys() & q.keys())

    def gain(fixed, signs):
        return fsum(w*(20*signs.get(k, fixed[k])[1]*e - 100)
                    for k, (w, _, e) in fixed.items())

    # Product difference = change of weight times mean saving, plus the converse.
    def weight_term(k):
        a, b = p[k], q[k]
        return (b[0]-a[0])*(10*(a[1]*a[2]+b[1]*b[2])-100)

    print("-3 s common and flipped", len(common), sum(p[k][1] != q[k][1] for k in common))
    print("original, swap only, shifted, undo only",
          *(f"{v:+.2f}" for v in [gain(p, p), gain(p, q), gain(q, q), gain(q, p)]))
    print("weight term", f"{fsum(map(weight_term, common)):+.2f}")


def grid(data):
    depth, marks = check.load(data)
    views = {h: check.reconstruct(depth, marks, offset=h) for h in range(-3, 4)}
    keys = sorted(set.intersection(*(set(v) for v in views.values())))
    stable = sum(len({v[k][2] > 0 for v in views.values()}) == 1 for k in keys)
    print("common keys, unchanged signs, B bouts", len(keys), stable,
          len({(k[0], views[0][k][0]) for k in keys}))
    for h, view in views.items():
        subset = {k: view[k] for k in keys}
        print("A shift (s)", h)
        check.replay(subset, "common")
        check.replay({k: v for k, v in subset.items() if k[0][:-1] != "sw15_100"}, "omit-Apr10")
        check.replay(subset, "wearers")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("D", type=Path)
    parser.add_argument("--cases", type=Path, help="the CSV already verified by check.py")
    args = parser.parse_args()
    if args.cases:
        swap(args.cases)
    grid(args.D)
