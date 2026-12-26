"""How fast does the heard direction of a passing ship drift away from the true one? Our own program for the measure of #3294, to check it and to use it on
other recorders. Nothing here knows of whales.

    python3 ship_drift.py FOLDER stretches.csv [OTHER.csv]     FOLDER holds ships-heard.csv.gz, ships-passed.csv.gz and recorders.csv as in #3158.
                                                               OTHER: the table of #3294, to compare

Rules of #3294: directions with agreement above 0.65, eight a passage. One north, place and clock for a recorder, one point of the noise for each ship.
Passages that miss by 15 degrees in the middle are out. Medians over a minute, every half minute. A stretch is three minutes with five medians or more.
Added from its look afterwards: a stretch in which heard minus true jumps by 3 degrees or more in half a minute is out, something else was heard."""
import collections
import csv
import gzip
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

AGREE, FEW, MISS, LONG, MEDIANS, JUMP = 0.65, 8, 15.0, 180, 5, 3.0
OFF_PLACE, OFF_CLOCK = 100.0, 15.0                    # m and s by which the ship may be misplaced


def turned(a):
    return (a + 180) % 360 - 180


def passages(folder):
    """recorder: [ship, recording, seconds, heard bearing, way (second, east, north), length, m/s]"""
    lean = {r["recorder"]: (float(r["lean"] or 0), float(r["toward"] or 0)) for r in csv.DictReader(open(folder / "recorders.csv"))}
    H, W = collections.defaultdict(list), collections.defaultdict(list)
    for r in csv.DictReader(gzip.open(folder / "ships-heard.csv.gz", "rt")):
        if float(r["agree"]) > AGREE:
            H[r["recorder"], r["recording"]].append([float(r[k]) for k in ("second", "x", "y", "up")])
    for r in csv.DictReader(gzip.open(folder / "ships-passed.csv.gz", "rt")):
        W[r["recorder"], r["recording"]].append([float(r[k]) for k in ("second", "east", "north", "length", "knots", "ship")])
    out = collections.defaultdict(list)
    for (name, recording), h in H.items():
        h, w = np.array(sorted(h)), np.array(sorted(W[name, recording]))
        h = h[(h[:, 0] > w[0, 0]) & (h[:, 0] < w[-1, 0])]
        if len(h) < FEW:
            continue
        a, b = np.radians(lean[name])
        up = np.array([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)])
        flat = h[:, 1:] - np.outer(h[:, 1:] @ up, up)                                          # the level part of each direction
        first = np.eye(3)[0] - up[0] * up
        bearing = np.degrees(np.arctan2(np.cross(np.broadcast_to(first, flat.shape), flat) @ up, flat @ first))
        out[name].append((int(w[0, 5]), recording, h[:, 0], bearing, w[:, :3], max(w[0, 3], 30.0), max(np.median(w[:, 4]) * 0.5144, 2.0)))
    return out


def ship_at(p, east, north, clock, behind):
    t = p[2] - clock - behind / p[6]
    e, n = np.interp(t, p[4][:, 0], p[4][:, 1]) - east, np.interp(t, p[4][:, 0], p[4][:, 2]) - north
    return np.degrees(np.arctan2(e, n))


def settle(P):
    """north, east, north, clock, then one distance behind the antenna for each ship"""
    ships = {s: i for i, s in enumerate(sorted({p[0] for p in P}))}
    size = np.zeros(len(ships))
    for p in P:
        size[ships[p[0]]] = p[5]

    def off(v):
        return [turned(p[3] - v[0] - ship_at(p, *v[1:4], v[4 + ships[p[0]]])) for p in P]

    def cost(v):
        far = [r * np.sqrt(10 / len(r)) / 2 for r in off(v)]
        return np.concatenate([*far, v[1:3] / 300, [v[3] / 60], (v[4:] / size - 0.4) / 0.35])

    raw = np.concatenate([turned(p[3] - ship_at(p, 0, 0, 0, 0)) for p in P])
    norths = np.arange(0, 360, 5.0)
    near = np.array([(abs(turned(raw - g)) < 15).sum() for g in norths])
    fits = [least_squares(cost, np.r_[g, 0, 0, 0, 0.4 * size], loss="soft_l1", x_scale=np.r_[3, 100, 100, 10, np.full(len(size), 50)]) for g in norths[np.argsort(-near)[:3]]]
    v = min(fits, key=lambda f: f.cost).x
    return v, off(v), [v[4 + ships[p[0]]] for p in P]


def medians(t, y, starts):
    return np.array([np.median(y[k]) if (k := (t >= s) & (t < s + 60)).sum() >= 6 else np.nan for s in starts])


def drift(t, y):
    return np.polyfit(t / 60, y, 1)[0]


def table(P, name):
    v, off, back = settle(P)
    good = [p for p, r in zip(P, off) if np.median(abs(r)) < MISS]
    if 0 < len(good) < len(P):
        v, off, back = settle(good)
    out = []
    for p, r, b in zip(good, off, back):
        t = p[2]
        starts = np.arange(t[0] // 30 * 30, t[-1], 30)
        true = ship_at(p, *v[1:4], b)
        heard = np.degrees(np.unwrap(np.radians(r)))
        moved = [turned(ship_at(p, v[1] + e, v[2] + n, v[3] + c, b) - true) for e, n, c in ((OFF_PLACE, 0, 0), (0, OFF_PLACE, 0), (0, 0, OFF_CLOCK))]
        M = [medians(t, y, starts) for y in (heard, *moved)]
        ok = np.flatnonzero(~np.isnan(M[0]))
        if len(ok) < MEDIANS:
            continue
        for s in np.arange(starts[ok[0]], starts[ok[-1]], LONG):
            k = ok[(starts[ok] >= s) & (starts[ok] < s + LONG)]
            if len(k) >= MEDIANS and abs(np.diff(M[0][k])).max() < JUMP:
                d = [drift(starts[k], m[k]) for m in M]
                out.append((name, p[1], p[0], int(s) + 30, round(d[0], 3), round(float(np.linalg.norm(d[1:])), 3)))
    return v, len(good), len(P), out


if __name__ == "__main__":
    folder, rows = Path(sys.argv[1]), []
    for name, P in sorted(passages(folder).items()):
        if len({p[0] for p in P}) < 3:
            continue
        v, good, all_, out = table(P, name)
        rows += out
        use = np.array([r[4] for r in out if r[5] < 0.2])
        print(f"  {name:12s} north at {turned(v[0]):+7.1f}, {good:2d} of {all_:2d} passages, {len(use):3d} stretches, root mean square {np.sqrt((use ** 2).mean()) if len(use) else np.nan:.2f} degrees a minute", flush=True)
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["recorder", "recording", "ship", "from_s", "left_over", "by_wrong_place"])
        w.writerows(rows)
    if len(sys.argv) > 3:
        other = {(r["recorder"], r["recording"], int(r["from_s"])): (float(r["left_over"]), float(r["by_wrong_place"])) for r in csv.DictReader(open(sys.argv[3]))}
        both = np.array([(r[4], *other[r[0], r[1], r[3]]) for r in rows if (r[0], r[1], r[3]) in other and r[5] < 0.2])
        use = sum(r[5] < 0.2 for r in rows)
        print(f"  {len(both)} of our {use} usable stretches are in the other table too. Correlation {np.corrcoef(both.T)[0, 1]:.3f}, half differ by less than {np.median(abs(both[:, 0] - both[:, 1])):.3f}, 95% by less than {np.percentile(abs(both[:, 0] - both[:, 1]), 95):.3f}")
        print(f"  root mean square ours {np.sqrt((both[:, 0] ** 2).mean()):.3f}, the other {np.sqrt((both[:, 1] ** 2).mean()):.3f}")
