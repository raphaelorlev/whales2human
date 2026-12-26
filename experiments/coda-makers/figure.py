#!/usr/bin/env python3
"""Draws discoveries/coda-makers.png from results/sets.csv and results/curves.csv.gz: one line for each row of clicks, dark where its clicks repeat a pulse.
A grey mark on the left: the row belongs to the test, from an encounter of which no recording had been opened before.

  figure.py            needs numpy and matplotlib"""
import gzip, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import makers
PANELS = (("Blake Escarpment,\na sperm whale near", ("blake-near",)), ("Other places,\na sperm whale near", ("near",)), ("No whale with measured\npulses tracked nearby", ("blake-far", "none")))
INK, SOFT = "#1f2430", "#5d6675"


def main():
    if len(sys.argv) > 1: return print(__doc__)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.colors import LinearSegmentedColormap
    lines = [x.split(",") for x in gzip.open(HERE / "results/curves.csv.gz", "rt").read().splitlines()]; ms = np.array(lines[0][1:], float); curves = {x[0]: np.array(x[1:], float) / 4 for x in lines[1:]}; every = makers.read(HERE / "results/sets.csv"); rows = [r for r in every if r["split"] == "test" and r["kind"] == "run"]; new = set(map(id, makers.fresh(every)))
    blue = LinearSegmentedColormap.from_list("blue", ["#ffffff", "#cfe1fb", "#7fb0ee", "#257de0", "#0c3f7d"]); plt.rcParams.update({"font.family": "sans-serif", "font.size": 11, "text.color": INK, "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT})
    most = max(sum(r["group"] in g for r in rows) for _, g in PANELS); fig, axes = plt.subplots(1, 3, figsize=(11.5, 7.2), sharex=True)
    for ax, (name, groups) in zip(axes, PANELS):
        v = [r for r in rows if r["group"] in groups]; yes = sorted((r for r in v if r["clear"] == "1"), key=lambda r: float(r["spacing"])); no = sorted((r for r in v if r["clear"] != "1"), key=lambda r: -float(r["peak"]))
        m = np.array([curves[" ".join((r["recorder"], r["recording"], r["second"]))] for r in yes + no]); im = ax.imshow(m, aspect="auto", cmap=blue, vmin=0, vmax=20, extent=(ms[0], ms[-1], len(m), 0), interpolation="nearest")
        ax.set_ylim(most, 0); ax.axhline(len(yes), color="#f47230", lw=1.6); ax.set_title(f"{name}\n", loc="left", fontsize=12.5, fontweight="bold", color=INK); [ax.plot([ms[0] - .14] * 2, [i + .1, i + .9], color=SOFT, lw=3, solid_capstyle="butt", clip_on=False) for i, r in enumerate(yes + no) if id(r) in new]; ax.text(0, 1.012, f"{len(yes)} of {len(v)} clear, {sum(id(r) in new for r in yes)} of {sum(id(r) in new for r in v)} in the test", transform=ax.transAxes, fontsize=11.5, color=INK)
        ax.text(9.35, len(yes) - .8 if len(yes) > 8 else len(yes) + 3.6, "clear" if len(yes) > 8 else "above the line: clear", ha="right", va="bottom" if len(yes) > 8 else "center", fontsize=10, color=SOFT); ax.set_xticks([2, 3, 4, 5, 6, 7, 8, 9]); ax.set_yticks([]); [ax.spines[s].set_visible(False) for s in ("top", "right", "left")]; ax.spines["bottom"].set_color("#c8ced8"); ax.set_xlabel("milliseconds after a pulse")
    axes[0].set_ylabel("each line is one row of 5 to 14 clicks, grey mark: in the test", labelpad=10); bar = fig.colorbar(im, ax=axes, fraction=.018, pad=.02); bar.set_label("how clearly the clicks repeat a pulse after this time", color=INK); bar.outline.set_visible(False); bar.set_ticks([0, 5, 10, 15, 20], labels=["0", "5", "10", "15", "20 or more"])
    fig.savefig(HERE.parents[1] / "discoveries/coda-makers.png", dpi=130, bbox_inches="tight", facecolor="white")


if __name__ == "__main__": main()
