"""Artificial repair edges and an outcome at the first forecast tick."""
import sys
import unittest
from collections import Counter
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posture

audit = posture.audit


class TestPosture(unittest.TestCase):
    @patch.object(audit, "PAIRS", [("119a", "119b", 0)])
    def test_boundaries(self):
        # Only one minute with follow-up. The forecast starts at j+1.
        j = 6000
        size = j+1901
        marks = (j-240 + 4*np.arange(40))*audit.TICK
        a = audit.old.Tag(np.full(size, 40.), np.zeros(size), marks, np.arange(40), None)
        b = audit.old.Tag(np.ones(size), np.zeros(size), np.array([], dtype=int), None, None)
        tags = {"119a": a, "119b": b}
        clocks = audit.clocks(11230, 11230)

        def one():
            case, = audit.grid(tags, clocks, Counter())
            return case

        baseline = one()
        self.assertEqual(baseline.crossing, 0)
        edges = {"119a": {j-59}, "119b": {j-259}}
        self.assertFalse(posture.jump(baseline, clocks, edges))
        self.assertTrue(posture.jump(baseline, clocks, edges | {"119b": {j-258}}))
        self.assertTrue(posture.jump(baseline, clocks, edges | {"119a": {j-50}}))
        b.p[j+1:] = 31
        b.pitch[j+1:] = -45
        b.t = np.array([(j+1)*audit.TICK])
        a.t = np.append(a.t, (j+1)*audit.TICK)
        a.pitch[j+1:] = -30
        self.assertEqual(one(), replace(baseline, crossing=j+1))
        b.p[j] = 31  # Already deep at issue. No forecast.
        self.assertEqual(list(audit.grid(tags, clocks, Counter())), [])


if __name__ == "__main__":
    unittest.main()
