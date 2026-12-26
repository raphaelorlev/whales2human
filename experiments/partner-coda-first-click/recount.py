"""Independent recount from plan.md, written without importing lib.py or score.py.

Recomputes counts, the leave-one-group-out gain, the placebo, the C30 sign, exposure and the verdict
(time-shift null with 199 draws and another seed).
Added 26 December 2026, post hoc: which cue dives begin with clicks on both lists, and the matched count without them.
python3 -I experiments/partner-coda-first-click/recount.py RETAG.csv CLALL.txt S06_FOLDER --out recount.txt"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

if "--out" in sys.argv:
    sys.stdout = open(sys.argv[sys.argv.index("--out") + 1], "w")
retag, clall, folder = sys.argv[1:4]
for path, want in ((retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
                   (clall, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")):
    assert hashlib.sha256(open(path, "rb").read()).hexdigest() == want, path

PAIR = [("119a", "119b", 1870.17, "A"), ("091a", "091b", 2000.24, "A"), ("078a", "078c", 2466.84, "B"),
        ("090a", "090b", 1449.72, "B"), ("061b", "061c", 3833.84, "C")]
TAGS = [t for a, b, _, _ in PAIR for t in (a, b)]
FULL = {t: ("sw14_" if t.startswith("119") else "sw15_") + t for t in TAGS}

pins = dict(reversed(l.split()) for l in open(ROOT / "experiments/inputs.sha256") if len(l.split()) == 2)
pins = {Path(k).name: v for k, v in pins.items()}

# depth, 1 Hz
Z = {}
for t in TAGS:
    f = Path(folder) / (FULL[t] + "prh10.mat")
    assert hashlib.sha256(f.read_bytes()).hexdigest() == pins[f.name], f
    m = s06.loadmat(str(f), variable_names=["p", "fs"])
    fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
    secs = np.arange(int((len(p) - 1) / fs))
    z = p[np.round(secs * fs).astype(int)]
    if t == "078c":
        z = z[:16346]
    if t == "091a":
        z[6372:6504] = np.nan
    Z[t] = z

# clicks
cl = pd.read_csv(clall, sep=r"\s+", quotechar='"', usecols=[1, 2], names=["t", "tag"], header=0)
cl = cl[cl.tag.isin(FULL.values())].copy()   # full names: other deployments share short names (e.g. pm.._061b)
cl["tag"] = cl["tag"].str[5:]
late = (cl.tag == "091a") & (cl.t > 6443.23)
cl.loc[late, "t"] -= 11.23
K = {t: np.sort(cl.t[cl.tag == t].to_numpy()) for t in TAGS}

# codas
cd = pd.read_csv(retag, low_memory=False)
cd["tag"] = cd.Tag.str[2:]
cd = cd[cd.tag.isin(TAGS) & cd.Focal.notna()].copy()
cd["end"] = cd.TsTo + cd.Duration
ici = cd[[f"ICI{i}" for i in range(1, 41)]].to_numpy()


def first_click(k, lo, hi):
    idx = np.flatnonzero((k >= lo) & (k < hi))
    for i in idx:
        w = k[i:i + 10]
        if len(w) == 10 and w[-1] - w[0] <= 20:
            g = np.diff(w)
            if g.min() >= 0.2 and g.max() <= 2.0:
                return i
    return None


rows = []
counts = dict(dives=0, copied=0, clicking=0, missing=0, risk=0, censored=0, dropped=0)
for a, b, off, grp in PAIR:
    hour0 = pd.to_timedelta(cd[cd.tag == a].TagOnTime.dropna().iloc[0]).total_seconds() / 3600
    for L, P, sh in ((a, b, off), (b, a, -off)):     # t_L = t_P + sh
        pco = cd[(cd.tag == P) & (cd.Focal == 1)]
        if pco.empty:
            continue
        lo_ = cd[(cd.tag == L) & (cd.Focal == 1)].end.to_numpy()
        he = cd[(cd.tag == L) & (cd.Focal == 0)]
        # which heard codas copy a partner coda (ICI rule) -> candidate partner starts on L clock
        pi, hi_ = ici[cd.index.get_indexer(pco.index)], ici[cd.index.get_indexer(he.index)]
        cand = []
        for j in range(len(he)):
            same = (pco.nClicks.to_numpy() == he.nClicks.iloc[j]) & (np.nanmax(np.abs(np.nan_to_num(pi) - np.nan_to_num(hi_[j])), axis=1) <= 0.005)
            cand.append(pco.TsTo.to_numpy()[same] + sh)
        zl, zp, kl, kp = Z[L], Z[P], K[L], K[P] + sh
        deep = np.nan_to_num(zl, nan=11) > 10
        starts = np.flatnonzero(deep[1:] & ~deep[:-1]) + 1
        for i0 in starts:
            j = i0
            while j < len(zl) and deep[j]:
                j += 1
            if j >= len(zl) or np.nanmax(zl[i0:j]) < 200:
                continue
            s0 = i0 - 1
            counts["dives"] += 1
            if s0 < 60 or s0 + 600 >= len(zl) or np.isnan(zl[s0 - 60:s0 + 601]).any():
                counts["missing"] += 1
                continue
            i1 = first_click(kl, s0 - 60, j)
            t1 = kl[i1] if i1 is not None else np.inf
            if t1 < s0 + 5:
                counts["clicking"] += 1
                continue
            if i1 is not None:
                g = np.diff(kl[i1:i1 + 9])
                near = np.flatnonzero(np.abs(kp - t1) <= 5)
                if any(len(kp[q:q + 9]) == 9 and np.abs(np.diff(kp[q:q + 9]) - g).max() <= 0.003 for q in near):
                    counts["copied"] += 1
                    continue
            counts["risk"] += 1
            counts["censored"] += t1 >= s0 + 600
            for bb in np.arange(s0, min(s0 + 600, t1), 5.0):
                tp = bb - sh
                if not (10 <= tp < len(zp) and K[P][0] <= tp <= K[P][-1]) or np.isnan([zp[int(tp)], zp[int(tp) - 10], zl[int(bb) - 10]]).any():
                    counts["dropped"] += 1
                    continue
                nP = np.count_nonzero((kp >= bb - 30) & (kp < bb))
                ht = hour0 + ((bb if L == a else bb + off)) / 3600
                rows.append(dict(L=L, P=P, sh=sh, grp=grp, dive=(L, s0), b=bb, y=float(bb <= t1 < bb + 5),
                                 zL=zl[int(bb)], vL=(zl[int(bb)] - zl[int(bb) - 10]) / 10, el=np.log1p(bb - s0),
                                 own30=float(((lo_ >= bb - 30) & (lo_ < bb)).any()), own300=np.log1p(((lo_ >= bb - 300) & (lo_ < bb)).sum()),
                                 zP=zp[int(tp)], vP=(zp[int(tp)] - zp[int(tp) - 10]) / 10, nP=np.log1p(nP), anyP=float(nP > 0),
                                 sn=np.sin(2 * np.pi * ht / 24), cs=np.cos(2 * np.pi * ht / 24)))
        PART = {(L, P): (pco.TsTo.to_numpy() + sh, pco.end.to_numpy() + sh, he.end.to_numpy(), he.TsTo.to_numpy(), cand)}
        globals().setdefault("PARTS", {}).update(PART)
D = pd.DataFrame(rows)


def cues(u=None):
    out = np.zeros((len(D), 4))
    for (L, P), (ps, pe, hend, hst, cand) in PARTS.items():
        m = ((D.L == L) & (D.P == P)).to_numpy()
        s = 0 if u is None else u[P]
        bb = D.b.to_numpy()[m][:, None]
        out[m, 0] = ((pe + s >= bb - 30) & (pe + s < bb)).any(1)
        out[m, 1] = ((ps + s >= bb + 5) & (ps + s < bb + 35)).any(1)
        out[m, 2] = np.log1p(((pe + s >= bb - 300) & (pe + s < bb - 30)).sum(1))
        third = np.array([not (np.abs(c + s - h) <= 3).any() for c, h in zip(cand, hst)], bool)
        te = hend[third]
        out[m, 3] = ((te >= bb - 30) & (te < bb)).any(1) if len(te) else 0
    return out


BASE = ["zL", "vL", "el", "own30", "own300", "zP", "vP", "nP", "anyP", "sn", "cs"]


def ridge_logit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    A = np.c_[np.ones(len(X)), (X - mu) / sd]

    def f(w):
        e = A @ w
        return np.sum(np.logaddexp(0, e) - y * e) + 0.5 * np.sum(w[1:] ** 2)   # same objective as score.py: log-loss + (1/2) * sum of squared slopes

    def g(w):
        r = A.T @ (1 / (1 + np.exp(-A @ w)) - y)
        r[1:] += w[1:]
        return r
    w = minimize(f, np.zeros(A.shape[1]), jac=g, method="L-BFGS-B", options=dict(gtol=1e-9, maxiter=5000)).x
    return lambda Xn: 1 / (1 + np.exp(-(np.c_[np.ones(len(Xn)), (Xn - mu) / sd] @ w))), w


def gain(cue, extra):
    Xr = np.c_[D[BASE].to_numpy(), extra]
    Xf = np.c_[Xr, cue]
    y, g = D.y.to_numpy(), D.grp.to_numpy()
    per = {}
    for h in "ABC":
        tr, te = g != h, g == h
        pr, _ = ridge_logit(Xr[tr], y[tr])
        pf, _ = ridge_logit(Xf[tr], y[tr])
        ll = lambda p: np.sum(y[te] * np.log(np.clip(p, 1e-12, 1)) + (1 - y[te]) * np.log(np.clip(1 - p, 1e-12, 1)))
        per[h] = (ll(pf(Xf[te])) - ll(pr(Xr[te]))) / np.log(2)
    return sum(per.values()), per


Q = cues()
print("counts", counts, "bins", len(D), "events", int(D.y.sum()))
c30 = Q[:, 0]
dv = {d for d, c in zip(D.dive, c30) if c}
print("C30 bins", int(c30.sum()), "events in them", int(D.y[c30 == 1].sum()), "cue dives", len(dv), "groups", sorted({d for d, c in zip(D.grp, c30) if c}))
G, per = gain(c30, Q[:, 2:])
GF, perF = gain(Q[:, 1], Q[:, 2:])
_, w = ridge_logit(np.c_[D[BASE].to_numpy(), Q[:, 2:], c30], D.y.to_numpy())
print(f"gain {G:+.4f} bits per group {per}")
print(f"placebo {GF:+.4f} bits per group {perF}")
print(f"C30 coefficient (standardised) {w[-1]:+.4f}")
rng = np.random.default_rng(7)
null = []
for _ in range(199):
    u = {p: rng.choice([-1, 1]) * rng.uniform(120, 1200) for p in sorted(set(D.P))}   # sorted since 26 December: the order of a set changes from run to run
    q = cues(u)
    null.append(gain(q[:, 0], q[:, 2:])[0])
p = (1 + np.sum(np.array(null) >= G)) / 200
print(f"time-shift null (199 draws, seed 7): p = {p:.3f}")
ok = dict(a=G > 0, b=p <= .05, c=w[-1] > 0, d=G > GF, e=sum(v > 0 for v in per.values()) >= 2,
          f=len(dv) >= 10 and len({d for d, c in zip(D.grp, c30) if c}) >= 2)
print("conditions", ok)
print("verdict", "inconclusive (exposure)" if not ok["f"] else ("found passes" if all(ok.values()) else "forecast fails"))

# Post hoc, added 26 December 2026 after an independent review; decides nothing. Same author as posthoc.py, separate code and another way to find the lag.
print("\npost hoc: clicks of the first 60 s that the partner's list has at one lag (densest 20 ms of all differences up to 5 s)")
both = {}
for (L, s0), P, sh in D[["dive", "P", "sh"]].drop_duplicates().itertuples(index=False):
    k = K[L]
    i = first_click(k, s0 - 60, s0 + 600)
    if i is None:
        continue
    k = k[(k >= k[i]) & (k < k[i] + 60)]
    o = K[P] + sh
    diff = np.concatenate([o[(o >= x - 5) & (o <= x + 5)] - x for x in k])
    n = 0
    if len(diff):
        diff.sort()
        width = np.searchsorted(diff, diff + 0.020, side="right") - np.arange(len(diff))
        lo = diff[np.argmax(width)]
        n = sum(((o >= x + lo) & (o <= x + lo + 0.0201)).any() for x in k)
    both[(L, s0)] = n / len(k)
    if (L, s0) in dv:
        print(f"  {L} {s0}: {n} of {len(k)}")
drop = {d for d, v in both.items() if v >= .5}
print("scored dives", D.dive.nunique(), "of them with half or more shared", sorted(f"{a} {b}" for a, b in drop))


def matched():
    el, z = (D.b - D.dive.str[1]) // 30, D.zL // 50
    on = cues()[:, 0] == 1
    rate = D[~on].groupby([el[~on], z[~on]]).y.mean()
    return int(D.y[on].sum()), sum(rate.get(q, 0.0) for q in zip(el[on], z[on])), int(on.sum()), D.dive[on].nunique()


print("matched count, first clicks in cue steps / expected / cue steps / cue dives: %d / %.2f / %d / %d" % matched())
D = D[~D.dive.isin(drop)].reset_index(drop=True)
print("the same without the shared dives: %d / %.2f / %d / %d" % matched())
Q = cues()
G2, per2 = gain(Q[:, 0], Q[:, 2:])
print(f"planned gain without them {G2:+.2f} bits, placebo {gain(Q[:, 1], Q[:, 2:])[0]:+.2f}")
