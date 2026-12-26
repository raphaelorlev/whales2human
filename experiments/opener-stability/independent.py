"""Independent event reconstruction, dual ridge and direct aggregation."""
import csv
from collections import Counter
from datetime import date, timedelta
from itertools import groupby, product
from math import isfinite, log, log1p
from operator import itemgetter

import numpy as np

from study import agree, require, public


def reconstruct(path, *, history_from_end=False):
    """The review alternative moves only three lags and two counts to issue."""
    types = ("1+1+3 5R1 4R2 10i 5R2 6i 5R3 8R 3D 9i 7D2 7i 10R 2+3 6R 9R 4R1 7D1 8D 7C "
             "1+31 3R 4D").split()
    with open(path, encoding="utf-8-sig", newline="") as f:
        raw = list(csv.DictReader(f))
    keys = {}
    for i, r in enumerate(raw):
        tag = r["Tag"]
        if tag in ("sw106a", "sw133b"):
            continue
        day = date(int(r["Date"][-4:]), 1, 1) + timedelta(days=int(tag[2:5]) - 1)
        keys[i] = day.isoformat(), tag, r["REC"], r["Bout"]
    counts = Counter(k[:2] for k in keys.values())
    selected = {}
    for day, tag in sorted(counts, key=lambda k: (-counts[k], k)):
        selected.setdefault(day, tag)
    active = [i for i, (d, t, rec, b) in keys.items() if selected[d] == t and rec and b]

    def parse(i):
        r = raw[i]
        try:
            n, f, who = int(r["nClicks"]), int(float(r["Focal"])), int(r["Whale"])
            kind, reported = r["guy_coda_type"], float(r["Duration"])
            if (not 2 <= n <= 41 or f not in (0, 1) or (who == 1) != bool(f)
                    or kind not in types or not isfinite(reported) or reported <= 0):
                return None
            gaps = tuple(float(r["ICI" + str(j)]) for j in range(1, n))
            total = sum(gaps)
            if not all(v > 0 and isfinite(v) for v in gaps) or abs(total - reported) > .01:
                return None
            shape = [1, n, log(total), log(gaps[0]), log(max(gaps) / min(gaps))]
            shape.extend(int(kind == value) for value in types)
            return total, f, who, kind, shape
        except (ValueError, OverflowError):
            return None

    records = []
    for key, group in groupby(sorted(active, key=keys.get), keys.get):
        try:
            pairs = sorted((float(raw[i]["TsTo"]), i) for i in group)
        except ValueError:
            continue
        if not all(isfinite(t) for t, _ in pairs):
            continue
        ids = np.array(list(map(itemgetter(1), pairs)))
        t = np.array(list(map(itemgetter(0), pairs)))
        marks = [parse(i) for i in ids]
        ok = np.array([m is not None for m in marks])
        end = t + [m[0] if m else np.nan for m in marks]
        f = np.array([m[1] if m else -1 for m in marks])
        # All interval conflicts in this bout. A prefix masks both axes.
        conflicts = np.triu((t[None, :] - end[:, None] < .05) & ok[None, :], k=1)
        clean = ok & ~(conflicts.any(0) | conflicts.any(1))
        for i in np.flatnonzero(f == 0):
            j = i + 1
            if i == 0 or (j < len(ids) and t[j] <= end[i]):
                continue
            sub = conflicts[:j, :j]
            good = ok[:j] & ~(sub.any(0) | sub.any(1))
            if not good[i-1:i+1].all() or not 5 <= t[i] - end[i-1] <= 60:
                continue
            # Each older clean row ends at least .05 s before this anchor.
            past = np.flatnonzero(good[:i])
            require((end[past] <= t[i] - .05).all(), "History cutoff ambiguity")
            focal = past[f[past] == 1]
            if not len(focal):
                continue
            other = past[f[past] == 0]
            a = marks[i]
            own = [k for k in other if marks[k][2] == a[2]]
            clock = end[i] if history_from_end else t[i]
            recent = f[past[clock - end[past] <= 10]]
            last = f[past[-5:]]
            x = [0, log1p(len(past)), log1p(t[i] - end[i-1])]
            x.extend(log1p(clock - end[v[-1]] if len(v) else 60) for v in (focal, other, own))
            x.extend([log1p(np.sum(recent == 1)), log1p(np.sum(recent == 0)),
                      np.count_nonzero(np.diff(last)) / max(1, len(last) - 1)])
            for v in (focal, own, other):
                x.extend(marks[v[-1]][4] if len(v) else [0] * 28)
            z = list(a[4])
            if own:
                b = marks[own[-1]]
                z.extend([1, int(a[3] != b[3]), a[4][1] - b[4][1], log(a[0]/b[0])])
            else:
                z.extend([0] * 4)
            if j == len(ids):
                target, y, status = None, None, "no_future_row"
            else:
                require(ok[j] and 0 < t[j] - end[i] <= 60, "New endpoint category")
                target, y = ids[j], int(f[j] == 1 and t[j] - end[i] <= 5)
                status = "retained" if clean[i] and clean[j] else "excluded_recorded"
            records.append((ids[i], key[0], target, status, y, x, z))
    return sorted(records)


def dual(x, dates, pool, omit, linked):
    """Centered kernel divided by variance, explicit date loops, no intercept column."""
    groups = [[d] for d in sorted(set(dates) - set(omit))]
    if linked:
        linked_dates = {"2015-03-31", "2015-04-01"} - set(omit)
        if linked_dates:
            groups = [g for g in groups if g[0] not in linked_dates] + [sorted(linked_dates)]
    op = np.zeros((len(x), len(x)))
    missing = {}
    for test in groups:
        train = [i for i in pool if dates[i] not in test and dates[i] not in omit]
        rows = [i for i, d in enumerate(dates) if d in test]
        freq = Counter(dates[i] for i in train)
        if len(train) < 20 or len(freq) < 4:
            missing[test[0]] = [len(train), len(freq)]
            continue
        inv = np.array([len(freq) * freq[dates[i]] for i in train])
        mean = np.average(x[train], axis=0, weights=1/inv)
        a, b = x[train] - mean, x[rows] - mean
        var = (a ** 2 / inv[:, None]).sum(axis=0)
        var[var < 1e-24] = 1
        gram = (a / var) @ a.T + np.diag(inv / 10)
        kernel = (a / var) @ b.T
        op[np.ix_(rows, train)] = np.linalg.solve(gram, kernel).T + (1/inv)
    return op, missing


def check(path, cases, panels, refusals):
    rows = reconstruct(path)
    for here, orig in zip(rows, cases.rows, strict=True):
        require(here[:5] == tuple(orig[k] for k in ("anchor", "date", "target", "status", "y")),
                "Independent selection, status or label mismatch")
        agree(here[5], orig["base"], "Context", 1e-12)
        agree(here[6], orig["extra"], "Cue", 1e-12)
    dates = [r[1] for r in rows]
    retained = [i for i, r in enumerate(rows) if r[3] == "retained"]
    flex = [i for i in range(len(rows)) if i not in retained]
    labels = []
    for values in product((0, 1), repeat=len(flex)):
        replacement = dict(zip(flex, values))
        labels.append([replacement.get(i, row[4]) for i, row in enumerate(rows)])
    y = np.array(labels)
    agree(y, cases.y, "World ordering", 0)
    for fixed in ("40", "41"):
        wanted = np.ones(len(y), bool)
        for j in flex:
            if rows[j][4] is not None:
                wanted &= y[:, j] == rows[j][4]
            elif fixed == "41" and rows[j][0] == 1211:
                wanted &= y[:, j] == 0
        require(np.array_equal(wanted, cases.worlds[fixed]), "World masks")
    frozen = public("opener-bounds.json")
    xx = [np.array([r[5] for r in rows]), np.array([r[5] + r[6] for r in rows])]
    compared, flips = 0, 0
    worst = 0.
    unsupported = {}
    for key, panel in panels.items():
        linked, retrain = key.startswith("linked"), key.endswith("both")
        pool = retained if key.startswith("retained") else list(range(len(rows)))
        for name in ["full"] + sorted(set(dates)) + (["pair"] if linked else []):
            omit = [name] if name != "pair" else ["2015-03-31", "2015-04-01"]
            forecast = []
            for j, x in enumerate(xx):
                op, drop = dual(x, dates, pool, omit if retrain else [], linked)
                if drop:
                    require(key == "retained_both" and name not in panel, "Unexpected abstention")
                    unsupported[name] = drop
                    break
                pred = np.clip(y @ op.T, 0, 1)
                if key == "retained_eval" and name == "full":
                    agree(pred[0], [r["p" + str(j)] for r in frozen["case_predictions"]],
                          "Independent frozen probabilities")
                for day in sorted(set(dates) - set(omit)):
                    test = np.array(dates) == day
                    prohibited = test.copy()
                    if linked and day in ("2015-03-31", "2015-04-01"):
                        prohibited |= np.isin(dates, ["2015-03-31", "2015-04-01"])
                    if retrain:
                        prohibited |= np.isin(dates, omit)
                    require(not op[np.ix_(test, prohibited)].any(), "Forbidden dual influence")
                    flipped = 1 - y[0]
                    flipped[~prohibited] = y[0, ~prohibited]
                    agree(np.clip(op[test] @ flipped, 0, 1), pred[0, test], "Label flip", 1e-12)
                    flips += 1
                forecast.append(pred)
            else:
                p, a = forecast
                for step in (0., .5, 1.):
                    residuals = 2 * (y - (1-step)*p - step*a) ** 2
                    direct = np.mean([residuals[:, np.array(dates) == d].mean(axis=1)
                                      for d in sorted(set(dates) - set(omit))], axis=0)
                    s = panel[name]
                    delta = np.abs(direct - (s.b - s.margin(0., step)))
                    require(np.all(delta < 1e-10), "Independent panel mismatch")
                    worst = max(worst, float(delta.max()))
                    compared += len(direct)
    require(unsupported == refusals, "Unsupported fold difference")
    return {"cases": len(rows), "features": 125, "worlds": len(y),
            "flipped_fold_labels": flips, "loss_checks": compared, "max_discrepancy": worst}


def direct_controls(data, scores, fixed, linked):
    """Augmented least squares, direct feature replacements, donor-by-donor scoring."""
    y = data.y[data.worlds[fixed]]
    pool = data.kept | data.eight | (data.ninth if fixed == "41" else False)
    dates = data.date.tolist()
    total, worst = 0, 0.
    for omitted, reference in scores.items():
        linked_days = {"2015-03-31", "2015-04-01"}
        drop = linked_days if omitted == "pair" else {omitted}
        days = sorted(set(dates)-drop)
        out = {name: np.zeros(len(y)) for name in reference if name not in ("curve", "donor_only")}
        decoys = reference.get("donor_only")
        if decoys is not None:
            eligible = [d for d in days if dates.count(d) > 1]
            check = {name: np.zeros(len(y)) for name in ("cue", "wrong", "mean_wrong")}
            require(decoys["tied_dates"] == sorted(set(days)-set(eligible)), "Singleton dates")
            agree(decoys["weight"], 1-len(eligible)/len(days), "Singleton weights")
        for day in days:
            exclude = linked_days if linked and day in linked_days else {day}
            ix = [j for j, date in enumerate(dates) if pool[j] and date not in (exclude | drop)]
            freq = Counter(dates[j] for j in ix)
            wt = np.array([1/freq[dates[j]] for j in ix])
            wt /= wt.sum()
            fraction = np.average(data.ref[ix], weights=wt)
            fits = []
            for x in data.x:
                train = x[ix]
                mean = np.average(train, axis=0, weights=wt)
                s = np.average((train-mean)**2, axis=0, weights=wt)**.5
                s[s < 1e-12] = 1.
                aug = np.column_stack([np.ones(len(ix)), (train-mean)/s]) * np.sqrt(wt[:, None])
                aug = np.vstack((aug, np.diag([0.]+[.1**.5]*x.shape[1])))
                rhs = np.r_[np.sqrt(wt)*data.ref[ix], np.zeros(x.shape[1]+1)]
                co = np.linalg.lstsq(aug, rhs, rcond=None)[0]
                fits.append((co[0] - mean @ (co[1:]/s), co[1:]/s))
            ids = [j for j, date in enumerate(dates) if date == day]
            for i in ids:
                p, a = [np.clip(inter + x[i] @ slope, 0, 1)
                        for (inter, slope), x in zip(fits, data.x)]
                alt = []
                for j in [v for v in ids if i != v] or [i]:
                    row = data.x[1][i].copy()
                    donor = data.x[1][j, -32:-4]
                    if row[-4]:
                        row[-3] = float(row[42:65].argmax() != donor[5:].argmax())
                        # Transport the change by the difference between the two current codas.
                        row[-2] += donor[1]-row[-31]
                        row[-1] += donor[2]-row[-30]
                    row[-32:-4] = donor
                    alt.append(np.clip(fits[1][0] + row @ fits[1][1], 0, 1))
                values = {"history": [p], "cue": [a], "rate": [fraction], "half": [(a+p)/2],
                          "wrong": alt, "half_wrong": [(v+p)/2 for v in alt],
                          "mean_wrong": [np.mean(alt)], "half_rate": [(p+fraction)/2]}
                for name, pred in values.items():
                    terms = sum(2*(y[:, i]-v)**2 for v in pred)/len(pred)
                    out[name] += terms/(len(days)*len(ids))
                    if decoys is not None and day in eligible and name in check:
                        check[name] += terms/(len(eligible)*len(ids))
        if decoys is not None:
            for name, values in check.items():
                agree(values, decoys[name], "Scored only where donors exist", 1e-10)
        out["variance"] = out["wrong"]-out["mean_wrong"]
        for name, actual in out.items():
            agree(actual, reference[name], "Counterfactual replay", 1e-10)
            worst = max(worst, float(np.max(abs(actual-reference[name]))))
            total += len(y)
    return {"checks": total, "max_discrepancy": worst}


S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def extra_link(s19a, s01):
    """One published S01 sensitivity, checked with decimal source times."""
    from decimal import Decimal as Dec
    from study import SOURCE, verified

    def rows(path, digest):
        verified(path, digest)
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    a, b = rows(s19a, SOURCE), rows(s01, S01)
    require((len(a), len(b)) == (3933, 3840), "Export sizes")
    tag = a[1211]["Tag"]
    left = [i for i, r in enumerate(a) if r["Tag"] == tag]
    right = [j for j, r in enumerate(b) if r["REC"].startswith(tag)]
    # Date occurs in numeric and Hebrew forms. Use the frozen tag day and year.
    dates = {date(int(a[i]["Date"][-4:]), 1, 1)+timedelta(days=int(tag[2:5])-1) for i in left}
    require(dates == {date(2015, 3, 2)}, "Ambiguous deployment date")
    require(a[1212]["Tag"] == tag and a[1211]["REC"] == a[1212]["REC"]
            and a[1211]["Bout"] != a[1212]["Bout"], "Expected a source group change")

    def signature(r):
        n = int(r["nClicks"])
        return [Dec(r["TsTo"])] + [Dec(r[f"ICI{k}"]) for k in range(1, n)]

    def close(r, q, eps):
        if r["nClicks"] != q["nClicks"] or abs(Dec(r["TsTo"])-Dec(q["TsTo"])) > eps:
            return False
        return all(abs(v-w) <= eps for v, w in zip(signature(r), signature(q), strict=True))

    # Do not prune ambiguous matches by response label or match to a preferred target.
    for ms in ("0.5", "1.0", "2.0"):
        eps = Dec(ms)/1000
        matches = []
        for i in (1211, 1212):
            js = [j for j in right if close(a[i], b[j], eps)]
            require(len(js) == 1 and [k for k in left if close(a[k], b[js[0]], eps)] == [i],
                    "Non-unique shape link")
            matches.append(js[0])
        j, k = matches
        order = sorted((Dec(r["TsTo"]), v) for v, r in enumerate(b) if r["REC"] == b[j]["REC"])
        same = [v for _, v in order]
        require(same[same.index(j)+1] == k, "Not the immediate row")
        gap = Dec(b[k]["TsTo"]) - sum(signature(b[j]))
        old = next(x for x in public("opener-crosswalk.json")["tolerances"][ms]["cases"]
                   if x["anchor"] == 1211)
        require((j, k) == (old["s01_anchor"], old["s01_target"]) and old["mapped_target"] == 1212
                and 5 < gap <= 60 and old["h"] == 0 and old["old_h"] is None
                and old["rec_calibrated"], "Different alternate target or status")
        require(abs(float(gap)-old["next_gap"]) < 1e-9, "Alternate gap")
    return {"tolerances_ms": [.5, 1., 2.], "same_rec": True, "same_bout": False,
            "date_strings": len({a[i]["Date"] for i in left}), "deployment_dates": len(dates),
            "mutual_unique": True, "gap_s": float(gap), "alternate_h": 0}
