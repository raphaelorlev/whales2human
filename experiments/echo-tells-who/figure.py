#!/usr/bin/env python3
"""The two pictures of the page.

    python3 figure.py pairs OUT.png              every pair behind rule 2, known sound and test, one dot each
    python3 figure.py three KEEP-TEST OUT.png    three pairs of the test: how it should be, twice, and how it often was
"""
import datetime, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import explain as E, judge as J

INK, SOFT, BLUE, ORANGE, GRID, BAND = "#0b0b0b", "#6b6a63", "#2a78d6", "#eb6834", "#ececea", "#f1f0ec"


def save(fig, out, colours=256): fig.savefig(out, facecolor="white"); plt.close(fig); Image.open(out).convert("RGB").quantize(colours).save(out)


def pairs(out):
    marks = {"one, alike": ("o", 1), "one, unsteady": ("v", 0), "one, late": ("s", 0), "one, open": ("X", 1), "two, apart": ("o", 1), "two, one place": ("D", 0), "two, half": ("P", 1), "two, judge": ("^", 0)}; fig = plt.figure(figsize=(14.4, 8.6), dpi=110); x0 = .06
    for name, stem, wide in (("Known sound, on which the rules were made", "known", .235), ("The test", "test", .19)):
        C, P = J.load(f"{stem}-read.csv", f"{stem}-pairs.csv"); k = J.spacings(P); k = k[P["apart"][k] > .5]; fig.text(x0, .845, name, fontsize=13.5, fontweight="bold", color=INK)
        for kind, colour, words in (("one", BLUE, "one voice"), ("two", ORANGE, "two voices")):
            q = k[(P["off"][k] <= J.SAME) == (kind == "one")]; a = fig.add_axes([x0, .245, wide, .53]); a.axhspan(J.UNLIKE, J.ALIKE, color=BAND, lw=0, zorder=0)
            for y in (0, .5, 1): a.axhline(y, color=GRID, lw=1, zorder=0)
            for i in q: m, full = marks[E.group(C, P, i)]; a.plot(P["apart"][i], P["alike"][i], m, ms=6.6 if m in "oD^v" else 6.4, mfc=colour if full else "white", mec="white" if full else colour, mew=.6 if full else 1.4, zorder=3, clip_on=False)
            n = (P["alike"][q] >= J.ALIKE).sum(); a.set_xlim(0, 20.6); a.set_ylim(-.08, 1.02); a.set_xticks((0, 5, 10, 15, 20)); a.set_yticks((0, .5, 1) if stem == "known" and kind == "one" else ()); a.tick_params(colors=SOFT, labelsize=10, length=0); [s.set_visible(False) for s in a.spines.values()]
            a.text(0, 1.06, words, transform=a.transAxes, fontsize=12, color=INK, va="bottom"); a.text(1, 1.06, f"alike: {n} of {len(q)}", transform=a.transAxes, fontsize=12, color=INK, va="bottom", ha="right"); a.set_xlabel("seconds from call to call", fontsize=10, color=SOFT)
            if stem == "known" and kind == "one": a.set_ylabel("likeness of the two echoes off the ground", fontsize=10.5, color=SOFT)
            x0 += wide + .012
        x0 += .022
    fig.text(.02, .955, "The echo should be alike for one voice and different for two", fontsize=17, fontweight="bold", color=INK, va="center"); fig.text(.02, .908, "Each dot is two calls. The whale's own pulses say whether they have one voice or two. Above the grey band the echoes count as alike, below it as not alike.", fontsize=11, color=INK, va="center")
    rows = (((BLUE, "one, alike", "one voice, one place: as expected"), (BLUE, "one, unsteady", "one of the two echoes is not even like itself"), (BLUE, "one, late", "10 s or more apart: the whale moved, or its echo changed"), (BLUE, "one, open", "we do not know why")), ((ORANGE, "two, apart", "two voices, two places: as expected"), (ORANGE, "two, one place", "two voices, one place: side by side, or one whale turned"), (ORANGE, "two, half", "two voices, echoes half alike"), (ORANGE, "two, judge", "rows of pulses alike: the judge may be wrong")))
    a = fig.add_axes([0, 0, 1, .165]); a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
    for c, r in enumerate(rows):
        for m, (colour, g, words) in enumerate(r): s, full = marks[g]; x, y = .07 + .46 * c, .86 - .235 * m; a.plot(x, y, s, ms=7.5, mfc=colour if full else "white", mec="white" if full else colour, mew=.6 if full else 1.4); a.text(x + .013, y, words, fontsize=11, color=INK, va="center")
    save(fig, out)


def three(keep, out):
    import read as r
    C, P = J.load("test-read.csv", "test-pairs.csv"); k = J.spacings(P); base = {d: np.flatnonzero(C["deployment"] == d)[0] for d in dict.fromkeys(C["deployment"])}; Z = {}; fig = plt.figure(figsize=(14.4, 9.6), dpi=110); clear = np.minimum(C["hump"][P["i"]], C["hump"][P["j"]])
    for m, (g, title, words) in enumerate((("one, alike", "One voice, one echo", "as it should be"), ("two, apart", "Two voices, two echoes", "as it should be"), ("two, one place", "Two voices, one echo", "as it was in 8 of 17 pairs with two voices"))):
        q = max((i for i in k if E.group(C, P, i) == g), key=lambda i: clear[i]); d = C["deployment"][P["i"][q]]; Z[d] = Z.get(d) or r.load(keep, d); c = [P[x][q] for x in "ij"]; X = [Z[d][1][v - base[d]] for v in c]; y0 = .665 - .285 * m; l, e = fig.add_axes([.03, y0, .3, .17]), fig.add_axes([.375, y0, .605, .17]); t = np.arange(800) * .02 - 1; u = r.FROM + .02 * np.arange(r.HI - r.LO)
        for x, v, colour, up in zip(X, c, (BLUE, ORANGE), (1, -1)):
            f = np.abs(r.hilbert(r.follow(x)[0]))[:360]; h = np.abs(r.answer(x)[0]); f = f / f[130:301].max(); h = h / h.max(); l.fill_between(t[130:360], up * f[130:], color=colour, lw=0); e.fill_between(u, up * h, color=colour, lw=0); s = C["spacing"][v]; l.text(s + .12, up * .88, f"{s:.2f} ms", fontsize=10.5, color=INK, va="center")
        for a, lo, hi in ((l, 1.6, 6.2), (e, 7.2, 40)): a.set_xlim(lo, hi); a.set_ylim(-1.08, 1.08); a.axhline(0, color="white", lw=1.4); a.set_yticks([]); a.tick_params(colors=SOFT, labelsize=10, length=0); [s.set_visible(False) for s in a.spines.values()]; a.axhline(-1.08, color=GRID, lw=1.5)
        when = datetime.datetime.fromtimestamp(P["clock"][q], datetime.timezone.utc); fig.text(.03, y0 + .222, f"{title},", fontsize=13, fontweight="bold", color=INK, va="center"); fig.text(.03, y0 + .194, f"{words}. {when.day} {when:%B %Y}, {P['apart'][q]:.1f} s from call to call", fontsize=10.5, color=INK, va="center"); fig.text(.98, y0 + .194, f"likeness of the echoes {P['alike'][q]:.2f}", fontsize=10.5, color=INK, va="center", ha="right")
    l.set_xlabel("ms after the click: the pulses of the whale's own head", fontsize=10.5, color=SOFT); e.set_xlabel("ms after the click: what the ground sends back", fontsize=10.5, color=SOFT); fig.text(.03, .965, "The whale's head and the ground's echo, for three pairs of calls", fontsize=16, fontweight="bold", color=INK, va="center"); fig.text(.03, .93, "Blue and up: the first call. Orange and down: the second one. Each is drawn to its own highest place.", fontsize=11, color=INK, va="center"); save(fig, out)


if __name__ == "__main__": dict(pairs=pairs, three=three)[sys.argv[1]](*sys.argv[2:])
