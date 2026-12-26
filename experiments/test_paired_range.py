"""Synthetic checks for paired_range.py."""
from pathlib import Path
from contextlib import redirect_stdout
import io
import runpy
import unittest

import numpy as np

r = runpy.run_path(str(Path(__file__).with_name('paired_range.py')))
D = r['D']
Mark = r['q']['swing']['Mark']


def mark(line, start, last='.1'):
    return Mark(line, D(start), None, (D('.1'),)*3+(D(last),), 'B', '')


class TestRange(unittest.TestCase):
    def test_windows(self):
        data = np.repeat([2., 8., 3., 1., 2.], 10)
        data[0] = 102
        self.assertEqual(r['span'](data, 49), 7)
        self.assertEqual(r['span'](data, 49, means=True), 11)
        self.assertEqual(r['span'](data, 49, endpoint=True), 0)
        self.assertFalse(r['complete'](data, 48))
        data[25] = np.nan
        self.assertFalse(r['complete'](data, 49))

    def test_timing(self):
        marks = [mark(4, '10.01'), mark(3, 10), mark(5, '14.99'), mark(6, 15)]
        data = np.zeros(215)
        data[90:100], data[100:110], data[115:125] = 2, 5, 9
        with redirect_stdout(io.StringIO()):
            cases = r['freeze']('078a', list(zip(marks, marks)), data)
        self.assertEqual([(c.mark.line, c.t) for c in cases], [(3, 114), (6, 164)])
        self.assertEqual(cases[0].history, (0, 2, 3.5))
        self.assertFalse(cases[0].flag)
        self.assertEqual(r['span'](data, 164), 9)
        self.assertEqual(r['later']([mark(i, s) for i, s in enumerate(
            ('11.4', '11.41', '16.4', '16.41'))], 114), [(1, '11.41', 'B'), (2, '16.4', 'B')])

    def test_plants(self):
        c = r['Case']('078a', None, 0, True, (8, 4, 1))
        p = r['forecasts'](c, False, .75)
        np.testing.assert_equal(p, [4, 3, 3, 4, 5, 4, 1, 8, 6])
        self.assertEqual(r['plant'](p), 1)
        self.assertEqual(r['plant'](r['forecasts'](c._replace(flag=False), True, .75)), 0)

    def test_weights_and_verdict(self):
        rows = [(r['Case'](tag, None, 0, bool(i % 2), ()),
                 np.array([base, 1., 2., 2., 2., 2., 2., 1., 1.]))
                for tag, n, base in [('078a', 6, 2), ('090a', 6, 2), ('091a', 12, 5)]
                for i in range(n)]
        self.assertEqual(r['average'](rows)[0], 3)
        self.assertEqual(r['average'](rows, False)[0], 3.5)
        self.assertEqual(r['verdict'](rows, [1]), 'candidate')
        self.assertEqual(r['verdict'](rows, [0]), 'inconclusive')
        self.assertEqual(r['verdict'](rows[:12], [1]), 'insufficient')
        for _, e in rows:
            e[6] = 1
        self.assertEqual(r['verdict'](rows, [1]), 'retire')


if __name__ == '__main__':
    unittest.main()
