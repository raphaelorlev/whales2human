"""Check the listed pair clock offsets against codas logged on both tags (no click or depth outcome is read).

python3 -I experiments/partner-coda-first-click/offsets.py RETAG.csv"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

C = lib.codas(sys.argv[1])
for (a, b), listed in lib.PAIRS.items():
    if a not in C or b not in C:
        print(f"{a}/{b}: listed {listed:.2f}; codas on {a}: {len(C.get(a, []))}, on {b}: {len(C.get(b, []))} -> no check")
        continue
    for w in (60.0, 3000.0):
        off, n, rng = lib.match_offset(C[a], C[b], listed, w)
        print(f"{a}/{b}: listed {listed:.2f}; search +-{w:.0f} s: matched {n}, median {off}, range {rng}")
    print("   coverage", a, [(round(s), round(e)) for s, e in lib.coverage(C[a])])
    print("   coverage", b, [(round(s), round(e)) for s, e in lib.coverage(C[b])])
