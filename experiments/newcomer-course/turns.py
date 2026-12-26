"""Can a recorder that turns make the likeness of elsewhere.py? See plan-turns.md.

    python3 turns.py count stretches.csv     rates of ships and newcomers, no score
    python3 turns.py score stretches.csv     the tries, once

stretches.csv: experiments/recorder-turns/stretches.csv of #3294 at 6b429cd3216, by @sergey-nechaev"""
import collections
import csv
import sys

import numpy as np

import elsewhere as E

TRIES, STEADY, WRONG = 2000, 0.2, 3.0
SITES = {"vac": "VAC", "hat": "HAT", "jax": "JAX", "chb": "CHB"}


def rates(path):
    """degrees a minute that passing ships leave over, by place. all: as in the plan of #3294. heard: without 3 degrees a minute and more, where another sound was followed"""
    out = {"all": collections.defaultdict(list), "heard": collections.defaultdict(list)}
    for r in csv.DictReader(open(path)):
        x = float(r["left_over"])
        if float(r["by_wrong_place"]) < STEADY:
            for kind in ("all", "heard"):
                if kind == "all" or abs(x) < WRONG:
                    out[kind][r["recorder"][:3]].append(x)
                    out[kind]["every"].append(x)
    return {k: {p: np.array(v) for p, v in d.items()} for k, d in out.items()}


def tries(C, u, rate, n=TRIES, seed=11):
    """newcomers with hunters of another encounter, at the same place where there is one. rate(place, random numbers) is added to all whales of a recording, degrees a minute"""
    rng, out = np.random.default_rng(seed), []
    site = np.array([c[0] for c in C])
    other = [np.flatnonzero((u != u[i]) & (site == site[i])) for i in range(len(C))]
    other = [o if len(o) else np.flatnonzero(u != u[i]) for i, o in enumerate(other)]
    for _ in range(n):
        turn, K = {}, []
        for c, o in zip(C, other):
            r = turn.setdefault(c[:2], rate(c[0], rng) / 60)
            K.append((*c[:2], (c[2][0] + r, c[2][1]), [(h[0], h[1] + r, *h[2:]) for h in C[rng.choice(o)][3]]))
        a, b = E.parts(K)
        out.append(a.sum() / b.sum())
    return np.array(out)


if __name__ == "__main__":
    R = E.load([E.HERE.parent / f"{x}.csv.gz" for x in E.INSIDE + E.SOUTH])
    C = E.cases(R)
    u = E.encounters(C, R)
    ship = rates(sys.argv[2])
    if sys.argv[1] == "count":
        for k, d in ship.items():
            print(k, {p: f"{len(v)} stretches, root mean square {np.sqrt((v * v).mean()):.2f}" for p, v in sorted(d.items())})
        print(collections.Counter(c[0] for c in C))
        sys.exit()
    of = lambda kind: lambda place, rng: rng.choice(ship[kind][SITES.get(place, "every")])
    north, south = np.array([c[0].startswith("aeon") for c in C]), np.array([c[0] in SITES for c in C])
    for name, m in (("THE TEST: seven places", north | south), ("no vote: Gulf of Maine", north), ("no vote: Virginia to Charleston Bump", south), ("no vote: Virginia canyons", np.array([c[0] == "vac" for c in C]))):
        D, w = [c for c, k in zip(C, m) if k], u[m]
        a, b = E.parts(D)
        s = a.sum() / b.sum()
        print(f"{name}: {len(D)} newcomers, likeness {s:+.3f}", flush=True)
        for label, rate in [("no turn", lambda p, r: 0.0), ("turns as ships allow, rule of #3294", of("all")), ("the same, wrong sounds left out", of("heard"))] + [(f"made-up turns of {q} degrees a minute", lambda p, r, q=q: r.normal(0, q)) for q in (0.25, 0.5, 0.75, 1.0, 1.4, 2.0)]:
            x = tries(D, w, rate)
            p = (x >= s).mean()
            print(f"    {label:42s} {x.mean():+.2f} ({np.percentile(x, 2.5):+.2f} to {np.percentile(x, 97.5):+.2f}), as high as the whales in {p:.1%}", flush=True)
            if name.startswith("THE TEST") and label.startswith("the same"):
                print("    BY THE RULE:", "A TURN ALONE DOES NOT MAKE IT" if p < 0.05 else "A TURN STAYS POSSIBLE")
