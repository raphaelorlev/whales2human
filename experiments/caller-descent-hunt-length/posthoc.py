"""POST HOC, after the independent review of 25 December 2026. Not part of the frozen plan; no verdict rests on it.
Sensitivity of the score to (a) one tag per date, (b) a shuffle within date, (c) dropping the two tags with large
depth-check residuals, and (d) a table of dropped dives by reason.

python3 -I experiments/caller-descent-hunt-length/posthoc.py REPO D"""
import os, sys
import numpy as np

sys.argv = sys.argv[:3]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S


def reasons(tag, z, k):
    t, out = k[:, 0], dict(deep=0, edge=0, no_onset=0, short=0, depth_gap=0, kept=0)
    deep = np.nan_to_num(z, nan=0) > 10
    edge = np.flatnonzero(np.diff(np.r_[0, deep.astype(int), 0]))
    for a, b in zip(edge[::2], edge[1::2]):
        b -= 1
        if np.nanmax(z[a:b + 1]) < 300:
            continue
        out["deep"] += 1
        if a == 0 or b >= len(z) - 1 or np.isnan(z[a - 1]) or np.isnan(z[b + 1]):
            out["edge"] += 1; continue
        tt = t[(t >= a) & (t <= b)]
        F = S.onset(tt) if len(tt) >= 21 else None
        if F is None:
            out["no_onset"] += 1; continue
        if tt[-1] - F < 60:
            out["short"] += 1; continue
        s = int(F)
        if s - 31 < 0 or np.isnan(z[[s, s - 1, s - 31]]).any():
            out["depth_gap"] += 1; continue
        out["kept"] += 1
    return out


def score(Dv, Lt, label, shuffle_by="tag", seed=3):
    Pm = float(np.nanmean([r["P"] for r in Dv]))
    b = S.fit(Dv, Pm, ("own",))
    rng, dd = np.random.default_rng(1), S.by_date(Dv)
    keys, boots = sorted(dd), []
    for _ in range(2000):
        X = [r for kk in rng.choice(keys, len(keys)) for r in dd[kk]]
        if 0 < sum(r["own"] for r in X) < len(X):
            boots.append(S.fit(X, float(np.nanmean([r["P"] for r in X])), ("own",))[-1])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    g, b0, b1, Pm = S.gain(Dv, Lt)
    m0 = S.mse(Lt, b0, Pm)
    own = np.array([r["own"] for r in Lt])
    groups = {}
    for i, r in enumerate(Lt):
        groups.setdefault(r[shuffle_by], []).append(i)
    rng, hit = np.random.default_rng(seed), 0
    for _ in range(9999):
        o = own.copy()
        for ii in groups.values():
            o[ii] = rng.permutation(own[ii])
        hit += m0 - S.mse(Lt, b1, Pm, ("own",), own=o) >= g
    print(f"{label}: dev {len(Dv)} hunts ({sum(r['own'] for r in Dv)} cued), b {b[-1]:+.4f} ({lo:+.4f} to {hi:+.4f}); "
          f"later {len(Lt)} ({int(own.sum())} cued), dMSE {g:+.5f}, shuffle within {shuffle_by} p {(hit + 1) / 10000:.4f}")


def main():
    S.verify()
    C = S.codas()
    tags = sorted(C)
    K = S.clicks([S.S429.get(t, t) for t in tags])
    rows = []
    print("(d) deep dives (max >= 300 m) by fate: tag deep edge no_onset short depth_gap kept")
    for tag in tags:
        z = S.depth_of(tag)
        k = K[S.S429.get(tag, tag)]
        if z is None or not len(k):
            print(" ", tag, "no depth or clicks"); continue
        k = k[k[:, 0] < len(z) - 1]
        r = reasons(tag, z, k)
        print(" ", tag, *r.values())
        rows += S.hunts(tag, z, k, C[tag])
    Dv = [r for r in rows if r["date"] in S.DEV]
    Lt = [r for r in rows if r["date"] not in S.DEV]
    print()
    score(Dv, Lt, "as planned, shuffle within tag")
    score(Dv, Lt, "(b) as planned, shuffle within date", "date")
    first = {}
    for r in rows:
        first.setdefault(r["date"], r["tag"])
    one = lambda R: [r for r in R if r["tag"] == first[r["date"]]]
    score(one(Dv), one(Lt), "(a) one tag per date (first by name)")
    drop = lambda R: [r for r in R if r["tag"] not in ("sw16_115b", "sw16_134a")]
    score(Dv, drop(Lt), "(c) without sw16_115b and sw16_134a")


if __name__ == "__main__":
    main()
