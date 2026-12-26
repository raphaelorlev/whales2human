"""Check filtering, assignment, future deletion and the phase integral on synthetic marks."""
import sys
from math import cos, tau
from statistics import median
from collections import Counter
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cones import MS, S, Marks, echo, nominate
from score import predict, check_prefix
from move import Cue


def artificial(offset):
    rng = np.random.default_rng(3574)
    times = [np.cumsum(rng.integers(m - 18, m + 19, 150)) * MS for m in (650, 830)]
    t = np.concatenate(times)
    angle = np.repeat([0, offset], 150)
    v = np.column_stack((np.cos(np.radians(angle)), np.sin(np.radians(angle)), np.zeros(len(t))))
    marks = Marks(t, v, angle * 10, np.arange(len(t)))
    return marks.take(t.argsort()).take(slice(0, sum(t < 90 * S)))


def integral(a, b, train, past, issued):
    """Direct refits on eight fixed orientations using augmented least squares."""
    test, latest, estimates = zip(*issued)
    i, j = np.r_[train, list(test)], np.r_[past, list(latest)]
    n = len(train)
    z = np.exp(2j * np.pi * (b.t[i] - a.t[j]) / a.pace[j])
    x = np.column_stack((np.ones(len(i)), a.trend[j], b.trend[i]))
    matrix = np.column_stack((z.real, z.imag))

    def fit(design, target, penalties):
        return design @ np.linalg.lstsq(np.vstack([design[:n], np.diag(np.sqrt(penalties))]),
                                        np.r_[target[:n], np.zeros(len(penalties))], rcond=None)[0]

    def savings(y):
        residual = y - fit(x, y, [0, 10, 10])
        update = fit(matrix - matrix[:n].mean(axis=0), residual, [50, 50])
        return (residual**2 - (residual - update)**2)[n:]

    y = np.clip((np.diff(b.t, append=90*S)[i] - b.pace[i]) / MS, -50, 50)
    for size in (2.2, 10):
        shifts = size * np.real(z * np.exp(2j * np.pi * np.arange(8)[:, None] / 8))
        for background in (np.zeros_like(y), y):
            observed = np.mean([savings(background + d) for d in shifts], axis=0)
            exact = savings(background) + size**2 * np.array(estimates)[:, 3]
            np.testing.assert_allclose(observed, exact, atol=1e-8, rtol=0)


def moved_clock():
    """Recalculate every shift using just the literal prefix through the query."""
    rng = np.random.default_rng(357400)
    for _ in range(32):
        a, b = [np.cumsum(rng.integers(565, 630, 162) * MS) for _ in range(2)]
        angle = rng.random() * tau
        for size, mode in [(0, 'zero'), (2.2, 'move'), (10, 'move'), (10, 'delay')]:
            times, inc = Cue(a, angle).apply(b, size, mode)
            original = [b[0]]
            for gap in np.diff(b):
                t = original[-1]
                u = t - 200 * MS - t/450 if mode == 'delay' else t
                seen = a[a <= u]
                shift = 0
                if len(seen) >= 6:
                    gaps = np.diff(seen[-6:])
                    period = median(gaps)
                    age = u - seen[-1]
                    if (300*MS <= period <= 1200*MS and max(abs(gaps-period))*4 <= period
                            and 30*MS <= age <= 1.25*period):
                        shift = round(size * MS * cos(tau * age / period + angle))
                original.append(t + gap + shift)
            np.testing.assert_array_equal(times, original)
            future = np.r_[a[a <= times[60]], times[60] + np.arange(1, 90) * 350 * MS]
            changed, effect = Cue(future, angle).apply(b, size, mode)
            np.testing.assert_array_equal(inc[:61], effect[:61])
            np.testing.assert_array_equal(times[:62], changed[:62])


def main():
    moved_clock()
    cut = 60 * S
    assert not list(nominate(artificial(14), cut, Counter()))
    gaps = np.arange(12) * 5_000 + 600_000
    assert echo(gaps, gaps + 1500) and not echo(gaps, gaps + 1501)
    marks = artificial(40)
    pairs = list(nominate(marks, cut, Counter()))
    assert len(pairs) == 2
    total = 0
    for a, b, train, past in pairs:
        issued = list(predict(a, b, train, past, cut))
        assert len(issued) > 0
        for i, j, values in issued:
            check_prefix(marks, cut, a, b, i, j, values)
            assert abs(values[0] + values[4] + values[6] - values[1]) < 1e-9
        integral(a, b, train, past, issued)
        total += len(issued)
    print(total, 'synthetic decisions, both directions, all checks passed')


if __name__ == '__main__':
    main()
