"""T-3357. One signed 10 m adjustment to two-minute rises with whole blocks omitted."""
import argparse
import csv
import os
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from scipy.stats import t as student

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import read, scan


def predict(x, y, g):
    """Equal training blocks, equal rows within block. Never train on the target block."""
    pred = np.empty(len(y))
    groups, ix, n = np.unique(g, return_inverse=True, return_counts=True)
    for group in groups:
        use = g != group
        w = 1 / ((len(groups)-1) * n[ix[use]])
        mean = w @ x[use]
        sd = np.sqrt(w @ (x[use]-mean)**2)
        z = (x - mean) / np.where(sd < 1e-9, 1, sd)
        level = w @ y[use]
        lhs = z[use].T * w
        beta = np.linalg.solve(lhs @ z[use] + 0.1*np.eye(x.shape[1]), lhs @ (y[use]-level))
        pred[~use] = level + z[~use] @ beta
    return pred


def blocks(g, s):
    return [k for k in np.unique(g) if len(np.unique(s[g == k])) == 2]


def weights(g, s):
    w = np.zeros(len(s))
    for k in blocks(g, s):
        for sign in (-1, 1):
            sel = (g == k) & (s == sign)
            w[sel] = 0.5 / sel.sum()
    return w / w.sum()


@lru_cache(None)
def crit(n):
    return student.ppf(.975, n-1)


def panel(data, merged=False, jack=False):
    if not data:
        return None
    rows, values = zip(*data)
    y = np.array(values)
    g = np.array([r.merged if merged else r.group for r in rows])
    s = np.array([r.sign for r in rows])
    groups = blocks(g, s)
    if len(groups) < 2:
        return None
    own = np.array([r.own for r in rows])
    x = np.column_stack((own, [r.other for r in rows]))
    p, c = predict(own, y, g), predict(x, y, g)
    w = weights(g, s)
    residual = y - c
    z = w @ (s * residual)
    pool = defaultdict(list)
    for i, r in enumerate(rows):
        pool[r.b, r.a, r.b_start, r.a_start].append(i)
    # A full rotation visits each sign once at each position. E[s^2] = 1.
    mean_sign = np.empty(len(y))
    for idx in pool.values():
        mean_sign[idx] = s[idx].mean()
    rot = residual**2 + 100 - 20*mean_sign*residual
    switch = int(((abs(mean_sign) < 1) & (w > 0)).sum())
    losses = np.column_stack((y**2, (y-p)**2, residual**2, (residual-10*s)**2,
                              (residual+10*s)**2, rot))
    zero, b, context, bet, reverse, rotated = w @ losses
    if not np.isclose(context-bet, 20*z-100, atol=1e-8, rtol=1e-10):
        raise AssertionError("incorrect signed step loss")
    counts = Counter(zip(g, s))
    both = sum(min(counts[k, 1], counts[k, -1]) >= 2 for k in groups)
    bouts = len({(r.b, r.b_start) for i, r in enumerate(rows) if w[i]})
    n = int((w > 0).sum())
    support = both >= 5 and n >= 50 and bouts >= 20
    drops, interval = {}, (np.nan, np.nan)
    if jack and len(groups) >= 3:
        for k in groups:
            keep = g != k
            err = y[keep] - predict(x[keep], y[keep], g[keep])
            drops[k] = weights(g[keep], s[keep]) @ (s[keep]*err)
        v = np.array(list(drops.values()))
        half = crit(len(v)) * np.sqrt(len(v)-1) * v.std()
        interval = (z-half, z+half)
    return SimpleNamespace(rows=rows, y=y, g=g, s=s, w=w, p=p, c=c, z=z, groups=groups,
                           zero=zero, b=b, context=context, bet=bet, reverse=reverse,
                           rotated=rotated, switch=switch, losses=losses,
                           n=n, bouts=bouts, support=support, drops=drops, interval=interval)


def study(days, audit=False):
    data, count = scan(days, audit=audit)
    main = panel(data, jack=True)
    results = {"nominal": (main, count)}
    for name, options in (("earlier", dict(shift=-3)), ("later", dict(shift=3)),
                          ("strict", dict(strict=True)), ("steady", dict(steady=True))):
        records, tally = scan(days, **options)
        results[name] = panel(records), tally
    results["wearers"] = panel(data, merged=True), count
    if main is None or not main.support:
        verdict = "insufficient"
    elif main.bet >= min(main.b, main.context):
        verdict = "retire"
    elif (main.interval[0] > 5 and main.bet < min(main.reverse, main.rotated)
          and main.switch >= 20 and min(main.drops.values()) > 5
          and all(p is not None and p.bet < p.context for p, _ in results.values())):
        verdict = "candidate"
    else:
        verdict = "inconclusive"
    return results, verdict


def print_scores(name, f):
    print(f"{name:10} {len(f.rows):4d} {f.n:4d} {len(f.groups):2d} {f.bouts:3d} "
          f"{f.switch:3d} {f.z:+9.5f} {f.zero:10.4f} {f.b:10.4f} {f.context:10.4f} "
          f"{f.bet:10.4f} {f.reverse:10.4f} {f.rotated:10.4f}")


def report(results, verdict):
    main = results["nominal"][0]
    for name, (_, count) in results.items():
        if name != "wearers":
            print(name, " ".join(f"{k}={int(v)}" for k, v in sorted(count.items())))
    print("panel       rows eval  G   Bouts sw   Z(m)       zero          B    context       step"
          "   reversed   rotation  (losses in m^2)")
    for name, (f, _) in results.items():
        if f is None:
            print(name, "insufficient for a balanced comparison")
        else:
            print_scores(name, f)
    print("verdict", verdict)
    if main is None:
        return
    m = main
    base = {r.key: r.sign for r in m.rows}
    for name, (f, _) in results.items():
        if f is not None and f is not m:
            alt = {r.key: r.sign for r in f.rows}
            print(name, "lost, gained, flipped", len(base.keys()-alt.keys()), len(alt.keys()-base.keys()),
                  sum(base[k] != alt[k] for k in base.keys() & alt.keys()))
    print("block/date early late B-bouts    Z(m)       B      context       step   step-better/worse")
    for labels in (m.g, np.array([r.b[:-1] for r in m.rows])):
        for k in np.unique(labels):
            sel = labels == k
            n = sum(sel & (m.s < 0))
            b = len({(r.b, r.b_start) for i, r in enumerate(m.rows) if sel[i]})
            print(f"{str(k):9} {n:4} {sel.sum()-n:4} {b:4}", end=" ")
            if 0 < n < sel.sum():
                w = weights(labels[sel], m.s[sel])
                z = w @ (m.s[sel]*(m.y[sel]-m.c[sel]))
                print(f"{z:+10.4f}", *(f"{v:10.4f}" for v in w @ m.losses[sel, 1:4]), end=" ")
            else:
                print("single sign", end=" ")
            delta = m.losses[sel, 2] - m.losses[sel, 3]
            print(int((delta > 0).sum()), int((delta < 0).sum()))
    print("delete block, Z and step saving after refit")
    for k, z in m.drops.items():
        print(k, f"{z:+.5f} {20*z-100:+.4f}")
    print("jackknife 95% Z", *(f"{a:+.5f}" for a in m.interval))
    print("saving at 10 m, best in hindsight for any nonnegative step",
          f"{20*m.z-100:+.4f}", f"{max(m.z, 0)**2:.4f}")
    print("prior signed rise, unadjusted future signed rise, signed context",
          *(f"{m.w @ (m.s*v):+.4f}" for v in (np.array([r.prior for r in m.rows]), m.y, m.c)))
    print("marks in qualifying windows (with reuse) B/A",
          *(sum(int(getattr(r, obj)[11]) for r in m.rows) for obj in ("own", "other")))
    print("tags B/A", len({r.b for r in m.rows}), len({r.a for r in m.rows}))
    print("A rising", sum(bool(r.a_rising) for r in m.rows))
    order, seen = [], Counter()
    for r in m.rows:
        seen[r.b] += 1
        order.append(seen[r.b])
    for sign in (-1, 1):
        ids = np.flatnonzero((m.s == sign) & (m.w > 0))
        change = m.losses[:, 3]-m.losses[:, 2]
        print("sign", sign, "n, step better/worse/tied, rises >0", len(ids),
              sum(change[ids] < 0), sum(change[ids] > 0), sum(change[ids] == 0), sum(m.y[ids] > 0))
        for label, i in [("worst", ids[change[ids].argmax()]), ("best", ids[change[ids].argmin()])]:
            r = m.rows[i]
            print(label, f"B={r.b} #{order[i]} A={r.a} context={m.c[i]:.2f} "
                  f"step={m.c[i]+10*sign:.2f} actual={m.y[i]:.2f}")


def save(path, results):
    if path.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("case output must stay outside the repository")
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("panel b t a b_start a_start s d y own context bet weight".split())
        for label, (f, _) in results.items():
            if f is not None:
                for i, r in enumerate(f.rows):
                    writer.writerow([label, *r.key, r.b_start, r.a_start, r.sign, r.d, f.y[i],
                                     f.p[i], f.c[i], f.c[i]+10*r.sign, f.w[i]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("D", type=Path)
    parser.add_argument("--cases", type=Path, help="new private CSV outside the repository")
    args = parser.parse_args()
    panels, decision = study(read(args.D), audit=True)
    report(panels, decision)
    if args.cases:
        save(args.cases, panels)
