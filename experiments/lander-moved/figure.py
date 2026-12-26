"""python3 figure.py depth-by-two.png"""
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                                                  # noqa: E402

from both import depths, load                                                                    # noqa: E402

INK, SOFT, GRID, BLUE = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6"
plt.rcParams.update({"font.size": 9, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False})
here = Path(__file__).resolve().parent
whale, day, a, up2 = load(here / "both.csv.gz")
whale, a = whale[day < "20191105"], a[day < "20191105"]            # to 4 November the vertical comes from echoes alone and knows nothing of the other lander
ups = json.loads((here / "verticals.json").read_text())
fig, axes = plt.subplots(1, 2, figsize=(7.4, 4.1), sharex=True, sharey=True)
for ax, name, title in zip(axes, ("season", "from 28 October 2019"), ("One vertical for the whole season", "The vertical of its own weeks")):
    x, y = depths(whale, a, np.array(ups[name]), up2, 4000)
    ax.plot([0, 870], [0, 870], color="#c3c2b7", lw=1.2, zorder=1)
    ax.scatter(y, x, s=26, color=BLUE, edgecolor="white", linewidth=0.8, zorder=2)
    ax.set(xlim=(0, 870), ylim=(870, 0), xlabel="Depth by the lander that stood still, m")
    ax.invert_xaxis(), ax.set_xlim(0, 870)
    ax.set_title(title, loc="left", fontsize=10, pad=18)
    ax.text(0, 1.02, f"{(abs(x - y) > 100).mean():.0%} of {len(x)} whales more than 100 m apart", transform=ax.transAxes, fontsize=8.5, color=SOFT)
    ax.tick_params(length=0)
axes[0].set_ylabel("Depth by the lander that moved, m")
fig.tight_layout()
fig.savefig(sys.argv[1], dpi=200)
