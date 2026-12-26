"""Review checks. Reconstruct the five unresolved labels without the main world masks."""
from itertools import product

import numpy as np

from independent import dual, reconstruct
from study import EPS, FULL, HUGE, LINK, PAIR, agree, require


def refits(rows, linked):
    """Direct losses for the full panel and every deletion, including training."""
    dates = [r[1] for r in rows]
    unknown = [i for i, r in enumerate(rows) if r[4] is None]
    values = list(product((0, 1), repeat=len(unknown)))
    y = np.tile([r[4] if r[4] is not None else 0 for r in rows], (len(values), 1))
    y[:, unknown] = values
    designs = [np.array([r[5] for r in rows]), np.array([r[5] + r[6] for r in rows])]
    panels = {}
    for key in [FULL, *sorted(set(dates))] + ([PAIR] if linked else []):
        omit = LINK if key == PAIR else (key,)
        losses = []
        for design in designs:
            op, failed = dual(design, dates, range(len(rows)), omit, linked)
            require(not failed, "Unsupported sensitivity fold")
            error = 2 * (y - (y @ op.T).clip(0, 1))**2
            means = [error[:, np.array(dates) == d].mean(axis=1)
                     for d in sorted(set(dates) - set(omit))]
            losses.append(np.mean(means, axis=0))
        b, a = losses
        require(np.all(b > 0), "Nonpositive history loss")
        panels[key] = (b, a)
    return y, panels


def describe(panels, select):
    base = np.stack([b[select] for b, _ in panels.values()])
    gain = base - np.stack([a[select] for _, a in panels.values()])
    margin = gain - .02 * base
    require(np.all(abs(margin) > EPS), "Sensitivity threshold tie")
    passed = np.all(margin > EPS, axis=0)
    worst = (gain / base).min(axis=0)
    return {"completions": len(passed), "pass": int(passed.sum()),
            "worst_relative": [float(worst.min()), float(worst.max())]}, passed


def audit(csv_path, data, panels):
    onset = reconstruct(csv_path)
    end = reconstruct(csv_path, history_from_end=True)
    pivot = [i for i, r in enumerate(onset) if r[0] == 1211]
    require(len(pivot) == 1 and onset[pivot[0]][4] is None, "Expected unresolved 1211")
    pos = pivot[0]
    for first, second in zip(onset, end, strict=True):
        require(first[:5] == second[:5] and first[6] == second[6], "Moved target or cue")
        require(first[5][:3] == second[5][:3] and first[5][8:] == second[5][8:],
                "Clock changed an unrelated feature")
    changed = np.abs(np.array([r[5] for r in onset]) - np.array([r[5] for r in end])) > 1e-12
    result = {"changed_lag_and_count_columns": changed[:, 3:8].sum(axis=0).tolist()}
    for linked, name in [(False, "refit_both"), (True, "linked_both")]:
        y, original = refits(onset, linked)
        other_y, shifted = refits(end, linked)
        reduced_y, reduced = refits(onset[:pos] + onset[pos+1:], linked)
        zero = y[:, pos] == 0
        one = ~zero
        require(np.array_equal(y, other_y), "Clock changed labels")
        for mask in (zero, one):
            require(np.array_equal(np.delete(y[mask], pos, axis=1), reduced_y),
                    "Unpaired 1211 comparison")
        use = data.worlds["40"]
        agree(y, data.y[use], "Completion ordering", 0)
        require(original.keys() == panels[name].keys(), "Omission keys")
        for key, (b, a) in original.items():
            ref = panels[name][key].take(use)
            agree(b, ref.b, "History replay", 1e-10)
            agree(a, ref.b - ref.gain, "Opener replay", 1e-10)
        # Removing 2 March already removes 1211 under either assignment.
        for full, dropped in zip(original[HUGE], reduced[HUGE], strict=True):
            for mask in (zero, one):
                agree(full[mask], dropped, "Influence of an omitted window", 1e-10)
        entry = {}
        for label, fits in [("onset", original), ("end", shifted)]:
            low, p0 = describe(fits, zero)
            high, p1 = describe(fits, one)
            entry[label] = {"zero": low, "one": high,
                            "fail_to_pass": int((~p0 & p1).sum()),
                            "pass_to_fail": int((p0 & ~p1).sum())}
        entry["drop_1211"] = describe(reduced, slice(None))[0]
        result[name] = entry
    return result
