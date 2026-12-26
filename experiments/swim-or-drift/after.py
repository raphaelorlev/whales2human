"""Later looks, after the score: could the water still do it, and how much of it? No vote.

    python3 after.py"""
from drift import *


def turned(F, rng, common, slower, lasts=1.5):
    """the real whales, each turned by an angle of its own, a little slower, and then carried by a made-up current. Real speeds, real errors, no common choice"""
    places, out = collections.defaultdict(list), {}
    for k in F:
        places[k[0][:3]].append(k)
    for K in places.values():
        c, before = rng.normal(size=2), None
        for k in sorted(K, key=lambda z: (z[2], z[0])):
            if before is not None:
                r = np.exp(-(k[2] - before) / lasts)
                c = r * c + np.sqrt(1 - r * r) * rng.normal(size=2)
            before, made, angle = k[2], collections.defaultdict(dict), {}
            for w in F[k]:
                for i, q in F[k][w].items():
                    a = angle.setdefault(i, rng.uniform(0, 2 * np.pi))
                    # turning a measured velocity keeps its two parts and errors and turns its two directions
                    u = q["u"] @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
                    made[w][i] = {**q, "u": u, "v": q["v"] * slower + u @ c * np.sqrt(common)}
            out[k] = made
    return out


def scaled(F, rng, part):
    """an error of the distance common to a recording: all speeds too large or too small by the same part"""
    return {k: {w: {i: {**q, "v": q["v"] * f} for i, q in v.items()} for w, v in W.items()} for (k, W), f in zip(F.items(), np.exp(rng.normal(0, part, len(F))))}


def two(job):
    F, seed, factor, kw = job
    rng = np.random.default_rng(seed)
    if "slower" in kw:
        H = turned(F, rng, **kw)
    else:
        kw = dict(kw)
        part, shape = kw.pop("range_error", 0), kw.pop("lost", 0)
        H = world(F, rng, **kw)
        if part:
            H = scaled(H, rng, part)
        if shape:                                   # fast whales are measured worse and lose their vote
            for W in H.values():
                for v in W.values():
                    for q in v.values():
                        q["e"] = q["e"] * np.exp(shape * (np.hypot(*q["v"]) - 1.2))
    R = rows(H)
    return (*interval(R, factor=factor, draws=300)[:5], *moments(R))


def fit(pool, F, want, factor, **kw):
    real = kw.pop("real", False)
    p = dict(common=want[2] * 1.5, slower=0.7) if real else dict(common=want[2] * 1.5, mean=want[0] * 0.9, sd=want[1] * 0.8)
    for _ in range(8):
        got = np.mean([z[5:] for z in pool.map(two, [(F, 900 + s, factor, {**p, **kw}) for s in range(32)])], 0)
        q = dict(common=p["common"] * np.clip(want[2] / got[2], 0.6, 1.6))
        p = {**q, "slower": max(0.1, p["slower"] * np.clip(want[0] / got[0], 0.7, 1.3))} if real else {
            **q, "mean": max(0.15, p["mean"] + 0.8 * (want[0] - got[0])), "sd": np.clip(p["sd"] * np.clip(want[1] / got[1], 0.7, 1.4), 0.03, 1.0)}
    return {**p, **kw}


if __name__ == "__main__":
    F1, F3 = ({k: {w: dict(v) for w, v in W.items()} for k, W in load(d).items()} for d in (TEST, FIRST + TEST))
    print("Do the fast whales lose their vote? Windows by speed over the ground, and how many of them are good to 0.35 m/s")
    q = [(np.hypot(*q["v"]), q["e"].max()) for W in F1.values() for v in W.values() for q in v.values() if q["e"][0] < 1]
    s, e = np.array(q).T
    for lo, hi in ((0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 3)):
        k = (s >= lo) & (s < hi)
        print(f"  {lo} to {hi} m/s: {k.sum()} windows, {(e[k] <= WORST).mean():.0%} have a vote, middle error {np.median(e[k]):.2f} m/s")
    print("Is it chance that one half of the whales is counted? Other random numbers for the drawn days")
    R = rows(F1)
    print("  widened upper end", " ".join(f"{interval(R, seed=s)[4]:+.3f}" for s in range(1, 10)), "against", WATER)
    with Pool(4) as pool:
        for name, F in (("the test", F1), ("all three seasons", F3)):
            R = rows(F)
            got, want, factor = interval(R), moments(R), widening(parts(R)[2])
            print(f"{name}: share by speed {got[0]:+.3f} ({got[1]:+.2f} to {got[2]:+.2f}), widened {got[3]:+.2f} to {got[4]:+.2f}. In how many of 400 made-up worlds is it as small as that?")
            for what, kw in (("all water", dict(water=1.0)), ("three quarters water", dict(water=0.75)), ("half water", dict(water=0.5)), ("a third water", dict(water=1 / 3)), ("a quarter water", dict(water=0.25)), ("a tenth water", dict(water=0.1)), ("no water", dict(water=0.0)),
                             ("real whales, turned at random and carried", dict(real=True)), ("all water, fast whales lose their vote", dict(water=1.0, lost=0.5)),
                             ("no water, distances of a recording wrong by 15%", dict(water=0.0, range_error=0.15)),
                             ("no water, those on the common way 30% faster", dict(water=0.0, faster=0.3)),
                             ("a current, and whales that choose to go with it, a little", dict(water=1.0, head=-0.3)), ("a current, and whales that choose to go with it, more", dict(water=1.0, head=-0.6))):
                p = fit(pool, F, want, factor, **kw)
                Z = np.array(pool.map(two, [(F, s, factor, p) for s in range(400)]))
                print(f"  {what:58s} {np.median(Z[:, 0]):+.2f} (90%: {np.percentile(Z[:, 0], 5):+.2f} to {np.percentile(Z[:, 0], 95):+.2f}), as small in {(Z[:, 0] <= got[0]).mean():6.1%}, as large in {(Z[:, 0] >= got[0]).mean():6.1%}"
                      f" | speed {Z[:, 5].mean():.2f} spread {Z[:, 6].mean():.2f} common {Z[:, 7].mean():.3f}, common velocity made {p['common']:.2f}, own speed {p.get('mean', 0):.2f}", flush=True)
