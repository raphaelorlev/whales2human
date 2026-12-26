"""POST HOC, 26 December 2026. Second program for the numbers of posthoc2.py that the page quotes: hunts with the cuts of
plan rule 3 lifted, the one hunt that decides the sign, and the hunts inside the annotated span. Written without
importing score.py or posthoc2.py. Depth faults and tag-off times are the constants of tools/s06.py.

python3 -I experiments/caller-descent-hunt-length/recount2.py REPO D"""
import os, sys
import numpy as np
import pandas as pd
from scipy.io import loadmat

REPO, D = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(REPO, "tools"))
from s06 import FAULTS, END  # constants only

DEV = ["sw14_106", "sw14_114", "sw14_119", "sw15_061", "sw15_078", "sw15_085", "sw15_090"]
CUT = {"sw15_091a": 6420, "sw15_078c": 16346}


def metres(tag):
    """Median of the five samples up to each whole second, on the bridged record."""
    name = [f for f in os.listdir(os.path.join(D, "S06")) if f.startswith(tag + "prh")][0]
    m = loadmat(os.path.join(D, "S06", name), variable_names=["p", "fs"])
    fs, p = m["fs"].item(), pd.Series(m["p"].astype(float).ravel())
    for a, b in FAULTS.get(tag, []):
        p.iloc[max(0, round(a * fs) - round(fs)):round(b * fs) + round(fs) + 1] = np.nan
    p = p.interpolate(limit_direction="both").iloc[:int(END.get(tag, 1e9) * fs)]
    med = p.rolling(5, min_periods=1).median().to_numpy()
    z = med[[round(s * fs) for s in range(int((len(p) - 1) / fs))]]
    return np.where(z > 2000, np.nan, z)


def table(lift):
    out = []
    for tag, g in codas.groupby("key"):
        z, k = metres(tag), clicks[clicks.tag == {"sw16_134a": "sw16_134ad"}.get(tag, tag)].sort_values("sss")
        t = k.sss.to_numpy()
        if tag in CUT and not lift:
            z = z[:CUT[tag]]
        if tag == "sw15_091a" and lift:
            t = np.where(t > 6432, t - 11.23, t)
        t = t[t < len(z) - 1]
        s = pd.DataFrame({"z": z, "wet": z > 10})
        s["run"] = (s.wet != s.wet.shift()).cumsum()
        last = None
        for _, d in s[s.wet].groupby("run"):
            a, b = d.index[0], d.index[-1]
            if a == 0 or b == len(z) - 1 or d.z.max() < 300 or np.isnan([z[a - 1], z[b + 1]]).any():
                continue
            c = pd.Series(t[(t >= a) & (t <= b)])
            gap = c.diff().shift(-1)                                       # gap that follows each click
            ahead = gap[::-1].rolling(20)
            good = c[(ahead.max()[::-1] <= 2) & (ahead.median()[::-1] >= .4)]
            if good.empty or c.iloc[-1] - good.iloc[0] < 60:
                continue
            F, L = good.iloc[0], c.iloc[-1]
            i, was = int(F), t[t < a]
            dur = L - F + (11.23 if tag == "sw15_091a" and lift and F < 6432 < L else 0)
            out.append(dict(tag=tag, date=tag[:8], D0=a, y=np.log(dur), zF=z[i], vF=(z[i - 1] - z[i - 31]) / 30, E=np.log(F - a),
                            P=np.log(last[1]) if last and a - last[0] <= 7200 else np.nan, G=np.log(min(a - was[-1], 7200) if len(was) else 7200),
                            own=int(g.TsTo[g.Focal == 1].between(a, F, inclusive="left").any()),
                            early=a <= g.TsTo.max(), inside=a <= g.TsTo.max() and F >= g.TsTo.min()))
            last = (L, dur)
    return pd.DataFrame(out)


def fit(d, cue, mean):
    X = pd.DataFrame({"one": 1.0, "zF": d.zF, "vF": d.vF, "E": d.E, "P": d.P.fillna(mean), "m": d.P.isna() * 1.0, "G": d.G})
    return X.assign(own=d.own) if cue else X


def report(d, name):
    dev, lat = d[d.date.isin(DEV)], d[~d.date.isin(DEV)]
    mean = dev.P.mean()
    b0, b1 = [np.linalg.pinv(fit(dev, c, mean).to_numpy()) @ dev.y.to_numpy() for c in (0, 1)]
    e0, e1 = (lat.y - fit(lat, 0, mean).to_numpy() @ b0) ** 2, (lat.y - fit(lat, 1, mean).to_numpy() @ b1) ** 2
    rng, days, bs = np.random.default_rng(20), dev.date.unique(), []
    while len(bs) < 2000:
        r = pd.concat([dev[dev.date == x] for x in rng.choice(days, len(days))])
        if 0 < r.own.sum() < len(r):
            bs.append((np.linalg.pinv(fit(r, 1, r.P.mean()).to_numpy()) @ r.y.to_numpy())[-1])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    odd = (lat.tag == "sw16_103a") & (lat.D0 == 15420)
    print(f"{name}: dev {len(dev)} ({dev.own.sum()} cued), b {b1[-1]:+.4f} ({lo:+.4f} to {hi:+.4f}); later {len(lat)} ({lat.own.sum()}), "
          f"MSE constant {((lat.y - dev.y.mean()) ** 2).mean():.4f} rival {e0.mean():.4f}, dMSE {e0.mean() - e1.mean():+.5f}; "
          f"without sw16_103a at 15,420 s: rival {e0[~odd].mean():.4f}, dMSE {e0[~odd].mean() - e1[~odd].mean():+.5f}")


codas = pd.read_csv(os.path.join(D, "S01/retag.csv"), usecols=["Tag", "TsTo", "Focal", "Date"]).dropna(subset=["Focal"])
codas["key"] = "sw" + codas.Date.str[-2:] + "_" + codas.Tag.str[2:]
clicks = pd.read_csv(os.path.join(D, "S429C/clall.txt"), sep=r"\s+", na_values="NA").dropna(subset=["z"])
plan, whole = table(False), table(True)
new = whole.merge(plan[["tag", "D0"]], how="left", indicator=True).query("_merge == 'left_only'")
print("hunts removed by plan rule 3:", ", ".join(f"{t} {len(x)} ({x.own.sum()} cued)" for t, x in new.groupby("tag")))
print("dives that start after the last annotated coda:", (~plan.early).sum(), "hunts outside the annotated span:", (~plan.inside).sum(), "of", len(plan),
      "all silent:", bool((plan.own[~plan.inside] == 0).all()))
report(plan, "as planned")
report(whole, "cuts lifted")
report(plan[plan.early], "dive starts before the last annotated coda")
report(plan[plan.inside], "inside the annotated span")
report(whole[whole.inside], "inside the annotated span, cuts lifted")
