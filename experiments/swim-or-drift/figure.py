"""python3 figure.py swim-or-drift.png    needs matplotlib"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from drift import *

INK, SOFT, GRID, BLUE, ORANGE, AQUA = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6", "#eb6834", "#1baf7a"
BINS = (-1, -0.5, 0.2, 0.7, 0.92, 1.001)
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID})


def speeds(R):
    """mean speed of the whales by how much they go the way of the others, where that way is clear"""
    X = np.array([r[2:] for r in R], float)
    s, m = np.hypot(X[:, 0], X[:, 1]), np.hypot(X[:, 2], X[:, 3])
    c = (X[:, :2] * X[:, 2:4]).sum(1) / np.maximum(s * m, 1e-9)
    day = np.unique([r[0] for r in R], return_inverse=True)[1]
    k = [(c >= lo) & (c < hi) & (m > 0.3) for lo, hi in zip(BINS, BINS[1:])]
    return np.array([np.average(s[q], weights=X[q, 4]) for q in k]), [(s[q], X[q, 4], day[q]) for q in k]


def job(a):
    F, seed, kw = a
    R = rows(world(F, np.random.default_rng(seed), **kw))
    x, b, _ = parts(R)
    return speeds(R)[0], b.sum() / x.sum()


if __name__ == "__main__":
    F = {k: {w: dict(v) for w, v in W.items()} for k, W in load(FIRST + TEST).items()}
    R, T = rows(F), rows(load(TEST))
    want = moments(R)
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.4), gridspec_kw=dict(width_ratios=(1.15, 1), wspace=0.28))
    x, C = np.arange(len(BINS) - 1), {}
    with Pool(4) as pool:
        for name, kw, colour in (("the water carries them", dict(water=1.0), ORANGE), ("a common direction is chosen", dict(water=0.0), AQUA)):
            p = matched(pool, F, want, 1.3, **kw)
            Z = pool.map(job, [(F, s, {**p, **kw}) for s in range(200)])
            y = np.array([z[0] for z in Z])
            a.fill_between(x, *np.nanpercentile(y, [5, 95], 0), color=colour, alpha=0.18, lw=0)
            a.plot(x, np.nanmedian(y, 0), color=colour, lw=2)
            C[name] = (np.array([z[1] for z in Z]), colour)
    y, each = speeds(R)
    rng = np.random.default_rng(0)
    for i, (s, w, day) in enumerate(each):
        u = np.unique(day)
        B = []
        for _ in range(1000):
            n = np.bincount(rng.choice(u, len(u)), minlength=day.max() + 1)[day] * w
            if n.sum():
                B.append((n * s).sum() / n.sum())
        a.plot([i, i], np.percentile(B, [2.5, 97.5]), color=BLUE, lw=2.5, alpha=0.5)
    a.plot(x, y, "o", ms=9, color=BLUE, mec="white", mew=1.5, zorder=5)
    a.set_xticks(x, ["against\nthem", "across,\nback", "across,\non", "nearly\ntheir way", "their\nway"])
    a.set_xlabel("Where a whale goes, seen from the way of the others")
    a.set_ylabel("Mean speed over the ground, m/s")
    a.set_title("On the common way real whales are no faster", loc="left", fontsize=11)
    for name, y0, colour in (("made up: the water carries them", 0.17, ORANGE), ("made up: a common direction is chosen", 0.10, AQUA), ("real whales, all seasons", 0.03, BLUE)):
        a.plot([0.43], [y0 + 0.012], "o" if colour == BLUE else "s", color=colour, ms=7, transform=a.transAxes, clip_on=False)
        a.text(0.46, y0, name, transform=a.transAxes, fontsize=9, color=SOFT)
    for name, (z, colour) in C.items():
        b.hist(z, bins=np.arange(-0.1, 0.42, 0.015), color=colour, alpha=0.55, density=True, lw=0)
        b.text(np.median(z), 21.2, "made up:\n" + ("chosen" if "chosen" in name else "carried"), ha="center", va="bottom", fontsize=9, color=SOFT)
    for y0, (name, q) in zip((-2.0, -4.4), (("planned test", interval(T)), ("all seasons", interval(R)))):
        b.plot(q[3:5], [y0, y0], color=BLUE, lw=1.2)
        b.plot(q[1:3], [y0, y0], color=BLUE, lw=5, alpha=0.4, solid_capstyle="round")
        b.plot([q[0]], [y0], "o", color=BLUE, ms=9, mec="white", mew=1.5)
        b.text(0.40, y0, f"{name} {q[0]:+.2f}", va="center", ha="right", fontsize=9)
    b.axhline(0, color=GRID, lw=1)
    b.set(ylim=(-6.2, 25.5), xlim=(-0.12, 0.41), yticks=[])
    b.set_xlabel("Part of the common velocity that comes by speed")
    b.set_title("The water alone would need +0.23", loc="left", fontsize=11)
    for q in (a, b):
        q.spines[["top", "right", "left"]].set_visible(False)
        q.grid(color=GRID, lw=0.7, axis="y" if q is a else "x")
        q.set_axisbelow(True)
        q.tick_params(length=0)
    fig.savefig(sys.argv[1], dpi=200, bbox_inches="tight", facecolor="white")
    print("speeds", y.round(2), "windows", [len(q[0]) for q in each])
