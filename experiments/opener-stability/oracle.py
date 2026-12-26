"""Sharp hindsight bounds. No coefficient is learned for prediction."""
import numpy as np

from study import EPS, FULL, agree, operators, predict, require


def simplex(y, p, a, rate, w):
    """Maximize the improvement over rate on the triangle (rate, history, cue)."""
    u, v, e = p - rate, a - rate, y - rate
    b = 2 * (e*e) @ w
    require(np.all(b > 0), "Zero prevalence baseline")
    g, h = 4*(e*u) @ w, 4*(e*v) @ w
    c, d, k = 2*(u*u) @ w, 2*(v*v) @ w, 2*(u*v) @ w

    def stationary(num, den):
        return np.divide(num, den, out=np.zeros_like(num), where=den > 0)

    z = np.zeros(len(y))
    t = stationary(g - h + 2*(d-k), 2*(c+d-2*k)).clip(0, 1)
    det = c*d - k*k
    x, s = stationary(d*g - k*h, 2*det), stationary(c*h - k*g, 2*det)
    ok = (x >= 0) & (s >= 0) & (x+s <= 1)
    candidates = [(z, z), (z+1, z), (z, z+1),
                  (stationary(g, 2*c).clip(0, 1), z), (z, stationary(h, 2*d).clip(0, 1)),
                  (t, 1-t), (np.where(ok, x, 0), np.where(ok, s, 0))]
    xx, ss = np.array(candidates).transpose(1, 0, 2)
    values = xx*g + ss*h - c*xx**2 - 2*k*xx*ss - d*ss**2
    pick = values.argmax(0), np.arange(len(y))
    x, s, best = xx[pick], ss[pick], values[pick]
    a1, a2 = g - 2*(x*c+s*k), h - 2*(x*k+s*d)
    upper = best - x*a1 - s*a2 + np.maximum(np.maximum(a1, a2), 0)
    # The supporting plane of a concave quadratic wins at one of the vertices.
    agree(best, upper, "Oracle duality gap", 1e-11)
    agree(best, b - 2 * np.square(e - x[:, None]*u - s[:, None]*v) @ w,
          "Oracle direct replay", 1e-11)
    return b, best, upper, g, h


def triangle(data, fixed, linked, refit):
    y = data.y[data.worlds[fixed]]
    trainable = np.ones(len(data.ids), bool) if refit else (
        data.kept | data.eight | (data.ninth if fixed == "41" else False))
    z = {}
    for o in data.scenarios(linked):
        op, fail = operators(data, trainable, o, linked)
        require(not fail, "No supported oracle fit")
        p, a = predict(op, y)
        mean = np.zeros_like(p)
        for _, tr, te in data.folds(trainable, o, linked):
            mean[:, te] = (y[:, tr] @ data.weights(tr))[:, None]
        m = data.active(o)
        z[o] = simplex(y[:, m], p[:, m], a[:, m], mean[:, m], data.weights(m))
    return z


def triangle_report(table):
    base, lower, upper, g, h = np.array(list(table.values())).transpose(1, 0, 2)
    low, high = lower/base, upper/base
    agree(low, high, "Relative oracle gap", EPS)
    require(np.all((low > .02 + EPS) | (high < .02 - EPS)), "2% boundary")
    require(np.all((low > EPS) | (high < EPS)), "Sign boundary")
    date = min(range(1, len(table)), key=lambda i: high[i].max())
    return {
        "worlds": int(low.shape[1]),
        "full": [float(low[0].min()), float(high[0].max())],
        "full_positive": int((low[0] > EPS).sum()),
        "full_floor": int((low[0] > .02+EPS).sum()),
        "all_positive": int((low.min(0) > EPS).sum()),
        "all_floor": int((low.min(0) > .02+EPS).sum()),
        "world_best_worst": float(high.min(0).max()),
        "worst_common_omission": list(table)[date],
        "common_upper": float(high[date].max()),
        "nonpositive_both_slopes_there": int(((g[date] <= 0) & (h[date] <= 0)).sum()),
        "max_slopes_there": [float(g[date].max()), float(h[date].max())],
        "date_upper": {d: float(v.max()) for d, v in zip(table, high)},
    }


def envelope(panel, r):
    """A lower bound by evaluation and an upper bound by one-sided supporting lines."""
    b, l, q = [np.stack([getattr(s, k) for s in panel.values()]).ravel() for k in ("b", "l", "q")]
    require(np.all(q >= 0), "Negative curvature")
    n = len(panel[FULL].b)

    def active(t):
        m = t*(l-t*q)-r*b
        i = m.argmin()
        return int(i), float(m[i]), float(l[i]-2*t*q[i])

    lo, hi = 0., 1.
    for _ in range(54):
        mid = (lo+hi)/2
        if active(mid)[2] > 0:
            lo = mid
        else:
            hi = mid
    # The lo tangent bounds everything to its left if increasing, otherwise use
    # the hi tangent there when lo is the boundary. Upper-bound the tiny gap too.
    step = max([lo, hi], key=lambda t: active(t)[1])
    i, value, slope = active(step)
    j, v1, d1 = active(lo)
    k, v2, d2 = active(hi)
    require((lo == 0 or d1 >= 0) and (hi == 1 or d2 <= 0), "Slope enclosure")
    upper = max(v1, v2, v1 + d1*(hi-lo), v2 - d2*(hi-lo))
    require(value-1e-12 <= upper <= value+1e-11, "Envelope gap")
    return {"step": step, "lower": value, "upper": upper, "date": list(panel)[i//n],
            "min_l": float(l.min()), "nonpositive_l_worlds": int((l.reshape(-1, n).min(0) <= 0).sum())}
