"""Exact conditional bound. Run with python3 -IB bound.py PATH_TO_S429C_OR_PINS."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys

import numpy as np

dep = Path(__file__).resolve().parents[1] / "hunt-design"
if not dep.is_dir():  # paired directory in a bundled export
    dep = dep.parents[2] / "hunt-design" / "experiments" / "hunt-design"
records_path = dep / "records.py"
if not records_path.is_file():
    raise SystemExit("apply the hunt-design dependency before running")
sys.path.insert(0, str(dep))
import records
import schedule

CHECK = [(3, 2, 2), (1, 1, 1), (1, 1, 1), (2, 2, 1), (2, 2, 1), (1, 1, 1), (2, 2, 0)]


def group_counts(template):
    for (tag, slot, band), events in sorted(schedule.opportunities(template, 0).items()):
        if band:
            continue
        lengths = template.tags[tag].length / 60
        common = np.ones(len(lengths), bool)
        hits = np.zeros(len(lengths), int)
        stops = 0
        for ev in events:
            if ev.slot != ev.source or not ev.actual[slot]:
                continue
            other = np.diag(ev.other).copy()
            if other.any():
                other[slot] = True
                hits += (lengths == min(lengths[other])) & other
                common &= other
                stops += 1
        if stops:
            records.require(common[slot] and max(hits[common]) <= 1, "nonbinary group")
            yield tag, stops, int(hits[slot]), int(hits[common].sum()), int(common.sum())


def laws(group):
    p = group[0]
    if len(group) == 1:
        return [("-", [1-p, p])]
    p, q = group
    result = []
    for name, both in [("L", max(0, p+q-1)), ("H", min(p, q))]:
        result.append((name, [1-p-q+both, p+q-2*both, both]))
    return result


def tail(distributions, threshold):
    mass = [1]
    for d in distributions:
        updated = [0] * (len(mass)+len(d)-1)
        for k, weight in enumerate(d):
            for j, prev in enumerate(mass):
                updated[k+j] += weight * prev
        mass = updated
    return sum(mass[threshold:]), sum(mass)


def run(source):
    choices, separate = [], []
    for day, tags, _, _ in records.read_seven(source):
        rows = list(group_counts(records.prepare(day, tags)))
        actual = (sum(row[1] for row in rows), len(rows), sum(row[2] for row in rows))
        records.require(CHECK[day] == actual, "date counts")
        print(records.PINS[day]["datekey"], " ".join(f"{t} {h}/{n}" for t, _, _, h, n in rows))
        separate.extend([[n-h, h] for _, _, _, h, n in rows])
        choices.append(laws([Fraction(h, n) for _, _, _, h, n in rows]))
    reference = tail(separate, 7)
    records.require(reference == (46112, 7560000), "independent distribution")
    print("independent %d of %d" % reference)
    scores = {}
    for parts in product(*choices):
        labels, mass = zip(*parts)
        prob, total = tail(mass, 7)
        records.require(total == 1, "date law")
        key = "".join(labels)
        scores[key] = prob
        print(key, prob)
    best = max(scores, key=scores.get)
    print("maximum", best, scores[best], float(scores[best]))


if __name__ == "__main__":
    run(sys.argv[1])
