"""Conditional design check for T-3357. No input files or real outcomes."""
import argparse
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from math import sqrt
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import DATES, Tag, US
from score import study

SEED = 335726
DRAWS = 250


def signs(rng, n):
    # A stretch can contain an early break, a late break or no deliberate break.
    x = rng.choice([-1, 0, 1], n, p=[.375, .25, .375])
    for i in range(1, n):
        if rng.random() < .25:
            x[i] = x[i-1]
    return x


def make_days(seed, step, mode):
    """Two active tags per date. Build the whole dive before selecting anything."""
    rng = np.random.default_rng(seed)
    days = []
    for repeat in range(2 if mode == "twice" else 1):
        block_effect = rng.normal(0, 4, 8)
        animal = rng.normal(0, 3, 5)
        for day, (_, _, g, h) in enumerate(DATES.values()):
            if mode == "loss" and g == 6:
                continue
            # Three paired bouts of 20 minutes, separated by 120 s of missing pressure.
            n = 10
            length = 3*(n+1)*120
            z = np.full((2, length+1), np.nan)
            marks = [[], []]
            baseline = block_effect[g] + animal[h] + rng.normal(0, 3, 2)
            for bout in range(3):
                start = bout*(n+1)*120
                cue = np.stack([signs(rng, n) for _ in range(2)])
                level = rng.uniform(450, 750) + rng.normal(0, 40, 2)
                depth = np.zeros((2, n+1))
                depth[:, 0] = level
                drift = baseline + rng.normal(0, 6, 2)
                move = np.zeros(2)
                for k in range(n):
                    move = (drift + .20*move + .15*(depth[:, k]-level)
                            + rng.normal(0, 12) + rng.normal(0, 24, 2))
                    if k:
                        move += step * cue[::-1, k-1]
                    depth[:, k+1] = np.clip(depth[:, k]-move, 220, 1000)
                for i in range(2):
                    # z[e] represents the second ending at e, before any scoring.
                    z[i, start+1:start+n*120+1] = np.interp(
                        np.arange(1, n*120+1), np.arange(n+1)*120, depth[i])
                    times = np.cumsum(rng.uniform(.36, .86, 3500))
                    times = times[times < n*120]
                    ix = (times//120).astype(int)
                    centres = np.where(cue[i] > 0, 85., 25.)
                    width = rng.uniform(4, 16, n) * (cue[i] != 0)
                    keep = np.abs(times % 120 - centres[ix]) >= width[ix]/2
                    keep &= rng.random(len(times)) >= (.10 if mode == "loss" else .02)
                    marks[i].extend(np.rint((times[keep]+start)*US).astype(np.int64))
                    if mode == "loss":
                        # Independent one-minute outage in each pressure track per bout.
                        point = start + rng.integers(1, n*120-59)
                        z[i, point:point+60] = np.nan
            # Common clock residuals are unknown to the model. Perturb one tag.
            offset = rng.integers(-3, 4) if mode != "loss" else rng.integers(-6, 7)
            days.append([Tag(f"sim{repeat}{day}{i}", g+7*repeat, h+4*repeat,
                             i*int(offset)*US, z[i], np.asarray(marks[i])) for i in range(2)])
    return days


def draw(task):
    seed, step, mode = task
    days = make_days(seed, step, mode)
    panels, verdict = study(days)
    f = panels["nominal"][0]
    improves = f is not None and f.support and f.bet < min(f.b, f.context)
    return verdict, int(improves), 0 if f is None else f.n


def wilson(k, n):
    p, z = k/n, 1.959963984540054
    centre = p + z*z/(2*n)
    radius = z*sqrt((p*(1-p)+z*z/(4*n))/n)
    return tuple(100*a/(1+z*z/n) for a in (centre-radius, centre+radius))


def run(draws, jobs):
    print("seed", SEED, "draws per cell", draws)
    print("mode shift median_n better_both candidate (Wilson 95%, %) retire inconclusive insufficient errors")
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for mode in ("full", "loss", "twice"):
            for step in (0, 5, 10, 20):
                pending = [pool.submit(draw, (SEED+i, step, mode)) for i in range(draws)]
                results, sizes, hits = Counter(), [], 0
                for item in pending:
                    try:
                        status, win, n = item.result()
                    except Exception as error:
                        print("draw error", type(error).__name__, str(error))
                        results["error"] += 1
                        continue
                    results[status] += 1
                    sizes.append(n)
                    hits += win
                k = results["candidate"]
                lo, hi = wilson(k, draws)
                print(mode, step, np.median(sizes) if sizes else "-", hits, k,
                      f"({max(0, lo):.2f}, {hi:.2f})", results["retire"], results["inconclusive"],
                      results["insufficient"], results["error"], flush=True)
                if results["error"]:
                    raise SystemExit("fix simulation errors before interpretation")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=int, default=DRAWS)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    run(args.draws, args.jobs)
