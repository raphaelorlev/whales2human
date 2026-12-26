"""Do whales that hunt already foretell where the next one swims, before it is heard? See plan.md.

    python3 newcomer_course.py table OUT.csv TRACKS.pkl [...]   newcomers and hunters, from tracks after ../adeon/echo_check.py
    python3 newcomer_course.py explore                          2018-2019, the season of the plan
    python3 newcomer_course.py count                            the test: whales and days, nothing of their movement
    python3 newcomer_course.py worlds                           made-up newcomers beside the real hunters of the test
    python3 newcomer_course.py test                             all other deployments, once"""
import collections
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FIRST = ("ble384",)
TEST = ("ble501", "ble508", "ble705", "sav505", "sav509", "sav510", "sav679", "wil379", "wil504", "wil511", "wil532")
GROUP, OWN = 0.25, 0.40                     # m2/s2 per axis: common velocity of a time, and a whale's difference from it
FIRST_FOR, BACK = 150.0, 120.0              # s: the newcomer's first movement, and windows of the hunters before its first click
APART, STAYS = 12.0, 30.0                   # degrees from the newcomer, and s that a hunter is heard on after the newcomer began
DEEPER = 200.0                              # m: hunters that much deeper than the newcomer
TOGETHER = 1.5                              # hours: newcomers of one time share one turn
COLUMNS = "deployment day hour newcomer role whale along across error_along error_across bearing range depth heard_on".split()


# ------------------------------------------------------------------ table
def line(t, y, middle):
    """robust straight line: value in the middle, slope, error of the slope with neighbours in time alike"""
    g = np.ones(len(t), bool)
    for _ in range(4):
        p = np.polyfit(t[g] - middle, y[g], 1)
        e = y - np.polyval(p, t - middle)
        h = abs(e) < 3.5 * (1.48 * np.median(abs(e[g])) + 1e-6)
        if h.sum() < 15 or (h == g).all():
            break
        g = h
    e, x = e[g], t[g] - t[g].mean()
    r = np.clip(np.corrcoef(e[:-1], e[1:])[0, 1], 0, 0.9) if e.std() > 1e-9 and e[:-1].std() > 1e-9 and e[1:].std() > 1e-9 else 0.0
    return p[1], p[0], np.sqrt((e ** 2).sum() / (g.sum() - 2) / (x ** 2).sum() * (1 + r) / (1 - r))


def move(w, lo, hi):
    """speeds along and across the line of sight between two times, their errors, bearing, distance, depth"""
    t = w["t"]
    g = (t >= lo) & (t < hi)
    if g.sum() < 25 or np.ptp(t[g]) < 60:
        return None
    a, middle = np.unwrap(np.radians(w["az"])), (t[g][0] + t[g][-1]) / 2
    (r, along, e1), (b, turn, e2) = line(t[g], w["r"][g], middle), line(t[g], a[g], middle)
    if not 100 < r < 4000 or abs(turn * r) > 4:
        return None
    return [*np.round([along, turn * r, e1, e2 * r], 3), round(np.degrees(b) % 360, 2), round(r), round(np.median(w["dep"][g]))]


def table(out, paths):
    sys.path[:0] = [str(HERE.parent / "adeon"), str(HERE.parent / "newcomer-depth")]
    import heading
    from newcomer import steps, way_down
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow(COLUMNS)
        for path in paths:
            for q in heading.read(path):
                W, down = q["whales"], []
                for w in W:
                    T, Z = steps(w)
                    down.append(len(T) > 3 and way_down(T, Z)[0] > 0)
                for i, w in enumerate(W):
                    start = w["t"][0]
                    new = move(w, start, start + FIRST_FOR) if down[i] else None
                    if new is None:
                        continue
                    hunters = []
                    for j, v in enumerate(W):
                        if j == i or v["t"][-1] < start + STAYS or not q["apart"][i][j]:
                            continue
                        for k in (0, 1):
                            z = move(v, start - (k + 1) * BACK, start - k * BACK)
                            if z and abs((z[4] - new[4] + 180) % 360 - 180) >= APART:
                                hunters.append(["hunter", j, *z, round(v["t"][-1] - start)])
                    if hunters:
                        for x in [["new", i, *new, round(w["t"][-1] - start)], *hunters]:
                            o.writerow([Path(path).stem, q["day"][3:], f"{q['hour']:.4f}", i, *x])


def load(deployments, deeper=None, degrees=APART, on=STAYS):
    """each newcomer: its day, hour, first movement, and the most likely velocity of the hunters before its first click"""
    rows = collections.defaultdict(list)
    for x in csv.DictReader(open(HERE / "whales.csv")):
        if x["deployment"] in deployments:
            rows[x["deployment"], x["day"], float(x["hour"]), x["newcomer"]].append(x)

    def seen(x):
        b, r, v, e = np.radians(float(x["bearing"])), float(x["range"]) / 1000, [float(x["along"]), float(x["across"])], [float(x["error_along"]), float(x["error_across"])]
        e = np.hypot(e, [0.05 + 0.1 * r, 0.05])
        if abs(v[0]) > 4:                                                                                   # no whale: the range jumped
            v[0], e[0] = 0, 9
        u = np.array([[np.cos(b), np.sin(b)], [-np.sin(b), np.cos(b)]])
        A = (u.T / (e ** 2 + OWN)) @ u
        return dict(A=A, b=(u.T / (e ** 2 + OWN)) @ np.array(v), u=u, e=e, v=np.array(v))

    out = []
    for (d, day, h, _), L in rows.items():
        new = next(x for x in L if x["role"] == "new")
        H = [x for x in L if x["role"] == "hunter" and float(x["heard_on"]) >= on and abs((float(x["bearing"]) - float(new["bearing"]) + 180) % 360 - 180) >= degrees
             and (deeper is None or float(x["depth"]) >= float(new["depth"]) + deeper)]
        if H:
            S = [seen(x) for x in H]
            m = np.linalg.solve(np.eye(2) / GROUP + sum(s["A"] for s in S), sum(s["b"] for s in S))
            out.append(dict(seen(new), day=d[:3] + day, place=d[:3], h=h, m=m, depth=float(new["depth"]), hunters=len({x["whale"] for x in H}), below=np.mean([float(x["depth"]) for x in H])))
    out.sort(key=lambda c: (c["place"], c["h"]))
    k = -1
    for i, c in enumerate(out):
        k += i == 0 or c["place"] != out[i - 1]["place"] or c["h"] - out[i - 1]["h"] > TOGETHER
        c["time"] = k
    return out


# ------------------------------------------------------------------ score
def arrays(C):
    return np.array([c["A"] for c in C]), np.array([c["b"] for c in C]), np.array([c["m"] for c in C]), np.array([c["time"] for c in C])


def turned(A, b, m, time, draws, rng):
    """the slope with the hunters' velocity of each time turned by an angle of its own"""
    a = rng.uniform(0, 2 * np.pi, (draws, time.max() + 1))[:, time]
    c, s = np.cos(a), np.sin(a)
    M = np.stack([c * m[:, 0] - s * m[:, 1], s * m[:, 0] + c * m[:, 1]], -1)
    return np.einsum("rni,ni->r", M, b) / np.einsum("rni,nij,rnj->r", M, A, M)


def slope(C, draws=10000, seed=0):
    A, b, m, time = arrays(C)
    s = (m * b).sum() / np.einsum("ni,nij,nj->", m, A, m)
    z = turned(A, b, m, time, draws, np.random.default_rng(seed))
    return s, (1 + (z >= s).sum()) / (draws + 1), z.std()


def widening(w):
    """by how much intervals from drawn days are too short for days of such weights: rule of #2716 and #2969"""
    rng, n = np.random.default_rng(5), len(w)
    k = np.random.default_rng(6).multinomial(n, np.full(n, 1 / n), size=1000) * w
    k, light, best = k / k.sum(1, keepdims=True), np.minimum(w.mean() / w, 100), 1.0
    for skew in (False, True):
        for own in (1, 0.5, 0):
            e = rng.normal(size=(2000, n))
            if skew:
                e = (e * (0.4 * e + np.sqrt(0.84) * rng.normal(size=e.shape)) - 0.4) / np.sqrt(1.16)
            v = e * np.sqrt(own + (1 - own) * light / light.mean())
            m, (lo, hi) = v @ w / w.sum(), np.percentile(v @ k.T, [2.5, 97.5], axis=1)
            best = max(best, np.quantile(np.where(m > 0, m / np.maximum(m - lo, 1e-12), m / np.minimum(m - hi, -1e-12)), 0.95))
    return best


def say(name, C):
    if len({c["day"] for c in C}) < 3:
        return print(f"{name:52s} too few: {len(C)} newcomers")
    s, p, sd = slope(C)
    day = np.unique([c["day"] for c in C], return_inverse=True)[1]
    g, a = (np.bincount(day, x) for x in ([c["m"] @ c["b"] for c in C], [c["m"] @ c["A"] @ c["m"] for c in C]))
    k = np.random.default_rng(1).integers(len(a), size=(4000, len(a)))
    lo, hi = np.percentile(g[k].sum(1) / a[k].sum(1), [2.5, 97.5])
    f = widening(a)
    print(f"{name:52s} {s:+.2f} ({lo:+.2f} to {hi:+.2f}), widened {s - f * (s - lo):+.2f} to {s + f * (hi - s):+.2f}, p {p:.4f}, {len(C)} newcomers, {len({c['time'] for c in C})} times, {len(a)} days worth {a.sum() ** 2 / (a ** 2).sum():.1f}, heaviest {a.max() / a.sum():.0%}", flush=True)
    return s, p


# ------------------------------------------------------------------ made-up newcomers
def one(job):
    C, beta, seed = job
    rng = np.random.default_rng(seed)
    g = rng.normal(size=(C[-1]["time"] + 1, 2)) * np.sqrt(0.12)                                            # what newcomers of one time share and the hunters do not tell
    D = []
    for c in C:
        v = beta * c["m"] + g[c["time"]] + rng.normal(size=2) * np.sqrt(OWN)
        D.append(dict(c, b=(c["u"].T / (c["e"] ** 2 + OWN)) @ (c["u"] @ v + rng.normal(size=2) * c["e"])))
    return slope(D, 500, seed)[:2]


if __name__ == "__main__":
    what = sys.argv[1]
    KINDS = (("1. all newcomers", {}), (f"2. hunters {DEEPER:.0f} m deeper than the newcomer", dict(deeper=DEEPER)))
    if what == "table":
        table(sys.argv[2], sys.argv[3:])
    elif what == "explore":
        for name, kw in KINDS:
            say("2018-2019, " + name, load(FIRST, **kw))
        say("  heard together for 2 minutes and more", load(FIRST, on=120))
        say("  30 degrees apart and more", load(FIRST, degrees=30))
    elif what == "count":
        for name, dep in (("the test", TEST), ("2017-2018", TEST[:2]), ("2019-2020", TEST[2:3]), ("other places", TEST[3:])):
            for kind, kw in KINDS:
                C = load(dep, **kw)
                w = np.array(list(collections.Counter(c["day"] for c in C).values()))
                print(f"{name:14s} {kind:46s} {len(C)} newcomers, {len({c['time'] for c in C})} times, {len(w)} days, most on one day {w.max()}, newcomer at {np.median([c['depth'] for c in C]):.0f} m, hunters at {np.median([c['below'] for c in C]):.0f} m")
    elif what == "worlds":
        with Pool(4) as pool:
            for kind, kw in KINDS:
                C = load(TEST, **kw)
                for beta in (0, 0.3, 0.45, 0.6):
                    Z = np.array(pool.map(one, [(C, beta, s) for s in range(400)]))
                    print(f"{kind:46s} true slope {beta:.2f}: seen {np.median(Z[:, 0]):+.2f} (90%: {np.percentile(Z[:, 0], 5):+.2f} to {np.percentile(Z[:, 0], 95):+.2f}), p below .025 in {(Z[:, 1] < 0.025).mean():.1%}", flush=True)
    elif what == "test":
        got = [say("THE TEST, " + kind, load(TEST, **kw)) for kind, kw in KINDS]
        print("  VERDICT:", " · ".join(f"{n}. {'HOLDS' if s > 0 and p < 0.025 else 'NOT CONFIRMED'}" for n, (s, p) in zip((1, 2), got)))
        print("no vote:")
        C = load(TEST)
        heavy = collections.defaultdict(float)
        for c in C:
            heavy[c["day"]] += c["m"] @ c["A"] @ c["m"]
        out = max(heavy, key=heavy.get)
        say("  without the heaviest day", [c for c in C if c["day"] != out])
        for name, dep in (("2017-2018", TEST[:2]), ("2019-2020", TEST[2:3]), ("other places", TEST[3:])):
            say("  " + name, load(dep))
        say("  heard together for 2 minutes and more", load(TEST, on=120))
        say("  30 degrees apart and more", load(TEST, degrees=30))
        say("  newcomer above 200 m", [c for c in C if c["depth"] < 200])
        say("  newcomer below 200 m", [c for c in C if c["depth"] >= 200])
        for i, name in enumerate(("  along the line of sight, from echoes", "  across it, from bearings")):
            D = [dict(c, A=np.outer(c["u"][i], c["u"][i]) / (c["e"][i] ** 2 + OWN), b=c["u"][i] * c["v"][i] / (c["e"][i] ** 2 + OWN)) for c in C]
            say(name, D)
        say("  all seasons together, no test", load(FIRST + TEST))
