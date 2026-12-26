"""Do hunting whales follow a line of the place, such as the foot of a slope, this way or that? Then whales of different days share the line. See plan-line.md.

    python3 line.py explore     2018-2019, the season of the plan
    python3 line.py worlds      made-up whales at the hours and places of the test seasons
    python3 line.py test        2017-2018 and 2019-2020, once"""
from drift import *

APART = 72.0                    # hours: whales further apart in time are strangers
TOGETHER = 1.5                  # hours
LINE = 0.36                     # what strangers share in made-up whales that follow a line, frozen in plan-line.md. The rule asks for less than half


def whales(F, worst=WORST):
    """one row for each whale: recorder, day, hour, its direction over the ground, the direction it is seen in"""
    out = []
    for (d, day, h), W in F.items():
        by = collections.defaultdict(list)
        for v in W.values():
            for i, q in v.items():
                if q["e"].max() <= worst:
                    by[i].append(q)
        for L in by.values():
            v, u = np.mean([q["u"].T @ q["v"] for q in L], 0), np.mean([q["u"][0] for q in L], 0)
            out.append((d, d + day, h, np.arctan2(v[1], v[0]), np.arctan2(u[1], u[0])))
    return out


def likeness(R, times, lo, hi):
    """for each pair of days of one recorder: sum of cos(times x difference of direction) and number of pairs of whales, lo to hi hours apart. Every day counts as the root of its whales"""
    d, day, h, way, seen = (np.array(x) for x in zip(*R))
    days, k = np.unique(day, return_inverse=True)
    lean = np.exp(1j * times * (way - seen)).mean()                                                  # what the line of sight gives, since along and across are not measured alike
    z, w = np.exp(1j * times * way) - lean * np.exp(1j * times * seen), np.bincount(k)[k] ** -0.5
    t = abs(h[:, None] - h[None])
    g = (d[:, None] == d[None]) & (t >= lo) & (t < hi) & ~np.eye(len(h), dtype=bool)
    I = np.zeros((len(h), len(days)))
    I[np.arange(len(h)), k] = w
    return I.T @ (np.real(z[:, None] * z.conj()[None]) * g) @ I, I.T @ g.astype(float) @ I


def draw(M, N, draws=1000, seed=0):
    n = len(M)
    k = np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), size=draws).astype(float)
    pairs = lambda A: np.einsum("bi,ij,bj->b", k, A, k) - (k * k) @ np.diag(A) + k @ np.diag(A)      # a day drawn twice is no pair of days
    return M.sum() / N.sum(), np.percentile(pairs(M) / np.maximum(pairs(N), 1e-9), [2.5, 97.5])


def three(R, draws=1000):
    """same direction for whales of the same time, same line for whales of the same time, same line for strangers"""
    return [draw(*likeness(R, *a), draws) for a in ((1, 0, TOGETHER), (2, 0, TOGETHER), (2, APART, 1e6), (1, APART, 1e6))]


def widened(R, s, lo, hi):
    f = widening(np.array(list(collections.Counter(r[1] for r in R).values())) ** 0.5)
    return s - f * (s - lo), s + f * (hi - s), f


def made(R, rng, gather, line, lasts=1.5):
    """whales of one time share a direction. line: it is one of the two ways along a line of the place, else any"""
    out, now = [], {}
    for d in sorted({r[0] for r in R}):
        axis, before = rng.uniform(0, np.pi), None
        for r in sorted((r for r in R if r[0] == d), key=lambda r: r[2]):
            if before is None or rng.random() > np.exp(-(r[2] - before) / lasts):
                way = axis + np.pi * rng.integers(2) if line else rng.uniform(0, 2 * np.pi)
            before = r[2]
            out.append((*r[:3], way + rng.vonmises(0, gather), r[4]))
    return out


def one_line(job):
    R, seed, gather, line, f = job
    q = three(made(R, np.random.default_rng(seed), gather, line), 300)
    s, (lo, hi) = q[2]
    return q[0][0], q[1][0], s, s + f * (hi - s)


def report(R):
    names = ("same time, same direction", "same time, same line", "3 days apart or more, same line", "3 days apart or more, same direction")
    for name, (s, (lo, hi)) in zip(names, three(R, 4000)):
        l2, h2, _ = widened(R, s, lo, hi)
        print(f"  {name:38s} {s:+.3f} ({lo:+.3f} to {hi:+.3f}), widened {l2:+.3f} to {h2:+.3f}", flush=True)
    return h2


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "explore":
        R = whales(load(FIRST))
        print("2018-2019:", len(R), "whales,", len({r[1] for r in R}), "days")
        report(R)
    elif what == "worlds":
        R = whales(load(TEST))
        f, want = widened(R, 0, -1, 1)[2], three(R, 2)[0][0]
        print(f"the test: {len(R)} whales, {len({r[1] for r in R})} days, whales of the same time share their direction by {want:+.2f}, intervals widened by {f:.2f}")
        with Pool(4) as pool:
            for name, line in (("each time any direction", False), ("one of the two ways along a line", True)):
                g = 1.5
                for _ in range(12):
                    g *= np.clip((want / np.mean([z[0] for z in pool.map(one_line, [(R, 900 + s, g, line, f) for s in range(40)])])), 0.7, 1.4)
                Z = np.array(pool.map(one_line, [(R, s, g, line, f) for s in range(400)]))
                print(f"{name:34s} same time: direction {Z[:, 0].mean():+.2f}, line {Z[:, 1].mean():+.2f} | strangers' line {np.median(Z[:, 2]):+.3f} (90%: {np.percentile(Z[:, 2], 5):+.3f} to {np.percentile(Z[:, 2], 95):+.3f}), widened end below", ", ".join(f"{x}: {(Z[:, 3] < x).mean():.1%}" for x in (0.05, 0.10, 0.15, LINE / 2)), flush=True)
    elif what == "test":
        R = whales(load(TEST))
        print("THE TEST:", len(R), "whales,", len({r[1] for r in R}), "days")
        q = three(R, 4000)[2]
        end = widened(R, q[0], *q[1])[1]
        report(R)
        print(f"  whales that follow a line would share {LINE:+.2f}. VERDICT:", "A LINE OF THE PLACE IS RULED OUT" if end < LINE / 2 else "A LINE OF THE PLACE IS NOT RULED OUT")
        print("no vote:")
        for name, dep in (("2017-2018", TEST[:2]), ("2019-2020", TEST[2:3])):
            R = whales(load(dep))
            print(name, len(R), "whales,", len({r[1] for r in R}), "days")
            report(R)
