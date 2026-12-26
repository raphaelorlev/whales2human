"""Small examples covering overlapping histories, grouping and match boundaries."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from choose import histories
from score import Detections, expected, recovered


def enumerate_checks():
    # Three histories share the same eight marks. Count every loss arrangement.
    ix = histories(np.arange(8) * 9600)
    active = np.arange(8)
    assert ix.shape == (3, 6)
    for cuts in ([0]*8, [0,1]*4, [0,0,1,1,2,3,3,3], list(range(8))):
        group, n, found = {}, Counter(), Counter()
        for sample in product([False, True], repeat=8):
            keep = np.array(sample)
            ids = tuple(sum(keep[i] for i in active if cuts[i] == g) for g in sorted(set(cuts)))
            group[ids] = keep
            n[ids] += 1
            found[ids] += keep[ix].all(axis=1).sum()
        for ids, keep in group.items():
            assert abs(expected(cuts, keep, ix, active) - found[ids]/n[ids]) < 1e-10


def peaks(offsets, degrees):
    angle = np.radians(degrees)
    u = np.column_stack((np.cos(angle), np.sin(angle), np.zeros(len(angle))))
    return Detections(np.arange(len(angle)) * 9600 + offsets, u, np.ones(len(u)), 1.)


def main():
    enumerate_checks()
    ref = peaks(0, [0]*6)
    x = peaks([16, -16, 17, -17, 0, 0], [0, 0, 0, 0, 2.99, 3.01])
    assert recovered(np.arange(6), ref, ref).all()
    assert recovered(np.arange(6), ref, x).tolist() == [True, True, False, False, True, False]
    assert recovered(np.arange(6), ref, x, False).sum() == 4
    print('All 256 loss arrangements under each of four partitions and mark boundary checks passed')


if __name__ == '__main__':
    main()
