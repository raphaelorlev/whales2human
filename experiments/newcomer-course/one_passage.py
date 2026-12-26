"""How much hangs on one passage? Proposed by @sergey-nechaev (#3294): the first reading of ships_gulf.py without recording 20230610T062117Z at Wilkinson
Basin, where the heard bearing of a ship runs by about 20 degrees from the true one and comes back. After the score, no vote

    python3 one_passage.py stretches.csv"""
import csv
import sys

import numpy as np

import elsewhere as E
import ships_gulf as G
import turns_on as T

LEFT_OUT, LAG = "20230610T062117Z", 360

if __name__ == "__main__":
    R = E.load([E.HERE.parent / f"{x}.csv.gz" for x in E.INSIDE])
    C = E.cases(R)
    u = E.encounters(C, R)
    a, b = E.parts(C)
    s = a.sum() / b.sum()
    rows = list(csv.DictReader(open(sys.argv[1])))
    for name, keep in (("all passages", rows), (f"without {LEFT_OUT}", [r for r in rows if r["recording"] != LEFT_OUT])):
        path = E.HERE / "stretches.tmp"
        with open(path, "x", newline="") as f:                              # "x": stops if there is such a file, never overwrites one
            w = csv.DictWriter(f, rows[0])
            w.writeheader()
            w.writerows(keep)
        who, V = T.neighbours(path, LAG, wrong=999)
        path.unlink()
        x = T.tries(C, u, lambda r: V[r.integers(len(V))], G.TRIES, 33)
        p = [T.redraw((C, u, s, who, V, k)) for k in range(G.REDRAWS)]
        print(f"{name}: {len(V)} pairs {LAG} s apart, likeness of the two turns {(V[:, 0] * V[:, 1]).sum() / np.sqrt((V[:, 0] ** 2).sum() * (V[:, 1] ** 2).sum()):+.2f}")
        G.show("strangers with such turns", x, s)
        print(f"    passages drawn again: 95% below {np.percentile(p, 95):.1%}", flush=True)
