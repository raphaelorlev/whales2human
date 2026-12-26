"""Synthetic checks for paired_interval.py."""
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_interval.py')))
D = p['D']
Mark = p['q']['swing']['Mark']


def mark(line, start, stretch=False):
    gaps = tuple(map(D, ['.1']*3+['.2' if stretch else '.1']))
    return Mark(line, D(start), None, gaps, 'B', 'test')


class Interval(unittest.TestCase):
    def test_cutoffs(self):
        marks = [mark(5, '18.60'), mark(2, '18.69'), mark(6, '23.49', True),
                 mark(7, '23.5', True)]
        pairs = [(m, m) for m in marks] + [(marks[0], mark(8, 30, True))]
        data = np.arange(301, dtype=float)
        first, second = p['freeze']('078a', data, pairs)
        self.assertEqual((first.b.line, first.t, second.t), (2, 200, 250))
        self.assertEqual(first.history, (40, 40, 40))
        self.assertEqual((first.flag, first.rotated, second.rotated), (False, True, False))
        p['plant']([first, second], .1, .1)
        data[300] = np.nan
        self.assertEqual(len(p['freeze']('078a', data, pairs)), 1)
        later = p['later']([mark(i, t) for i, t in enumerate([20, 20.01, 25, 25.01])], 200)
        self.assertEqual([x[0] for x in later], [1, 2])

    def test_models(self):
        i = p['Issue']('078a', None, None, 200, True, (0, .25, -.25))
        h = p['radii'](i)
        np.testing.assert_allclose(h, [.5, .6, .6, .5, .5, .1, .6, .25, .35])
        values = p['metrics'](h, .5)
        np.testing.assert_allclose(values[[0, 5]], [[1, 1, 1], [0, .2, 4.2]])
        self.assertAlmostEqual(p['gain'](p['metrics'](h, .55)[:, 2]), .3)

    def test_weights(self):
        rows = [p['Row'](tag, j, False, np.array([v]))
                for j, (tag, v) in enumerate(zip(['078a', '078c', '091b'], [0, 2, 4]))]
        self.assertEqual(p['average'](rows)[0], 2.5)
        self.assertEqual(p['average'](rows, False)[0], 2)

    def test_verdict(self):
        rows = [p['Row'](str(j%3)+'00a', j, j%2 == 0, None) for j in range(20)]
        scores = [10, 9, 10, 10, 10, 10, 10, 10, 10]
        verdict = p['verdict']
        self.assertEqual(verdict(rows[:-1], scores, [1]), 'insufficient')
        self.assertEqual(verdict(rows, scores, [1]), 'candidate')
        self.assertEqual(verdict(rows, scores, [0]), 'inconclusive')
        for k in (2, 3, 6):
            copy = scores.copy()
            copy[k] = 9
            self.assertEqual(verdict(rows, copy, [1]), 'retire')


if __name__ == '__main__':
    unittest.main()
