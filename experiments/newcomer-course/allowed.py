"""python3 allowed.py    what turns as small as the whales at the entrance allow (still.py) would do to T-2233 and T-3175. After the scores, no vote"""
import elsewhere as E
import ships_gulf as G
import turns_on as T

RATES, TRIES, SEEDS = (0.15, 0.17, 0.2, 0.23, 0.25, 0.3), 4000, (51, 52)

if __name__ == "__main__":
    P, pr, pe, q = G.together()
    print(f"T-2233, two whales heard at the same time inside the Gulf, {len(P)} pairs, likeness {q:+.3f}. Strangers with a turn of")
    for v in RATES:
        G.show(f"{v} degrees a minute", G.tries(P, pr, pe, lambda r: r.normal(0, v), TRIES, SEEDS[0]), q)
    for name, paths in (("inside the Gulf", E.INSIDE), ("at all seven places", E.INSIDE + E.SOUTH)):
        R = E.load([E.HERE.parent / f"{x}.csv.gz" for x in paths])
        C = E.cases(R)
        a, b = E.parts(C)
        s = a.sum() / b.sum()
        print(f"T-3175, {len(C)} new whales {name}, likeness {s:+.3f}. Strangers with a turn that goes on for all ten minutes")
        for v in RATES:
            G.show(f"{v} degrees a minute", T.tries(C, E.encounters(C, R), T.made(v, 1), TRIES, SEEDS[1]), s)
