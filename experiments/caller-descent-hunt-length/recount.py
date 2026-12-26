"""Second program, written from plan.md without reusing score.py: pandas loaders, scipy.io directly with the
s06.py fault list applied by hand, a vectorised onset search and numpy.polyfit-free normal equations.

python3 -I experiments/caller-descent-hunt-length/recount.py REPO D"""
import os, sys
import numpy as np
import pandas as pd
from scipy.io import loadmat

REPO, D = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(REPO, "tools"))
from s06 import FAULTS, END  # constants only

DEVDAYS = {(14, 106), (14, 114), (14, 119), (15, 61), (15, 78), (15, 85), (15, 90)}


def bridge(p, fs, faults):
    good = np.ones(len(p), bool)
    w = round(fs)
    for a, b in faults:
        good[max(0, round(a * fs) - w):round(b * fs) + w + 1] = False
    x = np.arange(len(p))
    q = p.copy()
    q[~good] = np.interp(x[~good], x[good], p[good])
    return q


def depth(tag):
    names = [f for f in os.listdir(os.path.join(D, "S06")) if f.startswith(tag + "prh")]
    if not names:
        return None
    m = loadmat(os.path.join(D, "S06", names[0]), variable_names=["p", "fs"])
    fs, p = float(m["fs"].squeeze()), m["p"].astype(float).ravel()
    p = bridge(p, fs, FAULTS.get(tag, []))
    if tag in END:
        p = p[:int(END[tag] * fs)]
    secs = int((len(p) - 1) / fs)
    out = np.empty(secs)
    for s in range(secs):
        i = round(s * fs)
        out[s] = np.median(p[max(0, i - 4):i + 1]) if i >= 4 else np.median(np.r_[np.full(4 - i, p[0]), p[:i + 1]])
    out[out > 2000] = np.nan
    lim = {"sw15_091a": 6420, "sw15_078c": 16346}.get(tag)
    return out[:lim] if lim else out


def first_run(t):
    if len(t) < 21:
        return None
    g = np.diff(t)
    W = np.lib.stride_tricks.sliding_window_view(g, 20)
    ok = (W.max(1) <= 2) & (np.median(W, 1) >= .4)
    i = np.flatnonzero(ok)
    return t[i[0]] if len(i) else None


tab = pd.read_csv(os.path.join(D, "S01/retag.csv"), usecols=["Tag", "TsTo", "Focal", "Date"])
tab = tab[tab.Focal.notna()]
tab["key"] = "sw" + tab.Date.str[-2:] + "_" + tab.Tag.str[2:]
cl = pd.read_csv(os.path.join(D, "S429C/clall.txt"), sep=r"\s+", na_values="NA")
cl = cl.dropna(subset=["z"])

rows = []
for key, g in tab.groupby("key"):
    z = depth(key)
    name = "sw16_134ad" if key == "sw16_134a" else key
    k = cl[cl.tag == name].sort_values("sss")
    if z is None or k.empty:
        continue
    t, zz = k.sss.to_numpy(), k.z.to_numpy()
    sel = t < len(z) - 1
    di = z[t[sel].astype(int)]
    if np.nanmedian(np.abs(di - zz[sel])) > 20:
        print(key, "dropped by depth check")
        continue
    own, heard = g.TsTo[g.Focal == 1].to_numpy(), g.TsTo[g.Focal == 0].to_numpy()
    under = np.r_[False, np.where(np.isnan(z), False, z > 10), False].astype(int)
    starts, ends = np.flatnonzero(np.diff(under) == 1), np.flatnonzero(np.diff(under) == -1) - 1
    last = None
    for a, b in zip(starts, ends):
        if a == 0 or b + 1 >= len(z) or np.nanmax(z[a:b + 1]) < 300 or np.isnan(z[a - 1]) or np.isnan(z[b + 1]):
            continue
        inside = t[(t >= a) & (t <= b)]
        F = first_run(inside)
        if F is None or inside[-1] - F < 60:
            continue
        s = int(F)
        if s < 31 or np.isnan(z[[s, s - 1, s - 31]]).any():
            continue
        L = inside[-1]
        prior = t[t < a]
        rows.append(dict(key=key, day=(int(key[2:4]), int(key[5:8])), y=np.log(L - F), zF=z[s], vF=(z[s - 1] - z[s - 31]) / 30,
                         E=np.log(F - a), P=np.log(last[1] - last[0]) if last and a - last[1] <= 7200 else np.nan,
                         G=np.log(min(a - prior[-1], 7200)) if len(prior) else np.log(7200),
                         own=float(((own >= a) & (own < F)).any()), heard=float(((heard >= a) & (heard < F)).any())))
        last = (F, L)

df = pd.DataFrame(rows)
df["dev"] = df.day.isin(DEVDAYS)
dev, lat = df[df.dev], df[~df.dev]
print(f"dev {len(dev)} hunts {int(dev.own.sum())} own-cued; later {len(lat)} hunts {int(lat.own.sum())} own-cued")
Pm = dev.P.mean()


def X(d, cue):
    cols = [np.ones(len(d)), d.zF, d.vF, d.E, d.P.fillna(Pm), d.P.isna().astype(float), d.G] + ([d[cue]] if cue else [])
    return np.column_stack(cols)


def ols(d, cue):
    A = X(d, cue)
    return np.linalg.solve(A.T @ A, A.T @ d.y.to_numpy())


bR, bC = ols(dev, None), ols(dev, "own")
mR = np.mean((lat.y - X(lat, None) @ bR) ** 2)
mC = np.mean((lat.y - X(lat, "own") @ bC) ** 2)
print(f"dev own coefficient {bC[-1]:+.4f}; later MSE R {mR:.4f} C {mC:.4f} dMSE {mR - mC:+.5f}")
bH = ols(dev, "heard")
print(f"later dMSE R+heard vs R {mR - np.mean((lat.y - X(lat, 'heard') @ bH) ** 2):+.5f}")

# POST HOC, added after the independent review: checksums, and the verdict recomputed here (own bootstrap and
# leave-one-date-out), with numpy's default_rng but a different resampling loop from score.py.
import hashlib
for rel, h in (("S01/retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
               ("S429C/clall.txt", "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")):
    got = hashlib.sha256(open(os.path.join(D, rel), "rb").read()).hexdigest()
    print(rel, "checksum ok" if got == h else "CHECKSUM DIFFERS")
dates = sorted(dev.day.unique())
rng, bs = np.random.default_rng(11), []
while len(bs) < 2000:
    pick = rng.integers(0, len(dates), len(dates))
    s = pd.concat([dev[dev.day == dates[i]] for i in pick])
    if 0 < s.own.sum() < len(s):
        A = np.column_stack([np.ones(len(s)), s.zF, s.vF, s.E, s.P.fillna(s.P.mean()), s.P.isna().astype(float), s.G, s.own])
        bs.append(np.linalg.lstsq(A, s.y.to_numpy(), rcond=None)[0][-1])
lo, hi = np.percentile(bs, [2.5, 97.5])
print(f"dev own coefficient 95% date bootstrap {lo:+.4f} to {hi:+.4f}")
lodo = []
for d in sorted(lat.day.unique()):
    s = lat[lat.day != d]
    lodo.append(np.mean((s.y - X(s, None) @ bR) ** 2) - np.mean((s.y - X(s, "own") @ bC) ** 2))
print("later leave-one-date-out dMSE:", " ".join(f"{v:+.5f}" for v in lodo))
print("verdict:", "NOTHING TO HOLD" if lo <= 0 <= hi else "development interval excludes zero; see score.py for the later criteria")
