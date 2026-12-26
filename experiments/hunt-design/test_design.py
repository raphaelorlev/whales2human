import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import beside, shared, window, extract
from schedule import Event, choices, score
from power import threshold, report, tilt, wilson, distribution


class RawBoundaries(unittest.TestCase):
    def test_doubt(self):
        x = np.arange(6, dtype=float)
        self.assertEqual(len(shared(x[:5], x[:5] + 2.5)), 0)
        # A sixth pulse permits a different five-mark match, 1.5 s apart.
        np.testing.assert_equal(shared(x, x + 2.5), x[1:])
        self.assertEqual(len(shared(x, x + .1)), 6)
        self.assertEqual(len(shared(x[:5], x[:4] + .1)), 0)
        self.assertEqual(len(shared(x[:5], x[:5] * 1.004)), 0)
        self.assertEqual(beside(np.array([-60., -59.9, 0, 59.9, 60.]), [0.]).tolist(),
                         [False, True, True, True, False])

    def test_windows(self):
        t = np.array([0., 1., 2., 20.])
        z = np.array([1., 4., 2., np.nan])
        w = window(t, z, np.array([1., 2., 20., 21.]))
        np.testing.assert_equal(w, np.array([np.nan, 2., 3., 4.]))

    def test_hunt(self):
        t = np.r_[np.arange(480., 1081.), 1560.]
        w = extract(t, np.full(t.size, 200.))
        self.assertEqual(w.complete.tolist(), [True, False])
        self.assertTrue(w.alive[0, 589 - 300])
        self.assertFalse(w.alive[0, 590 - 300])
        w = extract(np.r_[0., .2, 1., 3., 1000.], np.ones(5))
        self.assertEqual(w.t.tolist(), [1., 3., 1000.])


class Scheduling(unittest.TestCase):
    def test_uniform_limited(self):
        # Two places for 800 s, two for 600 s after that and one for 500 s.
        starts = np.array([0., 1080., 2360., 3640.])
        lengths = np.array([500., 600., 800., 0.])
        u = np.array([[a, b, .5] for a in [.1, .9] for b in [.1, .9]])
        z = choices(starts, lengths, np.arange(3), u)
        self.assertEqual(len(set(map(tuple, z))), 4)
        self.assertTrue(np.all(z[:, 0] != 2))
        self.assertTrue(np.all(z[:, 3] == 3))

    def test_must_fit(self):
        with self.assertRaises(ValueError):
            choices(np.array([0., 1000.]), np.array([600., 0.]), np.array([0]), np.ones((1, 1)) / 2)

    def test_same_hunt_intersection(self):
        t = SimpleNamespace(tags={"b": SimpleNamespace(start=np.arange(4),
                                                       length=np.array([600., 720., 840., 960.]))})
        order = dict(a=np.arange(3)[None, :], b=np.arange(4)[None, :])

        def ev(i, alternatives):
            m = np.zeros((4, 4), bool)
            m[alternatives, alternatives] = True
            return Event("a", i, i, np.ones(4, bool), m)
        e = {("b", 0, 0): [ev(0, [1, 2]), ev(1, [2, 3]), ev(2, [])],
             ("b", 0, 1): [ev(0, [1]), ev(1, [3])]}
        r = score(t, e, order)
        self.assertEqual(r.possible.tolist(), [[3, 2]])
        self.assertEqual(r.hunts.tolist(), [[1, 0]])
        self.assertEqual(r.stops.tolist(), [[2, 0]])
        self.assertEqual(r.means[0, 0], -4.)
        self.assertTrue(np.isnan(r.means[0, 1]))


class Planning(unittest.TestCase):
    def test_threshold_ties(self):
        # 9 lower-or-equal draws pass. 10 fail, including ties.
        sample = np.arange(199)
        actual = np.array([8, 9, 10])
        diff = actual - np.partition(sample, 9)[9]
        p = (1 + (sample <= actual[:, None]).sum(1)) / 200
        np.testing.assert_equal(p <= .05, diff < 0)
        self.assertEqual(report(diff, 1, "shift", 0)["hits"], 1)
        self.assertEqual(threshold(np.array([2, 5, 7, 10, 20]), 10), 2)
        self.assertEqual(threshold(np.array([-2, -2, -1, -1, 0]), 10), 0)

    def test_floor_and_width(self):
        self.assertGreater(wilson(0, 500)[1], 0)
        self.assertLess(wilson(500, 500)[0], 1)
        x = np.zeros((1024, 2))
        self.assertIsNone(distribution([x], 0))
        x[0, 0] = 1.
        x[1, 1] = np.nan
        self.assertIsNotNone(distribution([x], 0))
        self.assertIsNone(distribution([x], 1))

    def test_tilt(self):
        # Equal odds on -2 and +2, target 1, new probabilities .75 and .25.
        x = np.array([[-2., 0.], [2., 0.]])
        cdf, stats = tilt([x], 1000)
        self.assertAlmostEqual(cdf[0][0], .75, places=12)
        self.assertAlmostEqual(stats["min_effective_orders"], 1.6)
        self.assertEqual(stats["status"], "unstable")
        self.assertIsNone(tilt([x], 2600)[0])


if __name__ == "__main__":
    unittest.main()
