"""Attacks on newcomer_course.py, all made after its score. None has a vote.

    python3 after.py table TRACKS.pkl [...]     context.csv: the course of earlier recordings, and tracks lost shortly before each newcomer
    python3 after.py                            all attacks"""
import collections
import csv
import sys
from pathlib import Path

import numpy as np

from newcomer_course import BACK, FIRST, FIRST_FOR, GROUP, HERE, OWN, TEST, arrays, load, move, say, slope

EARLIER = (0.2, 1.5)                                    # hours before the newcomer's recording


def context(paths):
    sys.path[:0] = [str(HERE.parent / "adeon")]
    import heading
    with open(HERE / "context.csv", "w", newline="") as f:
        o = csv.writer(f)
        o.writerow("deployment day hour newcomer start earlier_east earlier_north earlier_whales earlier_recordings lost_before lost_degrees lost_range_ratio".split())
        want = {(x["deployment"], x["day"], x["hour"], x["newcomer"]) for x in csv.DictReader(open(HERE / "whales.csv"))}
        for path in paths:
            Q = heading.read(path)
            speeds = []
            for q in Q:                                 # each whale of a recording in windows of 150 s
                L = []
                for j, w in enumerate(q["whales"]):
                    for k in range(int(w["t"][-1] // FIRST_FOR) + 1):
                        m = move(w, k * FIRST_FOR, (k + 1) * FIRST_FOR)
                        if m:
                            L.append((j, m))
                speeds.append((q["hour"], L))
            for q in Q:
                before = [(h, L) for h, L in speeds if EARLIER[0] < q["hour"] - h <= EARLIER[1] and L]
                A, b = np.eye(2) / GROUP, np.zeros(2)
                for _, L in before:
                    for _, m in L:
                        t, r, v, e = np.radians(m[4]), m[5] / 1000, [m[0], m[1]], np.hypot(m[2:4], [0.05 + 0.1 * m[5] / 1000, 0.05])
                        if abs(v[0]) > 4:
                            v[0], e[0] = 0, 9
                        u = np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])
                        A, b = A + (u.T / (e ** 2 + OWN)) @ u, b + (u.T / (e ** 2 + OWN)) @ np.array(v)
                m = np.linalg.solve(A, b)
                for i, w in enumerate(q["whales"]):
                    key = (Path(path).stem, q["day"][3:], f"{q['hour']:.4f}", str(i))
                    if key not in want:
                        continue
                    start, lost = w["t"][0], (999, 180, 9)
                    for j, v in enumerate(q["whales"]):  # a track that ended before this one began, by the least angle
                        gap = start - v["t"][-1]
                        if j != i and 0 <= gap < 300:
                            a = abs((v["az"][-1] - w["az"][0] + 180) % 360 - 180)
                            if a < lost[1]:
                                lost = (gap, a, np.median(w["r"][:20]) / np.median(v["r"][-20:]))
                    o.writerow([*key, round(start), *np.round(m, 3), sum(len({j for j, _ in L}) for _, L in before), len(before), round(lost[0]), round(lost[1], 1), round(lost[2], 2)])


def without(C, test):
    return [c for c in C if not test(c)]


def fit2(C, name):
    """newcomer on the hunters now and on the course of earlier recordings, both at once"""
    C = [c for c in C if c["earlier_whales"]]
    A, b = np.array([c["A"] for c in C]), np.array([c["b"] for c in C])
    X = np.stack([np.array([c["m"] for c in C]), np.array([c["earlier"] for c in C])], -1)              # n, 2, 2
    G, H = np.einsum("nia,nij,njb->nab", X, A, X), np.einsum("nia,ni->na", X, b)
    day = np.unique([c["day"] for c in C], return_inverse=True)[1]
    g, h = np.array([G[day == d].sum(0) for d in range(day.max() + 1)]), np.array([H[day == d].sum(0) for d in range(day.max() + 1)])
    k = np.random.default_rng(1).integers(len(g), size=(4000, len(g)))
    z = np.array([np.linalg.lstsq(g[q].sum(0), h[q].sum(0), rcond=None)[0] for q in k])
    s, lo, hi = np.linalg.solve(g.sum(0), h.sum(0)), *np.percentile(z, [2.5, 97.5], axis=0)
    alone = [H[:, i].sum() / G[:, i, i].sum() for i in (0, 1)]
    c = np.einsum("ni,ni->n", X[:, :, 0], X[:, :, 1]) / np.linalg.norm(X[:, :, 0], axis=1) / np.linalg.norm(X[:, :, 1], axis=1)
    print(f"{name:52s} hunters now {s[0]:+.2f} ({lo[0]:+.2f} to {hi[0]:+.2f}), earlier course {s[1]:+.2f} ({lo[1]:+.2f} to {hi[1]:+.2f}); alone {alone[0]:+.2f} and {alone[1]:+.2f}; {len(C)} newcomers, {len(g)} days, both courses alike by {np.mean(c):+.2f}")


def forecast(C, s, name):
    """how much better the newcomer's velocity is foretold with a slope fixed on 2018-2019 than by 'no idea where', in log likelihood"""
    D = []
    for c in C:
        for i in (0, 1):
            e2 = c["e"][i] ** 2 + OWN
            y, x, x0 = c["v"][i], s * c["u"][i] @ c["m"], 0.0
            D.append((c["day"], (y - x0) ** 2 / e2 / 2 - (y - x) ** 2 / e2 / 2, (y - x0) ** 2 / e2, (y - x) ** 2 / e2))
    day = np.unique([d[0] for d in D], return_inverse=True)[1]
    x = np.array([d[1:] for d in D])
    g = np.array([x[day == d].sum(0) for d in range(day.max() + 1)])
    k = np.random.default_rng(1).integers(len(g), size=(4000, len(g)))
    r = 1 - g[k][:, :, 2].sum(1) / g[k][:, :, 1].sum(1)
    print(f"{name:52s} slope {s:.2f} fixed: squared error {1 - g[:, 2].sum() / g[:, 1].sum():+.1%} less ({np.percentile(r, 2.5):+.1%} to {np.percentile(r, 97.5):+.1%}), {(g[:, 0] > 0).sum()} of {len(g)} days better")


def angles(C, name):
    """angle between the newcomer's way and that of the hunters, for well measured and moving ones only"""
    D = [c for c in C if c["e"].max() < 0.5 and np.hypot(*c["v"]) > 0.5 and np.hypot(*c["m"]) > 0.3]
    a = np.array([abs(np.degrees(np.angle(np.exp(1j * (np.arctan2(*(c["u"].T @ c["v"])[::-1]) - np.arctan2(*c["m"][::-1])))))) for c in D])
    print(f"{name:52s} {len(a)} newcomers on {len({c['day'] for c in D})} days: middle angle {np.median(a):.0f} degrees (chance 90), within 45: {(a < 45).mean():.0%} (chance 25%), more than 90: {(a > 90).mean():.0%} (chance 50%)")


def main():
    info = {(x["deployment"], x["day"], f"{float(x['hour']):.4f}", x["newcomer"]): x for x in csv.DictReader(open(HERE / "context.csv"))}
    kinds = {(x["recorder"][:3].lower() + x["recorder"][-3:], x["day"]): x for x in csv.DictReader(open(HERE.parent / "which-animal" / "kinds.csv"))}
    raw = collections.defaultdict(list)
    for x in csv.DictReader(open(HERE / "whales.csv")):
        raw[x["deployment"], x["day"], f"{float(x['hour']):.4f}", x["newcomer"]].append(x)
    byplace = collections.defaultdict(list)
    for k, L in raw.items():
        n = next(x for x in L if x["role"] == "new")
        byplace[k[0][:3] + k[1], f"{float(k[2]):.4f}", float(n["depth"]), float(n["bearing"])] = (k, L)

    def rich(dep, **kw):
        """newcomers of load(), with what context.csv knows of them"""
        out = []
        for c in load(dep, **kw):
            b = np.degrees(np.arctan2(c["u"][0, 1], c["u"][0, 0])) % 360
            k, L = next(v for q, v in byplace.items() if q[0] == c["day"] and q[1] == f"{c['h']:.4f}" and q[2] == c["depth"] and abs((q[3] - b + 180) % 360 - 180) < 0.02)
            x, n = info[k], next(x for x in L if x["role"] == "new")
            p = lambda z: float(z["range"]) / 1000 * np.array([np.cos(np.radians(float(z["bearing"]))), np.sin(np.radians(float(z["bearing"])))])
            out.append(dict(c, earlier=np.array([float(x["earlier_east"]), float(x["earlier_north"])]), earlier_whales=int(x["earlier_whales"]), lost=(float(x["lost_before"]), float(x["lost_degrees"]), float(x["lost_range_ratio"])),
                            near=min(np.hypot(*(p(z) - p(n))) for z in L if z["role"] == "hunter"), kind=kinds.get((k[0], k[1]), {})))
        return out

    T, E = rich(TEST), rich(FIRST)
    print("ONE WHALE TAKEN FOR TWO?")
    say("  as scored", T)
    say("  hunters 60 degrees away and more", rich(TEST, degrees=60))
    say("  hunters 90 degrees away and more", rich(TEST, degrees=90))
    say("  both sets of seasons, 90 degrees and more", rich(TEST + FIRST, degrees=90))
    say("  no hunter within 1 km", without(T, lambda c: c["near"] < 1))
    say("  no track lost within 5 minutes and 20 degrees before", without(T, lambda c: c["lost"][1] < 20))
    print("DOES THE RECORDER MAKE IT?")
    for C, name in ((T, "test"), (E, "2018-2019")):
        s = slope(C, 200)[0]
        rng, z = np.random.default_rng(3), []
        for _ in range(2000):                           # speeds along and across the line of sight from a newcomer of another day
            D = []
            for c in C:
                far = [d for d in C if d["place"] == c["place"] and d["day"] != c["day"]] or [c]
                d = far[rng.integers(len(far))]
                D.append(dict(c, b=(c["u"].T / (d["e"] ** 2 + OWN)) @ d["v"], A=(c["u"].T / (d["e"] ** 2 + OWN)) @ c["u"]))
            A, b, m, _ = arrays(D)
            z.append((m * b).sum() / np.einsum("ni,nij,nj->", m, A, m))
        print(f"  {name}: newcomers of other days, seen from the recorder as they were: {np.mean(z):+.2f}, 97.5% below {np.percentile(z, 97.5):+.2f}, seen {s:+.2f}, as high in {np.mean(np.array(z) >= s):.1%}")
    print("OTHER ANIMALS?")
    for name, C in (("test", T), ("2018-2019", E)):
        n = collections.Counter(c["kind"].get("kind") or "open" for c in C)
        print(f"  {name}: newcomers by kind of day {dict(n)}")
        say(f"  {name}, without days of other animals", without(C, lambda c: c["kind"].get("kind") == "other"))
        say(f"  {name}, sure days only", without(C, lambda c: c["kind"].get("kind") != "sperm"))
    print("ONLY WHAT THE GROUP DID BEFORE?")
    fit2(T, "  test")
    fit2(E, "  2018-2019")
    fit2(T + E, "  all")
    print("HOW MUCH IS FORETOLD?")
    s = slope(load(FIRST), 200)[0]
    forecast(T, s, "  test, slope of 2018-2019")
    angles(T, "  test")
    angles(E, "  2018-2019")
    print("EACH DAY LEFT OUT")
    z = {d: slope(without(T, lambda c: c["day"] == d), 200)[0] for d in {c["day"] for c in T}}
    print(f"  slope {min(z.values()):+.2f} (without {min(z, key=z.get)}) to {max(z.values()):+.2f} (without {max(z, key=z.get)})")


if __name__ == "__main__":
    context(sys.argv[2:]) if sys.argv[1:2] == ["table"] else main()
