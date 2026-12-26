"""python3 figure.py newcomer-course.png    needs matplotlib"""
import csv
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from newcomer_course import FIRST, HERE, TEST, load, slope, widening

INK, SOFT, GRID, BLUE, ORANGE, GREY = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6", "#eb6834", "#a3a19a"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID})


def interval(C):
    s = slope(C, 200)[0]
    day = np.unique([c["day"] for c in C], return_inverse=True)[1]
    g, a = (np.bincount(day, x) for x in ([c["m"] @ c["b"] for c in C], [c["m"] @ c["A"] @ c["m"] for c in C]))
    k = np.random.default_rng(1).integers(len(a), size=(4000, len(a)))
    lo, hi = np.percentile(g[k].sum(1) / a[k].sum(1), [2.5, 97.5])
    f = widening(a)
    return s, lo, hi, s - f * (s - lo), s + f * (hi - s)


T, E = load(TEST), load(FIRST)
fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw=dict(width_ratios=(1, 1.15), wspace=0.62))
for C, colour, name in ((E, ORANGE, "2018-2019, used for the plan"), (T, BLUE, "the test")):
    D = [c for c in C if c["e"].max() < 0.5 and np.hypot(*c["m"]) > 0.3]
    P = np.array([[np.array([c["m"][1], -c["m"][0]]) @ (c["u"].T @ c["v"]), c["m"] @ (c["u"].T @ c["v"])] for c in D]) / np.array([[np.hypot(*c["m"])] for c in D])
    a.plot(P[:, 0], P[:, 1], "o", ms=7, color=colour, alpha=0.8, mec="white", mew=0.8, label=f"{name}: {len(P)}")
    print(name, len(P), "newcomers, on the way of the hunters", f"{(P[:, 1] > 0).mean():.0%}", "mean along it", P[:, 1].mean().round(2), "across", P[:, 0].mean().round(2), "outside the plot", int((abs(P) > 3).any(1).sum()))
a.axhline(0, color=GRID, lw=1, zorder=0)
a.axvline(0, color=GRID, lw=1, zorder=0)
a.annotate("", (0, 2.95), (0, 0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=2, mutation_scale=18), zorder=1)
a.text(0.95, -1.05, "arrow: the way of\nthe whales that\nhunt already", va="top", ha="left", fontsize=9, color=SOFT)
a.set(xlim=(-3, 3), ylim=(-3, 3), aspect="equal", xlabel="m/s across it", ylabel="m/s along it")
a.set_title("Each dot: a whale that has just begun to click", loc="left", fontsize=11)
a.legend(loc="lower left", bbox_to_anchor=(0, 0), frameon=False, fontsize=9, handletextpad=0.2, borderaxespad=0.1, labelcolor=SOFT)

ROWS = (("2018-2019, used for the plan", E, ORANGE), ("the test: all newcomers", T, BLUE), ("the test: hunters 200 m deeper", load(TEST, deeper=200), BLUE), ("newcomers still above 200 m", [c for c in T if c["depth"] < 200], GREY),
        ("hunters 60° away and more", load(TEST, degrees=60), GREY), ("days surely of sperm whales", None, GREY))
kinds = {}
for x in csv.DictReader(open(HERE.parent / "which-animal" / "kinds.csv")):
    kinds[x["recorder"][:3].lower() + x["day"]] = x["kind"]
y = 0
for name, C, colour in ROWS:
    C = [c for c in T if kinds.get(c["day"]) == "sperm"] if C is None else C
    s, lo, hi, wlo, whi = interval(C)
    b.plot([wlo, whi], [y, y], color=colour, lw=1.3)
    b.plot([lo, hi], [y, y], color=colour, lw=6, alpha=0.4, solid_capstyle="round")
    b.plot([s], [y], "o", ms=9, color=colour, mec="white", mew=1.5)
    b.text(-0.62, y, name, ha="right", va="center", fontsize=9.5, fontweight="bold" if colour == BLUE else None)
    b.text(1.72, y, f"{s:+.2f}", ha="left", va="center", fontsize=9.5)
    print(name, len(C), *np.round((s, lo, hi, wlo, whi), 2))
    y -= 1
z = slope(T)[2]
b.axvspan(-1.96 * z, 1.96 * z, color=GRID, alpha=0.7, lw=0, zorder=0)
b.text(0, y + 0.35, "hunters turned\nat random", ha="center", va="top", fontsize=8.5, color=SOFT)
for x, t in ((0, ""), (1, "moves\nas they do")):
    b.axvline(x, color=GREY, lw=1, ls=(0, (4, 3)) if x else "-", zorder=0)
    b.text(x, y + 0.35, t, ha="center", va="top", fontsize=8.5, color=SOFT)
b.set(ylim=(y - 0.45, 0.6), xlim=(-0.6, 1.7), yticks=[], xticks=[-0.5, 0, 0.5, 1, 1.5])
b.set_xlabel("How much of the hunters' velocity the newcomer shows")
b.set_title("Slope, 95%, and widened for few days", loc="left", fontsize=11)
for q in (a, b):
    q.spines[["top", "right", "left", "bottom"]].set_visible(False)
    q.tick_params(length=0)
fig.savefig(sys.argv[1], dpi=200, bbox_inches="tight", facecolor="white")
