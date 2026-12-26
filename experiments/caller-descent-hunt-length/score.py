"""Own descent coda and hunt length. Rules in plan.md of this folder.

python3 -I experiments/caller-descent-hunt-length/score.py REPO D
D holds S01/retag.csv, S06/*.mat and S429C/clall.txt."""
import csv, glob, hashlib, os, re, sys
import numpy as np

REPO, D = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(REPO, "tools"))
os.environ["S06_REPAIR"] = "faults,end"
import s06

SHA = {"S01/retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       "S429C/clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"}
DEV = {"sw14_106", "sw14_114", "sw14_119", "sw15_061", "sw15_078", "sw15_085", "sw15_090"}
CUT = {"sw15_091a": 6420, "sw15_078c": 16346}
S429 = {"sw16_134a": "sw16_134ad"}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verify():
    want = {}
    for line in open(os.path.join(REPO, "experiments", "inputs.sha256")):
        p = line.split()
        if len(p) == 2 and p[1].startswith("S06/"):
            want[p[1]] = p[0]
    want.update(SHA)
    for rel, h in sorted(want.items()):
        path = os.path.join(D, rel)
        if os.path.exists(path) and sha(path) != h:
            sys.exit(f"checksum differs: {rel}")
    for rel in SHA:
        if not os.path.exists(os.path.join(D, rel)):
            sys.exit(f"missing {rel}")


def depth_of(tag):
    f = glob.glob(os.path.join(D, "S06", tag + "prh*.mat"))
    if not f:
        return None
    m = s06.loadmat(f[0], variable_names=["p", "fs"])
    fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
    n = int((len(p) - 1) / fs)
    idx = np.round(np.arange(n) * fs).astype(int)
    win = np.stack([p[np.clip(idx - k, 0, None)] for k in range(5)])
    z = np.median(win, 0)
    z[z > 2000] = np.nan
    if tag in CUT:
        z = z[:CUT[tag]]
    return z


def codas():
    out = {}
    for r in csv.DictReader(open(os.path.join(D, "S01/retag.csv"))):
        if not r["Focal"]:
            continue
        tag = "sw%s_%s" % (r["Date"][-2:], r["Tag"].removeprefix("sw"))
        out.setdefault(tag, {0: [], 1: []})[int(float(r["Focal"]))].append(float(r["TsTo"]))
    return out


def clicks(names):
    out = {n: [] for n in names}
    with open(os.path.join(D, "S429C/clall.txt")) as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()[:4]
            tag = tag.strip('"')
            if tag in out and z != "NA":
                out[tag].append((float(t), float(z)))
    return {k: np.array(sorted(v)).reshape(-1, 2) for k, v in out.items()}


def onset(t):
    g = np.diff(t)
    for i in range(len(g) - 19):
        w = g[i:i + 20]
        if w.max() <= 2 and np.median(w) >= .4:
            return t[i]
    return None


def hunts(tag, z, k, C):
    """Rows: tag, D0, F, y, zF, vF, E, Lprev, G, own, heard, anycoda."""
    rows, t = [], k[:, 0]
    deep = np.nan_to_num(z, nan=0) > 10
    edge = np.flatnonzero(np.diff(np.r_[0, deep.astype(int), 0]))
    prevL = None
    for a, b in zip(edge[::2], edge[1::2]):
        b -= 1
        if a == 0 or b >= len(z) - 1 or np.nanmax(z[a:b + 1]) < 300:
            continue
        if np.isnan(z[a - 1]) or np.isnan(z[b + 1]):
            continue
        tt = t[(t >= a) & (t <= b)]
        F = onset(tt) if len(tt) >= 21 else None
        if F is None:
            continue
        L = tt[-1]
        if L - F < 60:
            continue
        s = int(F)
        if s - 31 < 0 or np.isnan(z[s]) or np.isnan(z[s - 1]) or np.isnan(z[s - 31]):
            continue
        before = t[t < a]
        G = np.log(min(a - before[-1], 7200)) if len(before) else np.log(7200)
        P = np.log(prevL[1] - prevL[0]) if prevL is not None and a - prevL[1] <= 7200 else np.nan
        own = any(a <= c < F for c in C[1])
        heard = any(a <= c < F for c in C[0])
        anyc = any(a <= c <= b for c in C[0] + C[1])
        rows.append(dict(tag=tag, date=tag[:8], D0=a, F=F, L=L, y=np.log(L - F), zF=z[s], vF=(z[s - 1] - z[s - 31]) / 30,
                         E=np.log(F - a), P=P, G=G, own=int(own), heard=int(heard), anyc=int(anyc)))
        prevL = (F, L)
    return rows


def design(R, Pmean, extra=()):
    X = [[1, r["zF"], r["vF"], r["E"], Pmean if np.isnan(r["P"]) else r["P"], int(np.isnan(r["P"])), r["G"]] + [r[e] for e in extra] for r in R]
    return np.array(X, float), np.array([r["y"] for r in R])


def fit(R, Pmean, extra=()):
    X, y = design(R, Pmean, extra)
    return np.linalg.lstsq(X, y, rcond=None)[0]


def mse(R, beta, Pmean, extra=(), own=None):
    X, y = design(R, Pmean, extra)
    if own is not None:
        X[:, -1] = own
    return float(np.mean((y - X @ beta) ** 2))


def gain(Dv, Lt, extra=("own",), base=()):
    Pm = float(np.nanmean([r["P"] for r in Dv]))
    b0, b1 = fit(Dv, Pm, base), fit(Dv, Pm, extra)
    return mse(Lt, b0, Pm, base) - mse(Lt, b1, Pm, extra), b0, b1, Pm


def by_date(R):
    out = {}
    for r in R:
        out.setdefault(r["date"], []).append(r)
    return out


def main():
    verify()
    C = codas()
    tags = sorted(t for t in C)
    K = clicks([S429.get(t, t) for t in tags])
    rows = []
    print("tag | median |S06 - S429C z| m | kept hunts | own-cued | heard-cued")
    for tag in tags:
        z = depth_of(tag)
        k = K[S429.get(tag, tag)]
        if z is None or not len(k):
            print(tag, "| no depth or no clicks, left out")
            continue
        k = k[k[:, 0] < len(z) - 1]
        ok = ~np.isnan(z[k[:, 0].astype(int)])
        off = float(np.median(abs(z[k[ok, 0].astype(int)] - k[ok, 1])))
        if off > 20:
            print(tag, f"| {off:.1f} | left out by the depth check")
            continue
        h = hunts(tag, z, k, C[tag])
        rows += h
        print(tag, f"| {off:.1f} | {len(h)} | {sum(r['own'] for r in h)} | {sum(r['heard'] for r in h)}")
    Dv = [r for r in rows if r["date"] in DEV]
    Lt = [r for r in rows if r["date"] not in DEV]
    print(f"\nDevelopment: {len(Dv)} hunts, {sum(r['own'] for r in Dv)} own-cued, {len(by_date(Dv))} dates")
    print(f"Later:       {len(Lt)} hunts, {sum(r['own'] for r in Lt)} own-cued, {len(by_date(Lt))} dates")
    for name, R in (("dev", Dv), ("later", Lt)):
        for d, rr in sorted(by_date(R).items()):
            print(f"  {name} {d}: {len(rr)} hunts, own {sum(r['own'] for r in rr)}, heard {sum(r['heard'] for r in rr)}, "
                  f"mean y cued {np.mean([r['y'] for r in rr if r['own']]) if any(r['own'] for r in rr) else float('nan'):.3f} "
                  f"uncued {np.mean([r['y'] for r in rr if not r['own']]):.3f}")

    # development coefficient and date bootstrap
    Pm = float(np.nanmean([r["P"] for r in Dv]))
    b = fit(Dv, Pm, ("own",))
    print("\nDevelopment fit C (1, zF, vF, E, P, m, G, own):", np.round(b, 4))
    rng, dd = np.random.default_rng(1), by_date(Dv)
    keys, boots = sorted(dd), []
    for _ in range(2000):
        S = [r for kk in rng.choice(keys, len(keys)) for r in dd[kk]]
        if sum(r["own"] for r in S) == 0 or sum(1 - r["own"] for r in S) == 0:
            continue
        Pb = float(np.nanmean([r["P"] for r in S]))
        boots.append(fit(S, Pb, ("own",))[-1])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    print(f"own coefficient b = {b[-1]:+.4f} (ln seconds), 95% date bootstrap {lo:+.4f} to {hi:+.4f} ({len(boots)} resamples)")
    dev_ok = lo > 0 or hi < 0

    # later dates, frozen
    g, b0, b1, Pm = gain(Dv, Lt)
    m0 = mse(Lt, b0, Pm)
    print(f"\nLater dates, frozen: MSE R {m0:.4f}, MSE C {m0 - g:.4f}, dMSE {g:+.5f} ({100 * g / m0:+.2f}%)")
    rng, dl = np.random.default_rng(2), by_date(Lt)
    keys, bs = sorted(dl), []
    for _ in range(2000):
        S = [r for kk in rng.choice(keys, len(keys)) for r in dl[kk]]
        bs.append(mse(S, b0, Pm) - mse(S, b1, Pm, ("own",)))
    blo, bhi = np.percentile(bs, [2.5, 97.5])
    print(f"  95% date bootstrap of dMSE {blo:+.5f} to {bhi:+.5f}")
    rng = np.random.default_rng(3)
    own = np.array([r["own"] for r in Lt])
    groups = {}
    for i, r in enumerate(Lt):
        groups.setdefault(r["tag"], []).append(i)
    hit = 0
    for _ in range(9999):
        o = own.copy()
        for ii in groups.values():
            o[ii] = rng.permutation(own[ii])
        hit += m0 - mse(Lt, b1, Pm, ("own",), own=o) >= g
    p = (hit + 1) / 10000
    print(f"  within-tag shuffle p = {p:.4f}")
    lodo = {}
    for d in sorted(dl):
        S = [r for r in Lt if r["date"] != d]
        lodo[d] = mse(S, b0, Pm) - mse(S, b1, Pm, ("own",))
        print(f"  without {d}: dMSE {lodo[d]:+.5f}")
    ncue = sum(own)
    ndates = len({r["date"] for r in Lt if r["own"]})
    later_ok = g > 0 and p <= .05 and blo > 0 and ncue >= 8 and ndates >= 3 and all(v > 0 for v in lodo.values())
    print(f"  cued later hunts {ncue} on {ndates} dates")
    verdict = "NOTHING TO HOLD" if not dev_ok else ("RULE REPEATS (sensitivity pass)" if later_ok else "RULE FAILS")
    print("\nVerdict:", verdict)

    print("\nSecondary (not deciding):")
    for extra, base, name in ((("heard",), (), "R + heard vs R"), (("own", "heard"), (), "R + own + heard vs R"),
                              (("own", "heard"), ("heard",), "R + own + heard vs R + heard")):
        gg, *_ = gain(Dv, Lt, extra, base)
        print(f"  {name}: later dMSE {gg:+.5f}")
    Dc, Lc = [r for r in Dv if r["anyc"]], [r for r in Lt if r["anyc"]]
    if sum(r["own"] for r in Dc) and sum(r["own"] for r in Lc):
        gg, *_ = gain(Dc, Lc)
        print(f"  coverage control (dives with any annotated coda): dev {len(Dc)} / later {len(Lc)} hunts, later dMSE {gg:+.5f}")
    if sum(own) and sum(1 - own):
        PmL = float(np.nanmean([r["P"] for r in Lt]))
        print(f"  own coefficient refitted on later dates alone: {fit(Lt, PmL, ('own',))[-1]:+.4f}")


if __name__ == "__main__":
    main()
