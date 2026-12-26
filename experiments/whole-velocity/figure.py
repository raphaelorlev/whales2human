"""python3 figure.py whole-velocity.png          what neighbours add to the forecast against what the whale did, and the slope in every season. Needs matplotlib"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                                                  # noqa: E402
import numpy as np                                                                               # noqa: E402

import encounters as E                                                                           # noqa: E402
import velocity as V                                                                             # noqa: E402

INK, SOFT, GRID, BLUE, GREY = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6", "#8d8c86"
BASE = V.BASE + [V.SEEN]


def radial(F, rng=None):
    X, d = V.cases(F, rng)
    k = X[:, 2] == 0
    return X[k], d[k]


def left(X, d, first):
    P = X[:, 5:]
    return P[:, V.NOW] - P[:, BASE] @ V.fit(first, BASE, V.NOW), X[:, 0] - P[:, BASE] @ V.fit(first, BASE), X[:, 1], d


first, F = radial(V.load(V.FIRST)), V.load(V.TEST)
test = radial(F)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.5), dpi=200, gridspec_kw=dict(width_ratios=[1.15, 1]))
rng = np.random.default_rng(0)
ax.axhline(0, color=GRID, lw=1, zorder=0)
strange = [radial(F, np.random.default_rng(s)) for s in range(20)]
for (X, d), color, label in (((np.concatenate([q[0] for q in strange]), np.concatenate([q[1] for q in strange])), GREY, "whales of other days in their place"), (test, BLUE, "its neighbours")):
    x, y, w, d = left(X, d, first[0])
    cut = np.quantile(x, np.linspace(0, 1, 7))
    part, day = np.clip(np.searchsorted(cut, x, side="right") - 1, 0, 5), np.unique(d, return_inverse=True)[1]
    top, low = (np.bincount(day * 6 + part, q, (day.max() + 1) * 6).reshape(-1, 6) for q in (w * y, w))
    k = rng.integers(len(top), size=(4000, len(top)))
    lo, hi = np.nanpercentile(top[k].sum(1) / low[k].sum(1), [2.5, 97.5], axis=0)
    at = np.bincount(part, w * x) / np.bincount(part, w)
    ax.vlines(at, lo, hi, color=color, lw=2, alpha=0.45)
    ax.plot(at, top.sum(0) / low.sum(0), "o" if color == BLUE else "s", color=color, ms=8 if color == BLUE else 6, mec="white", mew=1.2, label=label)
ax.set_xlabel("What the others add to the forecast, m/s, away \u2192", color=SOFT)
ax.set_ylabel("What the whale did beyond the forecast\nwithout them, m/s, away \u2192", color=SOFT)
ax.set_title("What the others add, against what the whale did", loc="left", fontsize=11, color=INK)
ax.legend(frameon=False, labelcolor=SOFT, loc="lower right", fontsize=9)
rows = []
A, G = V.slope(*test, BASE, first[0])
X, day, run = E.units(F, E.label(F))
a, g = V.slope(X[X[:, 2] == 0], run[X[:, 2] == 0], BASE, first[0])
rows.append(("2018-2019, used for choosing", *V.crossed(V.slope, *first, BASE), GREY))
for name, dep in (("2017-2018", V.TEST[:2]), ("2019-2020", V.TEST[2:3])):
    rows.append((name, *V.slope(*radial(V.load(dep)), BASE, first[0]), BLUE))
rows += [("The planned test, by days", A, G, BLUE), ("by runs of dates", a, g, BLUE), ("without 10 and 11 Sept. 2018", np.delete(a, a.argmax()), np.delete(g, a.argmax()), BLUE)]
for n, (name, a, g, color) in enumerate(rows):
    s, lo, hi, l2, h2 = V.interval(a, g)
    print(f"{name:32s} {s:+.2f} ({lo:+.2f} to {hi:+.2f}), widened {l2:+.2f} to {h2:+.2f}")
    bx.plot([l2, h2], [-n, -n], color=color, lw=1.2, alpha=0.6)
    bx.plot([lo, hi], [-n, -n], color=color, lw=4, alpha=0.45, solid_capstyle="round")
    bx.plot(s, -n, "o", color=color, ms=9, mec="white", mew=1.5)
    bx.annotate(f"{s:+.2f}", (s, -n), xytext=(0, 9), textcoords="offset points", ha="center", color=INK, fontsize=9)
bx.set_yticks([-n for n in range(len(rows))], [r[0] for r in rows], color=INK)
bx.axvline(0, color=SOFT, lw=1)
bx.set_ylim(-len(rows) + 0.4, 0.6)
bx.set_xlabel("Slope: 0 they tell nothing, 1 all comes true", color=SOFT)
bx.set_title("Not shown: the thin lines of the test reach 0", loc="left", fontsize=11, color=INK)
for q in (ax, bx):
    q.grid(color=GRID, lw=0.6)
    q.set_axisbelow(True)
    q.tick_params(colors=SOFT, length=0)
    for s in q.spines.values():
        s.set_visible(False)
fig.text(0.01, 0.01, f"Left: {len(test[0]):,} forecasts on {len(A)} days of the test in six groups of equal size, 95% from days drawn again. Right: thick 95% from days drawn again, thin widened for few and unequal days.", fontsize=7.5, color=SOFT)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(sys.argv[1])
