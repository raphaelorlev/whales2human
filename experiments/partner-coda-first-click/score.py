"""Score the plan: does the partner's coda raise the hazard of the listener's first search click?

python3 -I experiments/partner-coda-first-click/score.py RETAG.csv CLALL.txt S06_FOLDER [--draws N]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

LOG2 = np.log(2)


def train_start(k, i):
    """True if click i begins a train: next 9 clicks within 20 s, all 9 gaps in [0.2, 2.0] s."""
    if i + 9 >= len(k):
        return False
    g = np.diff(k[i:i + 10])
    return k[i + 9] - k[i] <= 20 and np.all((g >= 0.2) & (g <= 2.0))


def copied(kl, kp_on_l, i):
    """First 8 gaps of listener train at i match 8 consecutive partner gaps (3 ms) starting within 5 s."""
    if i + 8 >= len(kl):
        return False
    g = np.diff(kl[i:i + 9])
    lo, hi = np.searchsorted(kp_on_l, [kl[i] - 5, kl[i] + 5])
    for j in range(lo, min(hi + 1, len(kp_on_l))):
        if abs(kp_on_l[j] - kl[i]) <= 5 and j + 8 < len(kp_on_l):
            if np.all(np.abs(np.diff(kp_on_l[j:j + 9]) - g) <= 0.003):
                return True
    return False


def dives(z):
    """(s0, end) of deep dives: runs deeper than 10 m reaching >= 200 m; s0 = last second <= 10 m before."""
    out, deep, n = [], z > 10, len(z)
    i = 0
    while i < n:
        if deep[i] and i > 0 and not np.isnan(z[i - 1]) and z[i - 1] <= 10:
            j = i
            while j < n and (deep[j] or np.isnan(z[j])):
                j += 1
            if j < n and np.nanmax(z[i:j]) >= 200:
                out.append((i - 1, j))
            i = j
        else:
            i += 1
    return out


def ici_match(x, y):
    return x["n"] == y["n"] and np.max(np.abs(x["icis"] - y["icis"])) <= 0.005


def build(C, K, Z, bin_s=5, keep_copied=False):
    """Risk bins of every direction. Returns static features, the cue inputs and bookkeeping."""
    rows, info, counts = [], [], dict(dives=0, missing=0, clicking=0, copied=0, censored=0, risk=0, bins=0, dropped=0, events=0)
    listing = []
    for (first, second), off in lib.PAIRS.items():
        tagon = next(c["tagon"] for c in C[first] if np.isfinite(c["tagon"]))
        for L, P, shift in ((second, first, -off), (first, second, off)):   # t_L = t_P + shift
            if P not in C:
                continue
            zl, zp, kl, kp = Z[L], Z[P], K[L], K[P]
            kp_on_l = kp + shift
            pspan = (kp[0], kp[-1])
            own = [c for c in C.get(L, []) if c["focal"] == 1]
            heard = [c for c in C.get(L, []) if c["focal"] == 0]
            pc = [c for c in C[P] if c["focal"] == 1]
            own_end = np.array(sorted(c["end"] for c in own))
            # third-voice candidates: heard codas and the partner codas they could match (ICI only)
            cand = [(h["end"], h["start"], np.array([p["start"] + shift for p in pc if ici_match(h, p)])) for h in heard]
            for s0, end in dives(zl):
                counts["dives"] += 1
                if s0 - 60 < 0 or s0 + 600 >= len(zl) or np.isnan(zl[s0 - 60:s0 + 601]).any():
                    counts["missing"] += 1
                    continue
                lo, hi = np.searchsorted(kl, [s0 - 60, end])
                t1 = None
                for i in range(lo, hi):
                    if train_start(kl, i):
                        t1, i1 = kl[i], i
                        break
                if t1 is not None and t1 < s0 + 5:
                    counts["clicking"] += 1
                    continue
                if t1 is not None and copied(kl, kp_on_l, i1):
                    counts["copied"] += 1
                    if not keep_copied and bin_s == 5:
                        print("copied dive", L, s0, round(t1, 3))
                    if not keep_copied:
                        continue
                if t1 is None or t1 >= s0 + 600:
                    counts["censored"] += 1
                counts["risk"] += 1
                dive_id = (L, s0)
                b = float(s0)
                while b < s0 + 600 and (t1 is None or b < t1):
                    tp = b - shift
                    ok = (0 <= int(tp) - 10 and int(tp) < len(zp) and pspan[0] <= tp <= pspan[1]
                          and not np.isnan(zp[int(tp)]) and not np.isnan(zp[int(tp) - 10]) and not np.isnan(zl[int(b) - 10]))
                    if not ok:
                        counts["dropped"] += 1
                        b += bin_s
                        continue
                    ev = t1 is not None and b <= t1 < b + bin_s
                    ib = int(b)
                    n_own300 = np.sum((own_end >= b - 300) & (own_end < b))
                    own30 = np.any((own_end >= b - 30) & (own_end < b))
                    a, c_ = np.searchsorted(kp_on_l, [b - 30, b])
                    tfirst = b if L == first else b + off
                    rows.append([zl[ib], (zl[ib] - zl[ib - 10]) / 10, np.log1p(b - s0), float(own30), np.log1p(n_own300),
                                 zp[int(tp)], (zp[int(tp)] - zp[int(tp) - 10]) / 10, np.log1p(c_ - a), float(c_ > a),
                                 np.sin(2 * np.pi * (tagon + tfirst / 3600) / 24), np.cos(2 * np.pi * (tagon + tfirst / 3600) / 24)])
                    info.append(dict(b=b, ev=ev, L=L, P=P, shift=shift, group=lib.GROUP[L[:3]], dive=dive_id, own60=np.any((own_end >= b - 60) & (own_end < b))))
                    counts["bins"] += 1
                    counts["events"] += ev
                    b += bin_s
            listing.append((L, P, shift, pc, cand))
    return np.array(rows), info, counts, listing


def cue_features(info, listing, shifts=None):
    """C30, F30, partner chatty count, third-voice heard flag for every bin, with partner coda times moved by shifts[P]."""
    by = {(L, P): (pc, cand) for L, P, _, pc, cand in listing}
    n = len(info)
    C30, F30, chat, third = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    cache = {}
    for idx, r in enumerate(info):
        key = (r["L"], r["P"])
        if key not in cache:
            pc, cand = by[key]
            u = 0.0 if shifts is None else shifts[r["P"]]
            ends = np.array(sorted(c["end"] + r["shift"] + u for c in pc))
            starts = np.array(sorted(c["start"] + r["shift"] + u for c in pc))
            th = np.array(sorted(he for he, hs, ps in cand if not np.any(np.abs(ps + u - hs) <= 3)))
            cache[key] = (ends, starts, th)
        ends, starts, th = cache[key]
        b = r["b"]
        C30[idx] = np.any((ends >= b - 30) & (ends < b))
        F30[idx] = np.any((starts >= b + 5) & (starts < b + 35))
        chat[idx] = np.log1p(np.sum((ends >= b - 300) & (ends < b - 30)))
        third[idx] = np.any((th >= b - 30) & (th < b))
    return C30, F30, chat, third


def fit(X, y, lam=1.0):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    A = np.c_[np.ones(len(X)), (X - mu) / sd]
    w = np.zeros(A.shape[1])
    R = lam * np.eye(A.shape[1])
    R[0, 0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-A @ w))
        g = A.T @ (y - p) - R @ w
        H = A.T @ (A * (p * (1 - p))[:, None]) + R
        step = np.linalg.solve(H, g)
        w += step
        if np.max(np.abs(step)) < 1e-10:
            break
    return w, mu, sd


def loglik(model, X, y):
    w, mu, sd = model
    p = 1 / (1 + np.exp(-(np.c_[np.ones(len(X)), (X - mu) / sd] @ w)))
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return y * np.log(p) + (1 - y) * np.log(1 - p), p


def logo(Xr, cue, y, groups):
    """Leave-one-group-out gain in bits (full - rival), total and per group, plus held-out rival probabilities."""
    Xf = np.c_[Xr, cue]
    gain, per, prob = 0.0, {}, np.zeros(len(y))
    for g in sorted(set(groups)):
        te, tr = groups == g, groups != g
        lr, pr = loglik(fit(Xr[tr], y[tr]), Xr[te], y[te])
        lf, _ = loglik(fit(Xf[tr], y[tr]), Xf[te], y[te])
        per[g] = float((lf - lr).sum() / LOG2)
        gain += per[g]
        prob[te] = pr
    return gain, per, prob


def design(X0, chat, third):
    return np.c_[X0, chat, third]


def main():
    retag, clall, folder = sys.argv[1:4]
    draws = int(sys.argv[sys.argv.index("--draws") + 1]) if "--draws" in sys.argv else 999
    C = lib.codas(retag)
    tags = sorted({t for pair in lib.PAIRS for t in pair})
    K = lib.clicks(clall, tags)
    for t in tags:
        lib.check_prh(folder, t)
    Z = {t: lib.depth(folder, t) for t in tags}

    def run(bin_s=5, keep_copied=False, select=None, label=""):
        X0, info, counts, listing = build(C, K, Z, bin_s, keep_copied)
        C30, F30, chat, third = cue_features(info, listing)
        y = np.array([r["ev"] for r in info], float)
        groups = np.array([r["group"] for r in info])
        Xr = design(X0, chat, third)
        if select is not None:
            m = select(info, C30)
            Xr, C30, F30, y, groups, chat, third = Xr[m], C30[m], F30[m], y[m], groups[m], chat[m], third[m]
            info = [r for r, k in zip(info, m) if k]
        gain, per, prob = logo(Xr, C30, y, groups)
        return dict(X0=X0, info=info, counts=counts, listing=listing, C30=C30, F30=F30, y=y, groups=groups, Xr=Xr,
                    gain=gain, per=per, prob=prob)

    R = run()
    c, info, y, C30, F30, groups = R["counts"], R["info"], R["y"], R["C30"], R["F30"], R["groups"]
    print("Counts:", c)
    print("Directions (listener<-partner):", sorted({(r["L"], r["P"]) for r in info}))
    print(f"Bins {len(y)}, events {int(y.sum())}, bins with C30=1: {int(C30.sum())}, events in them: {int(y[C30 == 1].sum())}")
    cue_dives = {r["dive"] for r, k in zip(info, C30) if k}
    cue_groups = {r["group"] for r, k in zip(info, C30) if k}
    print(f"Dives with a C30 bin: {len(cue_dives)}; groups: {sorted(cue_groups)}")
    for g in sorted(set(groups)):
        m = groups == g
        print(f"  group {g}: bins {m.sum()}, events {int(y[m].sum())}, C30 bins {int(C30[m].sum())}, dives {len({r['dive'] for r, k in zip(info, m) if k})}")
    print(f"Held-out rival probability summed over C30 bins: {R['prob'][C30 == 1].sum():.3f} (observed events there {int(y[C30 == 1].sum())})")

    print(f"\n(a) LOGO gain full - rival: {R['gain']:+.4f} bits; per held-out group {{{', '.join(f'{k}: {v:+.4f}' for k, v in R['per'].items())}}}")
    wfull = fit(np.c_[R["Xr"], C30], y)
    print(f"(c) C30 coefficient (standardised, all bins): {wfull[0][-1]:+.4f}; raw-scale {wfull[0][-1] / wfull[2][-1]:+.4f}")
    gF, perF, _ = logo(R["Xr"], F30, y, groups)
    print(f"(d) Placebo F30 gain: {gF:+.4f} bits; per group {{{', '.join(f'{k}: {v:+.4f}' for k, v in perF.items())}}}")

    # (b) time-shift null
    rng = np.random.default_rng(20261225)
    partners = sorted({r["P"] for r in info})
    null = []
    for _ in range(draws):
        sh = {p: rng.choice([-1, 1]) * rng.uniform(120, 1200) for p in partners}
        c2, _, ch2, th2 = cue_features(info, R["listing"], sh)
        null.append(logo(design(R["X0"], ch2, th2), c2, y, groups)[0])
    null = np.array(null)
    pval = (1 + np.sum(null >= R["gain"])) / (draws + 1)
    print(f"(b) Time-shift null: mean {null.mean():+.4f}, 95th pct {np.percentile(null, 95):+.4f}, p = {pval:.4f} ({draws} draws)")

    ok = dict(a=R["gain"] > 0, b=pval <= 0.05, c=wfull[0][-1] > 0, d=R["gain"] > gF,
              e=sum(v > 0 for v in R["per"].values()) >= 2, f=len(cue_dives) >= 10 and len(cue_groups) >= 2)
    print("Conditions:", ok)
    if not ok["f"]:
        print("VERDICT: inconclusive (exposure)")
    else:
        print("VERDICT:", "found passes" if all(ok.values()) else "forecast fails")

    print("\nDives with a C30 bin (listener, s0, wait to t1 or censor, events in C30 bins):")
    for d in sorted(cue_dives):
        m = [i for i, r in enumerate(info) if r["dive"] == d]
        ev = [info[i]["b"] - d[1] for i in m if y[i]]
        cue_ev = [info[i]["b"] - d[1] for i in m if y[i] and C30[i]]
        print(f"  {d[0]} s0={d[1]} first click bin at +{ev[0] if ev else 'none (censored/dropped)'} s; in a cue bin: {bool(cue_ev)}; C30 bins {sum(C30[i] for i in m):.0f}")

    print("\nSensitivities (LOGO gain, bits; C30 bins; events in C30 bins):")
    sens = [("s1 no own coda in last 60 s", dict(select=lambda inf, c: np.array([not r["own60"] for r in inf]))),
            ("s5 10-s bins", dict(bin_s=10)), ("s6 copied-train dives kept", dict(keep_copied=True))]
    spans = {t: lib.coverage(C[t]) for t in C}

    def near_excerpt(inf, c):
        return np.array([any(s - 60 <= r["b"] - r["shift"] <= e + 60 for s, e in spans[r["P"]]) for r in inf])
    sens.append(("s2 within 60 s of a partner excerpt", dict(select=near_excerpt)))
    for name, kw in sens:
        S = run(**kw)
        print(f"  {name}: {S['gain']:+.4f}; per group {{{', '.join(f'{k}: {v:+.4f}' for k, v in S['per'].items())}}}; "
              f"bins {len(S['y'])}, C30 bins {int(S['C30'].sum())}, events there {int(S['y'][S['C30'] == 1].sum())}")
    for g in sorted(set(groups)):
        m = groups != g
        w = fit(np.c_[R["Xr"][m], C30[m]], y[m])
        print(f"  s3 without group {g}: C30 coefficient {w[0][-1]:+.4f}")
    pclick = R["X0"][:, 8]
    for name, v in (("partner clicked in last 30 s", 1.0), ("partner silent in last 30 s", 0.0)):
        m = pclick == v
        print(f"  s4 {name}: bins {m.sum()}, C30 bins {int(C30[m].sum())}, events there {int(y[m & (C30 == 1)].sum())}, "
              f"held-out rival expected {R['prob'][m & (C30 == 1)].sum():.3f}")


if __name__ == "__main__":
    if "--out" in sys.argv:
        sys.stdout = open(sys.argv[sys.argv.index("--out") + 1], "w")
    main()
