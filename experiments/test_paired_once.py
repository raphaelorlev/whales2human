"""Synthetic checks for paired_once.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_once.py')))
Case, D, Mark = p['Case'], p['D'], p['q']['swing']['Mark']


def pair(line, start, stretch=False):
    gaps = (D('.1'), D('.1'), D('.1'), D('.11' if stretch else '.1'))
    m = Mark(line, D(start), None, gaps, 'B', '')
    return m, m


def sample():
    return [Case(tag, i, i, 200, bool(i % 2), 0., 1., 2., 3.)
            for tag, n in [('078a', 10), ('090a', 8), ('091a', 2)] for i in range(n)]


class TestOnce(unittest.TestCase):
    def test_timing(self):
        pairs = [pair(4, '20'), pair(2, '20.08', True), pair(5, '24.99'),
                 pair(6, '25'), pair(7, '30')]
        depth = np.arange(400, dtype=float)
        with redirect_stdout(StringIO()):
            rows = p['retain']('078a', pairs, depth)
            depth[215] = np.nan
            missing = p['retain']('078a', pairs[:2], depth)
        self.assertEqual([(r.b_line, r.t, r.shifted) for r in rows],
                         [(2, 214, False), (6, 264, True), (7, 314, False)])
        self.assertEqual(rows[0].c, 40)
        self.assertEqual(missing, [])
        self.assertEqual(p['history'](depth, 214, False), (40, 40, 40))

    def test_weights_and_forecasts(self):
        rows = sample()
        self.assertAlmostEqual(p['average'](rows, lambda r: r.date == '091'), 1/3)
        p['planted'](rows)
        r = rows[1]._replace(c=-.04, b=-.04)
        self.assertAlmostEqual(p['predict'](r)['primary'], .06)
        self.assertAlmostEqual(p['predict'](r, earlier=True)['primary'], .04)
        self.assertEqual(p['predict'](r)['shifted'], -.04)

    def test_verdict(self):
        rows = sample()
        s = dict(H=1, gain=.05, primary=.95, persistence=1, always=.96,
                 opposite=1, reversed=1.05, shifted=1, early_gain=.04)
        verdict = p['verdict']
        self.assertEqual(verdict(rows, s, [1]), 'candidate')
        self.assertEqual(verdict(rows[1:], s, [1]), 'insufficient')
        self.assertEqual(verdict(rows, dict(s, always=.95), [1]), 'retire')
        self.assertEqual(verdict(rows, dict(s, gain=0), [1]), 'retire')
        self.assertEqual(verdict(rows, dict(s, early_gain=.05), [1]), 'inconclusive')
        self.assertEqual(verdict(rows, s, [1, 0]), 'inconclusive')


if __name__ == '__main__':
    unittest.main()
