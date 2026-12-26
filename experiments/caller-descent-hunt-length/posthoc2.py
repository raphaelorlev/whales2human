"""POST HOC, 26 December 2026, after a second review. Not part of the frozen plan; no verdict rests on it.
(1) every deep dive of the full records, with the two cuts of plan rule 3 lifted, by fate; (2) the score with those
hunts restored; (3) the score hunt by hunt; (4) hunts outside the annotated span of their tag; (5) the centre of the
shuffle null; (6) refits with intervals; (7) what size of effect the later sample could show.

python3 -I experiments/caller-descent-hunt-length/posthoc2.py REPO D"""
import glob, os, sys
import numpy as np

sys.argv = sys.argv[:3]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S

PLAN_CUT = dict(S.CUT)
SKIP_91A, LOST_91A = 6432, 11.23      # T-429: the click file counts 11.23 s that depth and codas of sw15_091a skip
SKIP_78C = 16346                      # T-429: depth and clicks skip 9 to 17 s; the coda clock was not checked after it


def fates(tag, z, k):
    """One row per deep dive: D0, last second, fate under the plan's rules on the record z."""
    t, out = k[:, 0], []
    deep = np.nan_to_num(z, nan=0) > 10
    edge = np.flatnonzero(np.diff(np.r_[0, deep.astype(int), 0]))
    for a, b in zip(edge[::2], edge[1::2] - 1):
        if np.nanmax(z[a:b + 1]) < 300:
            continue
        if a == 0 or b >= len(z) - 1 or np.isnan(z[a - 1]) or np.isnan(z[b + 1]):
            out.append((a, b, "edge")); continue
        tt = t[(t >= a) & (t <= b)]
        F = S.onset(tt) if len(tt) >= 21 else None
        out.append((a, b, "no onset" if F is None else "short" if tt[-1] - F < 60 else "kept"))
    return out


def load(tags, C, K, cut=True, clock=False, coda_shift=0.0):
    """All hunts. cut: plan rule 3 applied. clock: clicks of sw15_091a set back by 11.23 s after its skip.
    coda_shift: seconds added to the codas of sw15_078c after its skip."""
    S.CUT.clear()
    S.CUT.update(PLAN_CUT if cut else {})
    rows, fate = [], {}
    for tag in tags:
        z, k, c = S.depth_of(tag), K[S.S429.get(tag, tag)].copy(), C[tag]
        if clock and tag == "sw15_091a":
            k[k[:, 0] > SKIP_91A, 0] -= LOST_91A
        if coda_shift and tag == "sw15_078c":
            c = {f: [x + coda_shift * (x > SKIP_78C) for x in v] for f, v in c.items()}
        k = k[k[:, 0] < len(z) - 1]
        h = S.hunts(tag, z, k, c)
        if clock and tag == "sw15_091a":        # the hunt across the skip keeps its true length on the click clock
            for i, r in enumerate(h):
                if r["F"] < SKIP_91A < r["L"]:
                    r["y"] = np.log(r["L"] - r["F"] + LOST_91A)
                    if i + 1 < len(h) and not np.isnan(h[i + 1]["P"]):
                        h[i + 1]["P"] = r["y"]
        rows += h
        fate[tag] = fates(tag, z, k)
    S.CUT.clear()
    S.CUT.update(PLAN_CUT)
    return rows, fate


def split(rows):
    return [r for r in rows if r["date"] in S.DEV], [r for r in rows if r["date"] not in S.DEV]


def boot_b(R, seed=1, extra=("own",)):
    rng, dd, out = np.random.default_rng(seed), S.by_date(R), []
    keys = sorted(dd)
    for _ in range(2000):
        X = [r for kk in rng.choice(keys, len(keys)) for r in dd[kk]]
        if 0 < sum(r["own"] for r in X) < len(X):
            out.append(S.fit(X, float(np.nanmean([r["P"] for r in X])), extra)[-1])
    return np.percentile(out, [2.5, 97.5])


def full(rows, label, null=True):
    Dv, Lt = split(rows)
    g, b0, b1, Pm = S.gain(Dv, Lt)
    m0, (lo, hi) = S.mse(Lt, b0, Pm), boot_b(Dv)
    const = float(np.mean([r["y"] for r in Dv]))
    mc = float(np.mean([(r["y"] - const) ** 2 for r in Lt]))
    print(f"{label}\n    development {len(Dv)} hunts, {sum(r['own'] for r in Dv)} cued, b {b1[-1]:+.4f} ({lo:+.4f} to {hi:+.4f}); "
          f"later {len(Lt)}, {sum(r['own'] for r in Lt)} cued")
    print(f"    later MSE: constant (development mean) {mc:.4f}, rival {m0:.4f}, rival + coda {m0 - g:.4f}; dMSE {g:+.5f} ({100 * g / m0:+.1f}%)")
    dl = S.by_date(Lt)
    rng, keys = np.random.default_rng(2), sorted(dl)
    bs = []
    for _ in range(2000):
        X = [r for kk in rng.choice(keys, len(keys)) for r in dl[kk]]
        bs.append(S.mse(X, b0, Pm) - S.mse(X, b1, Pm, ("own",)))
    lodo = [S.mse(X, b0, Pm) - S.mse(X, b1, Pm, ("own",)) for d in keys for X in [[r for r in Lt if r["date"] != d]]]
    print(f"    date bootstrap of dMSE {np.percentile(bs, 2.5):+.5f} to {np.percentile(bs, 97.5):+.5f}; "
          f"without one date {min(lodo):+.5f} to {max(lodo):+.5f}, negative in {sum(v < 0 for v in lodo)} of {len(lodo)}")
    if null:
        own, groups, rng = np.array([r["own"] for r in Lt]), {}, np.random.default_rng(3)
        for i, r in enumerate(Lt):
            groups.setdefault(r["tag"], []).append(i)
        N = []
        for _ in range(9999):
            o = own.copy()
            for ii in groups.values():
                o[ii] = rng.permutation(own[ii])
            N.append(m0 - S.mse(Lt, b1, Pm, ("own",), own=o))
        N = np.array(N)
        print(f"    within-tag shuffle: null mean {N.mean():+.5f} (5% to 95%: {np.percentile(N, 5):+.5f} to {np.percentile(N, 95):+.5f}), "
              f"p {(1 + (N >= g).sum()) / 10000:.4f}")
    return Dv, Lt, b0, b1, Pm, g


def main():
    S.verify()
    C = S.codas()
    tags = sorted(t for t in C if glob.glob(os.path.join(S.D, "S06", t + "prh*.mat")))
    if len(tags) != 22:
        sys.exit(f"{len(tags)} of 22 depth records found")
    K = S.clicks([S.S429.get(t, t) for t in tags])
    planned, _ = load(tags, C, K)
    whole, fate = load(tags, C, K, cut=False, clock=True)

    print("(1) deep dives (max >= 300 m) of the full records, by fate")
    print("tag | deep dives | record edge | no onset | short | hunts that qualify | of these removed by plan rule 3 (cued)")
    kept, tot = {(r["tag"], r["D0"]) for r in planned}, np.zeros(7, int)
    gone = [r for r in whole if (r["tag"], r["D0"]) not in kept]
    for tag in tags:
        f = [x[2] for x in fate[tag]]
        lost = [r for r in gone if r["tag"] == tag]
        row = [len(f), f.count("edge"), f.count("no onset"), f.count("short"), f.count("kept"), len(lost), sum(r["own"] for r in lost)]
        tot += row
        print("  %s | %d | %d | %d | %d | %d | %d (%d)" % (tag, *row))
    print("  all | %d | %d | %d | %d | %d | %d (%d)" % tuple(tot))
    assert len(kept) + len(gone) == tot[4] == len(whole)

    print("\n(2) the score with the hunts of plan rule 3 restored")
    Dv, Lt, b0, b1, Pm, g = full(planned, "  as planned")
    full(load(tags, C, K, cut=False)[0], "  cuts lifted, clocks as recorded", null=False)
    W = full(whole, "  cuts lifted, clicks of sw15_091a set back 11.23 s after 6,432 s (T-429)")
    cues = [r["own"] for r in whole]
    same = [s for s in range(-17, 18) if [r["own"] for r in load(tags, C, K, cut=False, clock=True, coda_shift=s)[0]] == cues]
    print(f"  codas of sw15_078c after 16,346 s moved by -17 to +17 s: cues unchanged at {len(same)} of 35 whole seconds")

    print("\n(3) the later score hunt by hunt")
    for name, (V, L, c0, c1, Q, gg) in (("as planned", (Dv, Lt, b0, b1, Pm, g)), ("cuts lifted", W)):
        X, y = S.design(L, Q)
        e = (y - X @ c0) ** 2
        i = int(np.argmax(e))
        r = L[i]
        # S429C has no license, so nothing that locates a click is printed: no time or depth of the first click, no forecast.
        Xv = S.design(V, Q)[0]
        out = ((X[i] < Xv.min(0)) | (X[i] > Xv.max(0))).any()
        print(f"  {name}: largest rival error {r['tag']} dive at {r['D0']} s: own coda {r['own']}, input of the rival outside the range of the development hunts: {'yes' if out else 'no'}, "
              f"hunt about {np.exp(r['y'] - (X @ c0)[i]):.0f} times the forecast; {100 * e[i] / e.sum():.0f}% of the squared error of {len(L)} hunts")
        one = [S.mse(R, c0, Q) - S.mse(R, c1, Q, ("own",)) for j in range(len(L)) for R in [L[:j] + L[j + 1:]]]
        print(f"    dMSE leaving out one hunt: {min(one):+.5f} to {max(one):+.5f}, positive for {sum(v > 0 for v in one)} of {len(one)} hunts")
        full(V + L[:i] + L[i + 1:], f"    {name}, without that hunt", null=False)

    print("\n(4) hunts whose dive starts after the last annotated coda (any caller) of their tag: no cue possible")
    print("tag | hunts | dive starts after the last annotated coda | first click before the first annotated coda")
    after = lambda r: r["D0"] > max(C[r["tag"]][0] + C[r["tag"]][1])
    before = lambda r: r["F"] < min(C[r["tag"]][0] + C[r["tag"]][1])
    for tag in tags:
        h = [r for r in planned if r["tag"] == tag]
        if sum(map(after, h)) + sum(map(before, h)):
            print(f"  {tag} | {len(h)} | {sum(map(after, h))} | {sum(map(before, h))}")
    print(f"  all | {len(planned)} | {sum(map(after, planned))} | {sum(map(before, planned))}; silent hunts in all {sum(1 - r['own'] for r in planned)}")
    inside = lambda R: [r for r in R if not after(r) and not before(r)]
    for name, R in (("only hunts that start before the last annotated coda", [r for r in planned if not after(r)]),
                    ("only hunts between the first and the last annotated coda", inside(planned)),
                    ("between the first and the last annotated coda, cuts of plan rule 3 lifted", inside(whole)),
                    ("only dives with an annotated coda in them (coverage control of the plan)", [r for r in planned if r["anyc"]]),
                    ("coverage control, cuts of plan rule 3 lifted", [r for r in whole if r["anyc"]])):
        V, L, c0, c1, Q, _ = full(R, "  " + name)
        L = [r for r in L if (r["tag"], r["D0"]) != ("sw16_103a", 15420)]
        print(f"    later dMSE without the hunt of (3): {S.mse(L, c0, Q) - S.mse(L, c1, Q, ('own',)):+.5f} on {len(L)} hunts")
        one = [S.fit(X, float(np.nanmean([r["P"] for r in X])), ("own",))[-1] for d in sorted(S.by_date(V)) for X in [[r for r in V if r["date"] != d]]]
        print(f"    development b without one date: {min(one):+.4f} to {max(one):+.4f}")

    print("\n(5) without sw16_134a (sw16_115b has no hunts, so dropping both tags drops only this one)")
    full([r for r in planned if r["tag"] != "sw16_134a"], "  as planned, without sw16_134a")

    print("\n(6) refits of the own-coda coefficient, 95% date bootstrap")
    for name, R in (("later dates alone", Lt), ("all 13 dates", planned)):
        lo, hi = boot_b(R)
        print(f"  {name}: {S.fit(R, float(np.nanmean([r['P'] for r in R])), ('own',))[-1]:+.4f} ({lo:+.4f} to {hi:+.4f})")
    own = lambda R: np.array([r["own"] for r in R], bool)
    y = lambda R: np.array([r["y"] for r in R])
    m1, m2, m = y(Dv)[own(Dv)].mean(), y(Dv)[~own(Dv)].mean(), y(Dv).mean()
    gc = np.mean((y(Lt) - m) ** 2) - np.mean((y(Lt) - np.where(own(Lt), m1, m2)) ** 2)
    print(f"  coda alone against a constant: development difference {m1 - m2:+.4f}, later dMSE {gc:+.5f}")

    print("\n(7) size of effect a two-group difference would show, hunts taken as independent")
    X, yy = S.design(Lt, Pm)
    e = yy - X @ b0
    out = np.delete(e, int(np.argmax(e ** 2)))
    for name, s in (("all later hunts", np.sqrt(np.mean(e ** 2))), ("without the hunt of (3)", np.sqrt(np.mean(out ** 2)))):
        for n1, n0, what in ((10, 27, "this later sample"), (17, 76, "the Azores drawing, 17 of 93 descents with a coda (T-2152)")):
            se = s * np.sqrt(1 / n1 + 1 / n0)
            print(f"  spread {s:.3f} ({name}), {n1} cued and {n0} silent, {what}: seen half the time at {100 * 1.96 * se:.0f}%, 80% of the time at {100 * 2.8 * se:.0f}%")


if __name__ == "__main__":
    main()
