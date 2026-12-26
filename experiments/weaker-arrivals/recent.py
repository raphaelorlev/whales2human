"""Choose additional low-level peaks using only standard marks up to the decision."""
from typing import NamedTuple
import numpy as np

FS = 16_000
ANGLE = np.cos(np.pi/60)  # three degrees
GUARD = 128


class Peaks(NamedTuple):
    t: np.ndarray       # samples from clip start
    u: np.ndarray       # unit direction
    level: np.ndarray   # peak energy / local background, dB
    agreement: np.ndarray  # minimum over six pairs

    def take(self, index):
        return Peaks(*(v[index] for v in self))


def distance(times, reference):
    """Distance to the nearest reference in samples. Both arrays are sorted."""
    j = reference.searchsorted(times)
    ends = np.r_[-10**12, reference, 10**12]
    return np.minimum(times-ends[j], ends[j+1]-times)


def candidates(strong, weak):
    usable = (weak.t >= 8*FS) & (weak.t < 120*FS)
    return weak.take(usable & (distance(weak.t, strong.t) >= GUARD))


def supported_before(strong, t, u):
    # Only this direction check is past-only. The earlier duplicate screen
    # can see the next 8 ms, and the detector uses a full second of background.
    first = strong.t.searchsorted(t - 8*FS)
    last = strong.t.searchsorted(t - 1920, side='right')
    if last - first < 3:
        return False
    ids = np.flatnonzero(strong.u[first:last] @ u >= ANGLE) + first
    count, previous = 0, -10**12
    for when in strong.t[ids]:
        if when - previous >= 1920:
            count += 1
            previous = when
            if count == 3:
                return True
    return False


def recent(strong, pool):
    return np.array([supported_before(strong, t, u) for t, u in zip(pool.t, pool.u)], dtype=bool)


def separate(strong, pool, symmetric=False):
    """Optional post hoc 120 ms exclusion for added marks only."""
    keep = np.ones(len(pool.t), bool)
    for j, (t, u) in enumerate(zip(pool.t, pool.u)):
        lo = strong.t.searchsorted(t-1920)
        hi = strong.t.searchsorted(t+(1920 if symmetric else 0), side='right')
        keep[j] = not np.any(strong.u[lo:hi] @ u >= ANGLE)
    return keep


def add(strong, pool, mask):
    joined = Peaks(*(np.r_[x, y[mask]] for x, y in zip(strong, pool)))
    return joined.take(joined.t.argsort(kind='stable'))


def loudest(values, k):
    out = np.zeros(len(values), bool)
    out[np.argsort(-values, kind='stable')[:k]] = True
    return out
