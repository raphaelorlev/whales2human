"""Post hoc diagnostic (written after score.txt): where does the held-out loss of group A come from?

python3 -I experiments/partner-coda-first-click/diagnose.py RETAG.csv CLALL.txt S06_FOLDER --out diagnose.txt"""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import score as S  # noqa: E402

if "--out" in sys.argv:
    sys.stdout = open(sys.argv[sys.argv.index("--out") + 1], "w")
C = lib.codas(sys.argv[1])
tags = sorted({t for pair in lib.PAIRS for t in pair})
K = lib.clicks(sys.argv[2], tags)
Z = {t: lib.depth(sys.argv[3], t) for t in tags}
with contextlib.redirect_stdout(io.StringIO()):   # score.build prints the first click of every copied dive
    X0, info, counts, listing = S.build(C, K, Z)
C30, F30, chat, third = S.cue_features(info, listing)
y = np.array([r["ev"] for r in info], float)
g = np.array([r["group"] for r in info])
Xr = S.design(X0, chat, third)
names = ["zL", "vL", "log_elapsed", "own30", "own300", "zP", "vP", "Pclicks30", "Pclick30", "sin_h", "cos_h", "P_chat", "third30"]
for hold in "ABC":
    te, tr = g == hold, g != hold
    mr, mf = S.fit(Xr[tr], y[tr]), S.fit(np.c_[Xr[tr], C30[tr]], y[tr])
    lr, _ = S.loglik(mr, Xr[te], y[te])
    lf, _ = S.loglik(mf, np.c_[Xr[te], C30[te]], y[te])
    d = (lf - lr) / np.log(2)
    print(f"held out {hold}: total {d.sum():+.3f} bits; C30=1 bins {d[C30[te] == 1].sum():+.3f}; C30=0 bins {d[C30[te] == 0].sum():+.3f}")
    print("   C30 coef (std) trained on the others:", round(mf[0][-1], 3))
    print("   rival coefs (std):", dict(zip(names, np.round(mr[0][1:], 2))))
    print("   full  coefs (std):", dict(zip(names + ["C30"], np.round(mf[0][1:], 2))))
    print("   third30 sd train", round(mf[2][-2], 4))

# Model-free check: expected first clicks in cue bins from the hazard of no-cue bins in the same 30-s elapsed band
el = np.array([r["b"] - r["dive"][1] for r in info])
band = (el // 30).astype(int)
exp = 0.0
for k in np.unique(band[C30 == 1]):
    base = (band == k) & (C30 == 0)
    h = y[base].mean() if base.any() else np.nan
    exp += h * ((band == k) & (C30 == 1)).sum()
print(f"\nElapsed-band matched: observed first clicks in C30 bins {int(y[C30 == 1].sum())}, expected {exp:.2f}")
zb = (X0[:, 0] // 50).astype(int)
exp2, cells = 0.0, 0
for i in np.flatnonzero(C30 == 1):
    base = (band == band[i]) & (zb == zb[i]) & (C30 == 0)
    if base.any():
        exp2 += y[base].mean()
        cells += 1
print(f"Elapsed band x listener depth band (50 m) matched: expected {exp2:.2f} over {cells} of {int(C30.sum())} cue bins with a no-cue match")
# Added after review (post hoc): the same matched count only among steps within 60 s of an annotated partner excerpt
spans = {t: lib.coverage(C[t]) for t in C}
near = np.array([any(s - 60 <= r["b"] - r["shift"] <= e + 60 for s, e in spans[r["P"]]) for r in info])
exp3, cells3 = 0.0, 0
for i in np.flatnonzero((C30 == 1) & near):
    base = (band == band[i]) & (zb == zb[i]) & (C30 == 0) & near
    if base.any():
        exp3 += y[base].mean()
        cells3 += 1
print(f"Within 60 s of a partner excerpt, elapsed x depth matched: observed {int(y[(C30 == 1) & near].sum())}, expected {exp3:.2f} "
      f"over {cells3} of {int(((C30 == 1) & near).sum())} cue steps with a match; no-cue steps there {int(((C30 == 0) & near).sum())}, events {int(y[(C30 == 0) & near].sum())}")
# Added after review: first clicks lost because their step was dropped for partner coverage
print("Dives at risk whose first click fell in a dropped step:", counts["risk"] - counts["censored"] - int(y.sum()))
dives_cue = sorted({r["dive"] for r, c in zip(info, C30) if c})
print("   cue dives", len(dives_cue), "with first click in a cue bin", len({info[i]["dive"] for i in range(len(info)) if C30[i] and y[i]}))
