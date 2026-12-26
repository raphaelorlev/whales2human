"""Measure selection and prediction separately on the two readings of S06 pitch."""
import hashlib
import sys
from collections import Counter
from dataclasses import replace
from itertools import product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "nose-axis")]
import audit
import frame

STAYS = "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82"


def corrected(root, tags):
    if hashlib.sha256((frame.HERE / "stays.csv").read_bytes()).hexdigest() != STAYS:
        raise ValueError("Check the version of T-2647")
    out, breaks = dict(tags), {}
    for key, tag in tags.items():
        name = ("sw14_" if key.startswith("119") else "sw15_") + key
        stays = frame.read(name, every=False)
        breaks[key] = {round(10*t) for a, b, _ in stays for t in (a, b)}
        if stays:
            data = loadmat(root / "S06" / f"{name}prh10.mat",
                           variable_names="fs A M Aw Mw pitch roll head".split())
            pitch = frame.put_right(data, name)["pitch"].ravel()[:len(tag.p)]
            if not np.isfinite(pitch).all():
                raise ValueError(f"Nonfinite repaired pitch on {key}")
            out[key] = replace(tag, pitch=np.degrees(pitch))
    return out, breaks


def sender_tick(r, clocks):
    cutoff = clocks[r.b].sensor(r.sec*audit.NS) - 5*audit.NS
    return clocks[r.a].local(cutoff) // audit.TICK


def jump(r, clocks, breaks):
    i, j = sender_tick(r, clocks), r.sec*10
    return (any(i-9 < t <= i for t in breaks[r.a])
            or any(j-259 < t <= j for t in breaks[r.b]))


def refit_pitch(rows, tags, clocks):
    """Hold membership and outcome fixed, replace only the two distance terms."""
    out = []
    for r in rows:
        x = list(r.features)
        x[2] = tags[r.b].motion(10*r.sec)[2]/15
        x[7] = tags[r.a].motion(sender_tick(r, clocks))[2]/30
        out.append(replace(r, features=tuple(x)))
    return out


def rotations(rows):
    dates, y, z, w, p, _, f = audit.fit(rows)
    for april in [False, True]:
        ids = np.flatnonzero((dates == "091") == april)
        if not len(ids):
            continue
        days = set(dates[ids])
        mass = sum((dates == d)/sum(dates == d) for d in days)/len(days)
        groups, options = [], []
        for a in sorted({rows[i].a for i in ids}):
            group = sorted((i for i in ids if rows[i].a == a), key=lambda i: rows[i].sec)
            groups.append(group)
            options.append(sorted({tuple(np.roll(z[group], k)) for k in range(len(group))}))
        observed = mass @ ((f-y)**2)
        losses = []
        for combination in product(*options):
            labels = z.copy()
            for group, flags in zip(groups, combination):
                labels[group] = flags
            q = (1+w@labels)/(2+w.sum(axis=1))
            pred = audit.old.update(p, q, labels)
            losses.append(mass @ ((pred-y)**2))
        print("rotations", "April" if april else "dev",
              sum(loss <= observed + 1e-14 for loss in losses), "/", len(losses),
              "loss range %.10f %.10f" % (min(losses), max(losses)))


def decisions(rows, tags, other):
    dates, y, z, w, p, _, f = audit.fit(rows)
    for day in sorted(set(dates)):
        ix = dates == day
        print(day, int(ix.sum()), "history cue zero",
              *(f"{np.mean(((v-y)**2)[ix]):.8f}" for v in (p, f, 0)))
    for i, r in enumerate(rows):
        j = 10*r.sec
        pitch = min(tags[r.b].motion(k)[2] for k in range(j-250, j+1))
        other_pitch = min(other[r.b].motion(k)[2] for k in range(j-250, j+1))
        print("decision", r.b, r.sec, z[i], r.crossing, f"{p[i]:.9f}", f"{f[i]:.9f}",
              "min P %.3f prior %.3f neighbors %d other P %.3f gaps %d" %
              (pitch, r.prior, w[i].sum(), other_pitch, r.gaps))
    rotations(rows)
    audit.report("blocked", rows, block=True)
    for day in sorted(set(dates)-{"091"}):
        subset = [r for r in rows if r.day != day]
        audit.report("drop "+day, subset)
        rotations(subset)


def run(root):
    published = audit.old.inputs(root, audit.PAIRS)
    mask = audit.wear(root)
    revised, breaks = corrected(root, published)
    clocks = audit.clocks(11230, 11230)
    for label, tags in [("published", published), ("revised", revised)]:
        print("SCREEN", label)
        base = list(audit.grid(tags, audit.clocks(0, 0), Counter()))
        scores = audit.report("unstepped", base)
        expected = (134, .001716) if label == "published" else (121, .001939)
        if len(base) != expected[0] or abs(scores[0]-scores[1]-expected[1]) > 1e-6:
            raise ValueError("Unstepped comparison differs from #2669")
        counts = Counter()
        grid = list(audit.grid(tags, clocks, counts))
        print("grid", dict(counts))
        worn, early, first = audit.stages(grid, tags, clocks, mask)
        audit.report("aligned", grid)
        audit.report("worn", worn)
        audit.report("continuous", early)
        scores = audit.report("first", first)
        if label == "published":
            if len(first) != 15:
                raise ValueError("Check the original first decisions")
            np.testing.assert_allclose(scores, [.288243, .281800, .074380, .050930],
                                       rtol=0, atol=1e-6)
        other = revised if tags is published else published
        decisions(first, tags, other)
        audit.report("opposite distance", refit_pitch(first, other, clocks))
        safe = [r for r in grid if not jump(r, clocks, breaks)]
        print("jumps among continuous", [(r.b, r.sec) for r in early if jump(r, clocks, breaks)])
        audit.report("no jumps", audit.stages(safe, tags, clocks, mask)[2])
        alt = audit.clocks(11230, 11268)
        changed = list(audit.grid(tags, alt, Counter()))
        alternative = audit.stages(changed, tags, alt, mask)[2]
        before = {(r.b, r.sec): r for r in first}
        after = {(r.b, r.sec): r for r in alternative}
        print("April step changed keys", sorted(before.keys() ^ after.keys()))
        for key in sorted(before.keys() & after.keys()):
            a, b = before[key], after[key]
            if a != b:
                print("April step", key, "pace flags", a.median < .5, b.median < .5,
                      "crossings", a.crossing, b.crossing)
        audit.report("April 11.268", alternative)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
