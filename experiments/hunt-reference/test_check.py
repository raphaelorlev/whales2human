import itertools as it
import sys
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calendar_check as cc


class ReferenceChecks(unittest.TestCase):
    def test_eight_days(self):
        # Direct enumeration of choice labels, independently of convolution.
        scores = (-330, -240, 570)
        sums = [sum(x) for x in it.product(scores, repeat=8)]
        hit = [w for w, n in Counter(sums).items()
               if 20 * sum(v <= w for v in sums) <= len(sums)]
        allfixed = [sum(x) for x in it.product(scores[:2], repeat=8)]
        self.assertTrue(all(v in hit for v in allfixed))
        freq = Fraction(sum(x in hit for x in sums), len(sums))
        table = cc.toy()["panels"]
        self.assertEqual(freq, Fraction(table["R_tested_by_same_age"]["rate"]))
        self.assertEqual(freq, Fraction(320, 6561))
        self.assertEqual(table["F_tested_by_same_age"]["rate"], "1")
        self.assertEqual(table["F_tested_by_F"]["rate"], "9/256")

    def test_blocks(self):
        t = np.concatenate([np.arange(a, a + b + 1) for a, b in
                            [(56000., 600), (57200., 600), (59000., 1),
                             (59900., 900), (61600., 1000), (64900., 0)]])
        r = cc.extract(t, np.full(t.size, 250.))
        c = cc.calendar(r, 0, "R")
        self.assertEqual(c.blocks, (2, 2))
        self.assertEqual(len(c), 4)
        self.assertTrue((c.start[:, (0, 2, 3, 5)] == r.start[[0, 2, 3, 5]]).all())
        np.testing.assert_allclose(np.diff(c.start, axis=1),
                                   np.diff(r.start)[c.source[:, :-1]])
        self.assertEqual(len(cc.calendar(r, 0, "U")), 24)
        self.assertEqual(len(cc.calendar(r, 0, "Fblocks")), 4)

    def test_clearance(self):
        t = np.r_[np.arange(56000., 56601.), np.arange(57081., 57683.), 59000.]
        r = cc.extract(t, np.full(t.size, 250.))
        self.assertEqual(len(cc.calendar(r, 0, "F")), 2)
        r.length[1] += .0001
        self.assertEqual(len(cc.calendar(r, 0, "F")), 1)
        self.assertEqual(len(cc.calendar(r, 0, "nonoverlap")), 2)


if __name__ == "__main__":
    unittest.main()
