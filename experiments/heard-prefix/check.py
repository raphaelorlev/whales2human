"""Scalar controls for the past-only plant and the one-sided limit."""
from math import comb, cos, dist, fsum, isfinite, isclose, sin, sqrt, tau
from statistics import median
from types import SimpleNamespace


def phase(times, u):
    past = [float(t) for t in times if t <= u]
    if len(past) < 8:
        return None
    period = median(b - a for a, b in zip(past[-8:], past[-7:]))
    elapsed = u - past[-1]
    if .2 < period < 2.5 and elapsed < period:
        return tau * elapsed / period
    return None


def displaced(B, donors, size, seed):
    """Reference for synthetic trains only. Donors carry raw arrivals."""
    import numpy as np

    rng = np.random.default_rng(seed)

    def path(track):
        scale = 1 + .15 * rng.normal()
        course = tau * rng.random()

        def position(m, second):
            x, y, z = track.at[m]
            dt = 60 * track.age[m] + second - 30
            return scale*x + dt*cos(course), scale*y + dt*sin(course), z

        return position

    recorder = (0, 0, 868)
    b = path(B)
    effects = []
    for donor in donors:
        a = path(donor)
        angle = tau * rng.random()
        delays = {}
        for m in donor.at.keys() & B.at.keys():
            ends = []
            for sec in (0, 60):
                x, y = a(m, sec), b(m, sec)
                ends.append((dist(x, y) + dist(y, recorder) - dist(x, recorder)) / 1500)
            delays[m] = ends
        effects.append((donor.raw, angle, delays))

    shifts, result = [], []
    for t in B.t:
        changed = float(t) + fsum(shifts)
        result.append(changed)
        m, seconds = divmod(float(t), 60)
        for raw, angle, delays in effects:
            if m not in delays:
                continue
            start, end = delays[m]
            delay = ((60-seconds)*start + seconds*end) / 60
            phi = phase(raw, changed - delay)
            if phi is not None:
                shifts.append(size * cos(phi - angle) / 1000)
    return result


def verify(prefix, pushed):
    import numpy as np

    def lookup(clock, u):
        j = np.searchsorted(clock.beats, u, side="right") - 1
        if j < 0 or not u - clock.beats[j] < clock.beat[j]:
            return None
        return tau * (u - clock.beats[j]) / clock.beat[j]

    # Last gap replaces 0.125; the median changes from .375 to .5.
    raw = np.cumsum([0., .125, .25, .375, .375, .5, .5, .625, .75])
    end = raw[-1]
    assert phase(raw, end) == 0 and phase(raw, end + .5) is None
    assert phase(raw, end + .25) == tau/2
    for marks in (raw, np.arange(10) * .25, np.arange(10) * 2.5,
                  np.arange(-7, 1) * .2):
        clock = prefix(marks.copy())
        for t in marks:
            for u in (t, t + .25, t + .5, t + 1):
                target = phase(marks, u)
                for view in (clock, prefix(marks[marks <= u].copy())):
                    got = lookup(view, u)
                    assert got == target or (got is not None and target is not None
                                             and isclose(got, target, abs_tol=1e-12))

    B = SimpleNamespace(t=np.arange(55., 66., .625),
                        at={0: np.array([520., 140., 240.]), 1: np.array([545., 165., 255.])},
                        age={0: 1, 1: 0})
    seed = 351400
    base = np.arange(48., 67., .5)
    changed = base.copy()
    changed[base >= 62.] += .125
    for size in (1.17, 2.06):
        trains = []
        for marks in (base, changed):
            A = SimpleNamespace(raw=marks, at={0: np.array([-110., 780., 310.]),
                                               1: np.array([-160., 800., 340.])},
                                age={0: 0, 1: 2})
            expected = displaced(B, [A], size, seed)
            clock = prefix(marks.copy())
            A.beats, A.beat = clock.beats, clock.beat
            got = pushed(B, [A], size, "all", False, np.random.default_rng(seed))
            np.testing.assert_allclose(got, expected, atol=1e-11, rtol=0)
            trains.append(got)
        # L >= 0. Even accumulated shifts cannot cross 62 s before this cut.
        before = B.t + len(B.t)*size/1000 < 62
        np.testing.assert_array_equal(trains[0][before], trains[1][before])
        assert np.max(abs(trains[0] - trains[1])) > 1e-6


def calibration(amplitude_ms, estimates):
    """Use nominal amplitude. Each pair is (E, population SD), or None if failed."""
    n = misses = failed = no_limit = 0
    for pair in estimates:
        n += 1
        if pair is None or not all(isfinite(v) for v in pair):
            failed += 1
            continue
        e, sd = pair
        if sd < 0:
            raise ValueError("Negative SD")
        if e < -2 * sd:
            no_limit += 1
            continue
        misses += int(sqrt(max(0., e + 1.645 * sd) / .5) < amplitude_ms)

    def tail(k):
        return sum(comb(n, j) * 19**(n-j) for j in range(k, n+1)) / 20**n

    worst = misses + failed + no_limit
    return dict(n=n, misses=misses, failed=failed, no_limit=no_limit, worst=worst,
                p=tail(misses), p_worst=tail(worst))


if __name__ == "__main__":
    import csv
    from pathlib import Path
    from runpy import run_path

    here = Path(__file__).resolve().parent
    runner = run_path(str(here / "run.py"))
    parent = run_path(str(runner["checked_parent"]()))
    verify(runner["prefix"], parent["pushed"])
    print("Past phases, prefix invariance and synthetic displaced trains agree")
    with (here / "worlds.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    for size in (2.2, 1.25):
        for model in ("completed", "past"):
            subset = [r for r in rows if r["clock"] == model and float(r["ms"]) == size]
            assert sorted(int(r["seed"]) for r in subset) == list(range(351400, 351464))
            result = calibration(size, [(float(r["estimate"]), float(r["sd"])) for r in subset])
            print(size, model, result)
