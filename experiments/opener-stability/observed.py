"""A training-policy check. No endpoint with an unreviewed label enters a fit."""
from itertools import combinations
import numpy as np

from enclose import MARCH
from independent import dual
from study import EPS, FULL, RATES, Scores, agree, operators, predict, require


def reviewed_subset(data, subset, linked=False):
    """Worst over omissions, conditional on selected reviews and 0 or <=1 errors."""
    pool = data.kept.copy()
    pool[list(subset)] = True
    labels = np.tile(data.ref, (1 + len(subset), 1))
    for i, j in enumerate(subset, start=1):
        labels[i, j] = 1 - labels[i, j]
    allowed = np.count_nonzero(data.y[:, pool] != data.ref[pool], axis=1)
    which = allowed <= 1
    worlds = data.y[which]
    consistent = allowed[which] == 0
    result = np.full((2, 2), np.inf)
    checks = 0
    worst = 0.
    for omit in data.scenarios(linked):
        op, fail = operators(data, pool, omit, linked)
        inv = [dual(x, data.date, np.flatnonzero(pool),
                    ["2015-03-31", "2015-04-01"] if omit == "pair" else [omit], linked) for x in data.x]
        require(all(bool(drop) == bool(fail) for _, drop in inv), "Support discrepancy")
        if fail:
            return None, checks, worst
        active = data.active(omit)
        w = data.weights(active)
        p, a = predict(op, labels)[:, :, active]

        # Independent route: no endpoint optimization, use all consistent worlds.
        days = [d for d in data.days if np.any(active & (data.date == d))]
        test = data.date[active]
        wt = np.array([1 / (len(days) * np.sum(test == d)) for d in test])
        b, c = [2 * np.square(worlds[:, active] - np.clip(worlds @ m[active].T, 0, 1)) @ wt
                for m, _ in inv]
        require(b.min() > 0, "Undefined relative score")
        for k, rate in enumerate(RATES):
            # For each fixed training vector every remaining coordinate separates.
            h0 = np.where(pool, labels, 0)[:, active]
            h1 = np.where(pool, labels, 1)[:, active]
            lo = np.minimum(*[2 * ((1-rate) * (p-y)**2 - (a-y)**2) for y in (h0, h1)]) @ w
            sharp = np.array([lo[0], lo.min()])
            margin = (1-rate)*b - c
            brute = np.array([margin[consistent].min(), margin.min()])
            agree(sharp, brute, "Endpoint / direct enumeration disagreement", 1e-10)
            checks += len(brute)
            worst = max(worst, float(np.abs(sharp - brute).max()))
            result[k] = np.minimum(result[k], sharp)
    return result, checks, worst


def subsets(data):
    total, checks, worst = 0, 0, 0.
    sizes = {}
    for size in range(9):
        eligible = []
        for subset in combinations(np.flatnonzero(data.eight), size):
            table, count, error = reviewed_subset(data, subset)
            total += 1
            checks += count
            worst = max(worst, error)
            if table is not None:
                eligible.append((tuple(map(int, data.ids[list(subset)])), table))
        record = {"supported": len(eligible)}
        if eligible:
            for i, rate in enumerate(("gain", "floor")):
                for j, errors in enumerate(("agree", "one")):
                    values = [float(tbl[i, j]) for _, tbl in eligible]
                    best = max(values)
                    require(all(abs(v) > EPS for v in values), "Ambiguous gate")
                    record[rate + "_" + errors] = {
                        "pass": int(sum(x > EPS for x in values)), "best": best,
                        "example": next(s for s, x in zip((s for s, _ in eligible), values)
                                        if abs(x - best) < 1e-12),
                    }
        sizes[str(size)] = record
    require(total == 256, "Incomplete subset search")
    stress = {}
    for name, mask, linked in [("linked", data.eight, True), ("union", data.eight | data.ninth, False)]:
        a, n, err = reviewed_subset(data, tuple(np.flatnonzero(mask)), linked)
        checks += n
        worst = max(worst, err)
        require(a is not None, "Insufficient support for observation-only check")
        stress[name] = a.tolist()
    return ({"by_size": sizes, "extra_panels": stress, "checks": checks},
            {"max_discrepancy": worst})


def replaced_shape(data, target, donor):
    """Move current shape, rebuilding changes against the *recipient case's* history."""
    x = data.x[0][target]
    z = data.x[1][donor, 93:121]
    own = x[37:65]  # nine context columns, then focal, same role, other (28 each).
    prior = own[0] == 1
    change = ([1, float(not np.array_equal(z[5:], own[5:])), z[1]-own[1], z[2]-own[2]]
              if prior else [0, 0, 0, 0])
    return np.concatenate((x, z, change))


def donor_check(data, losses, active):
    """Keep the fits and remove automatic ties from scoring only."""
    days, counts = np.unique(data.date[active], return_counts=True)
    single = days[counts == 1]
    tied = active & np.isin(data.date, single)
    available = active & ~tied
    require(available.any(), "No date with a different opener")
    for name in ("wrong", "mean_wrong"):
        agree(losses[name][:, tied], losses["cue"][:, tied], "Singleton fallback", 1e-12)
    agree(losses["variance"][:, tied], np.zeros_like(losses["variance"][:, tied]),
          "Singleton variance", 1e-12)
    w = data.weights(available)
    out = {"tied_dates": single.tolist(), "weight": float(data.weights(active)[tied[active]].sum()),
           "dates": int(len(days) - len(single)), "rows": int(available.sum())}
    for name in ("cue", "wrong", "mean_wrong"):
        out[name] = losses[name][:, available] @ w
    return out


def controls(data, fixed, linked):
    """Train only on observed labels. Average losses, never probabilities, over decoys."""
    pool = data.kept | data.eight | (data.ninth if fixed == "41" else False)
    y = data.y[data.worlds[fixed]]
    require((y[:, pool] == data.ref[pool]).all(), "Labels not fixed for control")
    scores = {}
    designs = data.x[1]
    for i in range(len(data.ids)):
        agree(replaced_shape(data, i, i), designs[i], "Identity replacement", 1e-12)
    for omit in data.scenarios(linked):
        op, fail = operators(data, pool, omit, linked)
        require(not fail, "Unsupported control")
        p, a = predict(op, data.ref[None])[:, 0]
        losses = {k: np.zeros_like(y, dtype=float) for k in
                  ("history", "cue", "half", "rate", "half_rate", "wrong", "half_wrong", "mean_wrong", "variance")}
        for _, train, test in data.folds(pool, omit, linked):
            w = data.weights(train)
            prior = w @ data.ref[train]
            mu = w @ designs[train]
            sd = np.sqrt(w @ (designs[train] - mu)**2)
            sd[sd < 1e-12] = 1
            h = (designs[train] - mu) / sd
            slope = np.linalg.solve(h.T @ (w[:, None]*h) + .1*np.eye(h.shape[1]),
                                    h.T @ (w*(data.ref[train]-prior)))
            for i in np.flatnonzero(test):
                donors = np.flatnonzero((data.date == data.date[i]) & (data.ids != data.ids[i]))
                xx = np.array([replaced_shape(data, i, j) for j in donors] or [designs[i]])
                wrong = np.clip(prior + ((xx-mu)/sd) @ slope, 0, 1)
                forecasts = {"history": p[i], "cue": a[i], "half": (a[i]+p[i])/2,
                             "rate": prior, "half_rate": (prior+p[i])/2,
                             "wrong": wrong, "half_wrong": (wrong+p[i])/2,
                             "mean_wrong": wrong.mean()}
                losses["variance"][:, i] = 2 * np.var(wrong)
                for k, v in forecasts.items():
                    losses[k][:, i] = (2 * (y[:, i, None] - v)**2).mean(axis=1)
        m = data.active(omit)
        scores[omit] = {k: v[:, m] @ data.weights(m) for k, v in losses.items()}
        q = 2 * ((p[m]-a[m])**2) @ data.weights(m)
        s = scores[omit]
        if fixed == "40" and not linked and omit == MARCH:
            s["donor_only"] = donor_check(data, losses, m)
        agree(s["mean_wrong"] + s["variance"], s["wrong"], "Bias/variance", 1e-12)
        s["curve"] = Scores(s["history"], s["history"] - s["cue"] + q, np.full(len(y), q))
        agree(s["curve"].margin(0., .5), s["history"]-s["half"], "Midpoint")
    return scores
