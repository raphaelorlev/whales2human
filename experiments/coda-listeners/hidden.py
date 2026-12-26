"""Does the finder miss codas because other whales click? Asked by @sergey-nechaev after the score. No vote.

  python3 hidden.py LIST.json OUT.txt JOBS

As in inject.py, real loud codas of the open part are added to the sound of BLE2018-384 at moments without a coda, and everything is heard again. Here we count how often an added coda is
found, by the number of hunting whales just before it. And whether the whales next to a found coda pause more often than those next to a missed one. None of them can react: the coda was not
there. A difference would be made by the finder alone."""

import json
import multiprocessing
import pathlib
import sys

import numpy as np

import inject
import listeners
from inject import CUT, DAYS, EACH, LOUDEST, RECORDER
from listeners import listen


def one(job):
    """For each added coda: was it found, how many whales hunted before it, how many of them paused, how many were lost"""
    (name, parts), some = job
    x, rate = listen.sound(parts)
    up, rng = listen.ARRAYS[RECORDER]["up"], np.random.default_rng(int(name.split(".")[1][9:15]))
    c, u = inject.hear(x)
    real = [e[0] for e in listeners.codas(c[:, 0].astype(float), c[:, 1].astype(float), u, up)]
    end, y, events = x.shape[1] / rate, x.copy(), []
    for a in np.arange(20, end - 45, (end - 65) / EACH):
        a += rng.uniform(0, 5)
        _, when, way, cut = some[rng.integers(len(some))]
        if min([abs(a - r) for r in real], default=99) < 20:
            continue
        far = some[rng.integers(len(some))]
        echo, part = far[3][0], -0.5 * abs(cut).max() / abs(far[3][0]).max()
        for late, waves in ((0.0, cut), (rng.uniform(0.04, 0.1), [part * echo] * len(cut))):
            for s, w in zip(when, waves, strict=True):
                k = int((a + s + late) * rate) - CUT[0]
                y[:, k : k + w.shape[1]] += w
        events.append((a, a + when[-1], way))
    d, v = inject.hear(y)
    again = listeners.codas(d[:, 0].astype(float), d[:, 1].astype(float), v, up)
    keep = (c[:, 1] > listeners.SNR) & (c[:, 8] < listen.far.KHZ)
    t, w, rows = c[keep, 0].astype(float), np.ascontiguousarray(u[keep], float), []
    for t0, t1, way in events:
        found = any(abs(e[0] - t0) < 0.3 and e[2] @ way > listeners.SAME for e in again)
        taken, state = [listeners.bearing(way, up)], []
        for g, m in listeners.hunters(t, w, t0):
            if g @ way < listeners.OTHER and max(listeners.bearing(g, up) @ b for b in taken) < listeners.OTHER:
                taken.append(listeners.bearing(g, up))
                state.append(listeners.after(t, w, g, m, t0, t1)[0])
        rows.append((found, len(state), state.count(1), state.count(2)))
    return rows


def main(files, out, jobs):
    work = [
        (n, parts)
        for r, n, parts in json.loads(pathlib.Path(files).read_text())
        if r == RECORDER and n.split(".")[1][:8] in DAYS and n.split(".")[1] < "20190501"
    ]
    with multiprocessing.Pool(int(jobs)) as pool:
        some = sorted((q for r in pool.map(inject.codas, work) for q in r), key=lambda q: -q[0])[:LOUDEST]
        per = pool.map(one, [(j, some) for j in work])
    q = np.array([r for rows in per for r in rows], float)
    at = np.repeat(np.arange(len(per)), [len(r) for r in per])
    found, whales, paused, lost = q.T
    say = [f"{len(work)} recordings, {len(q)} codas added, {found.mean():.0%} found again"]
    for lo, hi, name in ((0, 0, "no hunting whale before it"), (1, 1, "one"), (2, 2, "two"), (3, 99, "three or more")):
        k = (whales >= lo) & (whales <= hi)
        say.append(f"  {name}: {found[k].sum():.0f} of {k.sum()}, {found[k].mean():.0%}")
    rng = np.random.default_rng(0)
    draws = np.stack([np.bincount(rng.integers(0, len(per), len(per)), minlength=len(per))[at] for _ in range(4000)])

    def less(a, b, of_a, of_b):
        """a of of_a less b of of_b, 95% by drawing recordings"""
        s = (draws @ a) / np.maximum(draws @ of_a, 1) - (draws @ b) / np.maximum(draws @ of_b, 1)
        lo, hi = np.percentile(s, [2.5, 97.5])
        return f"{a.sum() / of_a.sum() - b.sum() / of_b.sum():+.1%} (95% {lo:+.1%} to {hi:+.1%}, by drawing recordings)"

    near, none = whales > 0, whales == 0
    say.append(f"found with a hunting whale less without: {less(found * near, found * none, near * 1.0, none * 1.0)}")
    share = (found * whales).sum() / whales.sum() / found.mean()
    say.append(f"pairs of a coda and a hunting whale that a finder like this keeps, for each 100 it would keep if whales did not matter: {100 * share:.0f}")
    say.append(f"{whales.sum():.0f} hunting whales before an added coda, {(found * whales).sum():.0f} of them where it was found")
    for name, k in (("pause", paused), ("lost", lost)):
        a, b = (found * k).sum() / (found * whales).sum(), ((1 - found) * k).sum() / ((1 - found) * whales).sum()
        say.append(
            f"  {name}: {a:.1%} where the coda was found, {b:.1%} where it was missed, difference {less(found * k, (1 - found) * k, found * whales, (1 - found) * whales)}"
        )
        say.append(f"    found less all: {less(found * k, k, found * whales, whales)}")
    pathlib.Path(out).write_text("\n".join(say) + "\n")
    print("\n".join(say))


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) == 4 else sys.exit(__doc__)
