"""Does the movement of the others foretell where a hunting whale goes in the next two minutes? See plan.md.

    python3 velocity.py table OUT.csv TRACKS.pkl      windows of two minutes from the tracks after ../adeon/echo_check.py
    python3 velocity.py explore                       2018-2019, the season of the plan
    python3 velocity.py count                         cases of the test seasons, nothing of their movement
    python3 velocity.py worlds                        made-up whales in the places and minutes of the real ones
    python3 velocity.py test                          2017-2018 and 2019-2020, once

The first score, of 26 December 2026 at 01:20 UTC, broke the plan twice: neighbours were taken from 5 degrees and 20 seconds on, where the plan says 12 degrees
and 120 seconds, and the forecasts were seen along the bearing of the window that they foretell. @DenisSergeevitch found both. Now the program does what the plan
says. Add "as-scored" behind explore, count, worlds or test for the first score."""
import collections
import csv
import gzip
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LENGTH = 120.0
FIRST, TEST = ("ble384",), ("ble501", "ble508", "ble705", "sav509", "sav679", "wil379", "wil504")
GROUP, OWN, NOISE = 0.25, 0.40, 0.10      # m2/s2 per axis: common velocity, a whale's difference from it, change of one whale between windows
APART, TOGETHER = 12.0, 120.0             # who is a neighbour, from the plan: degrees apart, seconds heard at the same time
COLUMNS = "deployment day hour whale window along across error_along error_across bearing range depth clicks apart neighbours".split()
AS_SCORED = "as-scored" in sys.argv       # the first score: neighbours of the column "apart", bearings of the window that is foretold


# ------------------------------------------------------------------ windows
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


def far_enough(q, separation):
    """which whales of a recording are neighbours by the plan. heading.read asks for 5 degrees, 20 seconds, and that one is no echo of the other"""
    n = len(q["whales"])
    a = np.zeros((n, n), bool)
    for i, x in enumerate(q["whales"]):
        for j, y in enumerate(q["whales"][:i]):
            a[i, j] = a[j, i] = q["apart"][i][j] and min(x["t"][-1], y["t"][-1]) - max(x["t"][0], y["t"][0]) >= TOGETHER and separation(x, y) >= APART
    return a


def table(out, path):
    sys.path.insert(0, str(HERE.parent / "adeon"))
    import heading
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        for q in heading.read(path):
            planned = far_enough(q, heading.separation)
            for i, x in enumerate(q["whales"]):
                t, a = x["t"], np.unwrap(np.radians(x["az"]))
                for k in range(int(t.max() // LENGTH) + 1):
                    g = (t >= k * LENGTH) & (t < (k + 1) * LENGTH)
                    if g.sum() < 25 or np.ptp(t[g]) < 75:
                        continue
                    middle = (k + 0.5) * LENGTH
                    (r, along, e1), (b, turn, e2) = line(t[g], x["r"][g], middle), line(t[g], a[g], middle)
                    if 150 < r < 4000:
                        o.writerow([Path(path).stem, q["day"][3:], f"{q['hour']:.4f}", i, k, *np.round([along, turn * r, e1, e2 * r], 3), round(np.degrees(b) % 360, 2),
                                    round(r), round(np.median(x["dep"][g])), g.sum(), " ".join(map(str, np.flatnonzero(q["apart"][i]))), " ".join(map(str, np.flatnonzero(planned[i])))])


def load(deployments, path=HERE / "windows.csv.gz"):
    """recording -> window -> whale -> its velocity along the line of sight and across, errors, and the two directions"""
    F = collections.defaultdict(lambda: collections.defaultdict(dict))
    for x in csv.DictReader(gzip.open(path, "rt")):
        if x["deployment"] not in deployments or abs(float(x["across"])) > 4:
            continue
        v, r, b = np.array([float(x["along"]), float(x["across"])]), float(x["range"]) / 1000, np.radians(float(x["bearing"]))
        e = np.hypot([float(x["error_along"]), float(x["error_across"])], [0.05 + 0.1 * r, 0.05])
        if abs(v[0]) > 4:                                                                                   # no whale: the range jumped
            v[0], e[0] = 0, 9
        F[x["deployment"], x["day"], float(x["hour"])][int(x["window"])][int(x["whale"])] = dict(
            v=v, e=e, u=np.array([[np.cos(b), np.sin(b)], [-np.sin(b), np.cos(b)]]), r=r, apart={int(q) for q in x["apart" if AS_SCORED else "neighbours"].split()})
    return F


# ------------------------------------------------------------------ the forecast
def velocity(seen, own, prior):
    """most likely velocity, east and north, behind some measured ones, each good along one line and worse along the other"""
    A, b = np.eye(2) / prior, np.zeros(2)
    for q in seen:
        w = 1 / (q["e"] ** 2 + own)
        A += (q["u"].T * w) @ q["u"]
        b += (q["u"].T * w) @ q["v"]
    return np.linalg.solve(A, b)


BASE, SEEN, NOW, AROUND, BEFORE, POOLED, SIDE = [0, 1, 2, 3, 4], 5, 6, 7, 8, 9, 10
# 0 own velocity in the last four minutes, 1 in the whole recording so far, 2 whales heard up to 1.5 hours before, 3 east, 4 north,
# 5 the neighbours' speed away from the recorder and around it, as a fault of the instrument would move all, 6 the neighbours' velocity over the ground,
# 7 whales up to 1.5 hours before and after, 8 the same neighbours in the windows before, 9 one velocity from the older whales and the neighbours together,
# 10 the neighbours' velocity from their bearings alone, without a single echo


def cases(F, strangers=None, least=0.0, hours=1.5, skip=0):
    """two rows for each whale and window that is followed by another: what it did next, along and across, and every forecast of it"""
    when = collections.defaultdict(list)
    for d, day, h in F:
        when[d].append((h, day))
    out, days = [], []
    for (d, day, h), W in F.items():
        near = {s: [q for h2, d2 in when[d] if 0.05 <= s * (h - h2) <= hours for w in F[d, d2, h2].values() for q in w.values()] for s in (1, -1)}
        old, around = velocity(near[1], OWN, GROUP), velocity(near[1] + near[-1], OWN, GROUP)
        pool = None
        if strangers is not None:
            far = [k for k in F if k[0] == d and abs(k[2] - h) > 72 and max(map(len, F[k].values())) > 1]
            if not far:
                continue
            pool = [q for w in F[far[strangers.integers(len(far))]].values() for q in w.values()]
        for k in W:
            for i, a in W[k].items():
                nb = [j for j, q in W[k].items() if j in a["apart"] and a["u"][0] @ q["u"][0] <= np.cos(np.radians(least)) + 1e-9]
                if not nb or i not in W.get(k + 1 + skip, ()):
                    continue
                now = [W[k][j] for j in nb] if pool is None else [pool[strangers.integers(len(pool))] for _ in nb]
                before = [W[z][j] for j in nb for z in W if z < k and j in W[z]]
                w, v = np.array([1 / (q["e"] ** 2 + OWN) for q in now]), np.array([q["v"] for q in now])
                seen = (w * v).sum(0) / (w.sum(0) + 1 / GROUP)
                f = np.stack([velocity([W[z][i] for z in (k - 1, k) if i in W.get(z, ())], NOISE, GROUP + OWN), velocity([W[z][i] for z in W if z <= k and i in W[z]], NOISE, GROUP + OWN),
                              old, np.array([1.0, 0]), np.array([0, 1.0]), np.zeros(2), velocity(now, OWN, GROUP), around, velocity(before, OWN, GROUP), velocity(near[1] + now, OWN, GROUP), velocity([{**q, "e": np.array([99.0, q["e"][1]])} for q in now], OWN, GROUP)])
                t = W[k + 1 + skip][i]
                u = t["u"] if AS_SCORED else a["u"]                                                        # the bearing of the last window seen, not of the one foretold
                for c in (0, 1):
                    out.append((t["v"][c], 1 / (t["e"][c] ** 2 + 0.35), c, t["r"], len(before) > 0, *[seen[c] if n == SEEN else x @ u[c] for n, x in enumerate(f)]))
                    days.append(d[:3] + day)
    return np.array(out, float), np.array(days)


def fit(X, use, what=None):
    w, y = np.sqrt(X[:, 1]), X[:, 0] if what is None else X[:, 5 + what]
    return np.linalg.lstsq(X[:, 5:][:, use] * w[:, None], y * w, rcond=None)[0]


def slope(X, days, base, trained, one=NOW):
    """what is left of the next movement once the base has foretold it, on what is left of the neighbours' velocity: 0 if they tell nothing, 1 if all of it comes true.
    What the base foretells is fitted on another season. Returned are the two sums of each day"""
    P = X[:, 5:]
    y, x = X[:, 0] - P[:, base] @ fit(trained, base), P[:, one] - P[:, base] @ fit(trained, base, one)
    k = np.unique(days, return_inverse=True)[1]
    return np.bincount(k, X[:, 1] * x * x), np.bincount(k, X[:, 1] * x * y)


def gain(X, days, base, trained, one=NOW):
    """squared error of the base, and how much of it goes away with the neighbours. All weights come from another season"""
    k, P, e = np.unique(days, return_inverse=True)[1], X[:, 5:], []
    for use in (base, base + [one]):
        e.append(np.bincount(k, X[:, 1] * (X[:, 0] - P[:, use] @ fit(trained, use)) ** 2))
    return e[0], e[0] - e[1]


def crossed(score, X, days, base, one=NOW):
    """the same inside one season: every day is judged with weights from all others"""
    r = []
    for d in np.unique(days):
        k = days == d
        r.append([q[0] for q in score(X[k], days[k], base, X[~k], one)])
    return np.array(r).T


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


def interval(a, g, seed=0):
    k = np.random.default_rng(seed).integers(len(a), size=(4000, len(a)))
    s, (lo, hi), f = g.sum() / a.sum(), np.percentile(g[k].sum(1) / a[k].sum(1), [2.5, 97.5]), widening(a)
    return s, lo, hi, s - f * (s - lo), s + f * (hi - s)


def say(name, a, g, share=False):
    s, lo, hi, l2, h2 = q = interval(a, g)
    t = [f"{x:+.1%}" if share else f"{x:+.2f}" for x in q]
    print(f"{name:66s} {t[0]} ({t[1]} to {t[2]}), widened {t[3]} to {t[4]}, {(g > 0).sum()} of {len(g)} days above 0, worth {a.sum() ** 2 / (a ** 2).sum():.1f}", flush=True)
    return s, l2


# ------------------------------------------------------------------ made-up whales
def world(F, rng, common=0.30, lasts=1.2, own=0.07, jitter=0.15, blind=False, instrument=0.0):
    """whales of one place share a velocity that changes over hours. Each adds one of its own for the recording and one for each window.
    blind: whales of one recording share only what the place gave 45 minutes before. instrument: all whales of a recording seem to move alike as seen from the recorder"""
    need, G, out = collections.defaultdict(set), {}, collections.defaultdict(lambda: collections.defaultdict(dict))
    for (d, _, h), W in F.items():
        need[d[:3]] |= {h - 0.75, *(h + k / 30 for k in W)}
    for d, hours in need.items():
        g, before = rng.normal(0, common ** 0.5, 2), None
        for t in sorted(hours):
            if before is not None:
                c = np.exp(-(t - before) / lasts)
                g = c * g + rng.normal(0, (common * (1 - c * c)) ** 0.5, 2)
            G[d, t], before = g, t
    c = np.exp(-0.75 / lasts)
    for (d, day, h), W in F.items():
        mine = collections.defaultdict(lambda: rng.normal(0, own ** 0.5, 2))
        alone = collections.defaultdict(lambda: rng.normal(0, (common * (1 - c * c)) ** 0.5, 2))
        fault = rng.normal(0, instrument ** 0.5, 2)
        for k in W:
            for i, q in W[k].items():
                g = G[d[:3], h - 0.75] * c + alone[i] if blind else G[d[:3], h + k / 30]
                out[d, day, h][k][i] = {**q, "v": q["u"] @ (g + mine[i] + rng.normal(0, jitter ** 0.5, 2)) + rng.normal(0, 1, 2) * q["e"] + fault}
    return out


WORLDS = {"as in the first season": {}, "a common velocity that lasts for 4 hours": dict(lasts=4.0), "half as much in common": dict(common=0.15), "a third as much in common": dict(common=0.10),
          "only what the place gave 45 minutes before": dict(blind=True), "each whale keeps a velocity of its own": dict(common=1e-6, own=0.37), "a fault of the instrument": dict(common=1e-6, instrument=0.30)}


def one_world(job):
    name, seed = job
    rng = np.random.default_rng(seed)
    (X, days), (first, _) = (cases(world(load(q), rng, **WORLDS[name])) for q in (TEST, FIRST))
    k, q = X[:, 2] == 0, first[:, 2] == 0
    return *interval(*slope(X[k], days[k], BASE + [SEEN], first[q]))[::3], *interval(*slope(X, days, BASE + [SEEN], first))[::3], np.divide(*[x.sum() for x in gain(X[k], days[k], BASE, first[q])[::-1]]), np.divide(*[x.sum() for x in slope(X[k], days[k], BASE + [SEEN, POOLED], first[q])[::-1]])


def look(name, X, d, first=None):
    """the planned score, and the same for the whole velocity"""
    k = X[:, 2] == 0
    if first is None:
        run = lambda f, z, base: crossed(f, X[z], d[z], base)                                        # noqa: E731
    else:
        run = lambda f, z, base: f(X[z], d[z], base, first[first[:, 2] == 0] if z is k else first)   # noqa: E731
    every = np.ones(len(X), bool)
    print(f"{name}: {len(X) // 2} cases")
    a = say("  away from the recorder, slope beside base and instrument", *run(slope, k, BASE + [SEEN]))
    say("     squared error that goes away", *run(gain, k, BASE), share=True)
    say("  whole velocity, slope beside base and instrument", *run(slope, every, BASE + [SEEN]))
    say("     squared error that goes away", *run(gain, every, BASE), share=True)
    return a


def doubtful(days):
    """days on which other animals than sperm whales may have clicked, by the rule of ../which-animal"""
    sys.path.insert(0, str(HERE.parent / "which-animal"))
    import which
    t = which.kinds()
    return np.array([which.kind(q, t) == "doubtful" for q in days])


def strangers(F, first=None, draws=20):
    r = []
    for s in range(draws):
        X, d = cases(F, np.random.default_rng(s))
        X, d = X[X[:, 2] == 0], d[X[:, 2] == 0]
        a, g = crossed(slope, X, d, BASE + [SEEN]) if first is None else slope(X, d, BASE + [SEEN], first)
        r.append(g.sum() / a.sum())
    print(f"  whales of other days in the place of the neighbours, 20 draws: slope {np.mean(r):+.2f}, {min(r):+.2f} to {max(r):+.2f}")


def looks(F, first=None):
    """no vote"""
    X, d = cases(F)
    run = lambda f, X, d, base, one=NOW, t=first: crossed(f, X, d, base, one) if t is None else f(X, d, base, t, one)      # noqa: E731
    k, q = X[:, 2] == 1, None if first is None else first[first[:, 2] == 1]
    say("  speed across the line of sight alone", *run(slope, X[k], d[k], BASE + [SEEN], t=q))
    X, d, first = X[X[:, 2] == 0], d[X[:, 2] == 0], None if first is None else first[first[:, 2] == 0]
    print("  all that follows: speed away from the recorder")
    say("  the instrument, beside base and neighbours", *run(slope, X, d, BASE + [NOW], SEEN))
    say("  with the hour before and after in the base", *run(slope, X, d, BASE + [SEEN, AROUND]))
    say("  with one velocity of older whales and neighbours in the base", *run(slope, X, d, BASE + [SEEN, POOLED]))
    say("  from the bearings of the neighbours alone, no echo of theirs", *run(slope, X, d, BASE, SIDE))
    for a in (30, 60):
        Y, e = cases(F, least=a)
        Y, e = Y[Y[:, 2] == 0], e[Y[:, 2] == 0]
        say(f"  neighbours at least {a} degrees away", *run(slope, Y, e, BASE + [SEEN]))
    Y, e = cases(F, skip=1)                                     # bearings are smoothed over 15 clicks and delays over 5, so a window knows a few seconds of the next
    Y, e = Y[Y[:, 2] == 0], e[Y[:, 2] == 0]
    say(f"  the two minutes after the next two, {len(Y)} cases", *run(slope, Y, e, BASE + [SEEN]))
    k, q = X[:, 4] == 1, None if first is None else first[first[:, 4] == 1]
    say("  with what the neighbours did before in the base", *run(slope, X[k], d[k], BASE + [SEEN, BEFORE], t=q))
    u, n = np.unique(d, return_counts=True)
    say("  without the heaviest day", *run(slope, X[d != u[n.argmax()]], d[d != u[n.argmax()]], BASE + [SEEN]))
    strangers(F, first)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "table":
        table(*sys.argv[2:4])
    if what == "explore":
        X, d = cases(load(FIRST))
        look("2018-2019, every day foretold from the others", X, d)
        k = ~doubtful(d)
        look("  without days of other animals", X[k], d[k])
        looks(load(FIRST))
    if what == "count":
        for name, dep in (("all of the test", TEST), ("2017-2018", TEST[:2]), ("2019-2020", TEST[2:3]), ("Savannah Deep and Wilmington", TEST[3:])):
            X, d = cases(load(dep))
            for more, k in (("", np.ones(len(d), bool)), (", without days of other animals", ~doubtful(d))):
                n = np.unique(d[k], return_counts=True)[1] / 2
                print(f"{name}{more}: {k.sum() // 2} cases on {len(n)} days worth {n.sum() ** 2 / (n ** 2).sum():.1f}, the heaviest {n.max():.0f}")
    if what == "worlds":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
        for name in WORLDS:
            with Pool(4) as pool:
                r = np.array(pool.map(one_world, [(name, s) for s in range(n)], chunksize=2))
            print(f"{name:44s} away from the recorder {np.median(r[:, 0]):+.2f}, found {(r[:, 1] > 0).mean():.1%}, error that goes away {np.median(r[:, 4]):+.1%} | whole velocity {np.median(r[:, 2]):+.2f}, found {(r[:, 3] > 0).mean():.1%} | with the pooled velocity in the base {np.median(r[:, 5]):+.2f}, 90% of worlds {np.percentile(r[:, 5], 5):+.2f} to {np.percentile(r[:, 5], 95):+.2f}", flush=True)
    if what == "test":
        first, F = cases(load(FIRST))[0], load(TEST)
        X, d = cases(F)
        one = look("THE TEST", X, d, first)[1]
        k = ~doubtful(d)
        two = look("without days of other animals", X[k], d[k], first)[1]
        print("->", "NOT SHOWN" if one <= 0 else "LEANS ON DAYS OF OTHER ANIMALS" if two <= 0 else "HOLDS")
        print("no vote:")
        for name, dep in (("2017-2018", TEST[:2]), ("2019-2020", TEST[2:3]), ("Savannah Deep and Wilmington", TEST[3:])):
            look(name, *cases(load(dep)), first)
        looks(F, first)
