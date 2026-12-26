"""Paired completion and date-deletion study. All scores are date means."""
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "dialogue-seven-forecast"
PINS = {
    "opener_bounds.py": "1f1452a1cea20365ecb9f253ff3e6f2940375d11c2a357d83ab3f4a52e3778d8",
    "cases.py": "eb4b618021b403e8a1a5d58163c70c81f306e136a25e400d65d6f821216157d4",
    "selection_audit.py": "acfa0c5a4f4c674fdee2c81409811534c8199fceb9e4b61555b039a9e30e8fbb",
    "opener-bounds.json": "13b06afac1325dea05606bed95e5e3f750571ffb19a2953aea31cbe7ecd96f4b",
    "opener-crosswalk.json": "1c60efa4597d2e386c91bfef8e28c0425d4c227face612e39de200c4e150db8c",
    "opener-audit-budget.json": "a3194def92e602310fd2b342c43b4709023d6f8de9187bf22e8b86cef99e6d0f",
    "result.json": "3c21ea32b2cbbfa18e2d94b969161f7f5daad52e3ba01b702b56e48a2fc14065",
}
SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LINK = ("2015-03-31", "2015-04-01")
HUGE = "2015-03-02"
APRIL = "2014-04-29"
FULL = "full"
PAIR = "pair"
EPS = 1e-10
RATES = (0., .02)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def agree(x, y, label, tol=1e-9):
    a, b = np.asarray(x), np.asarray(y)
    require(a.shape == b.shape and np.all(np.abs(a - b) <= tol), label)


def verified(path, digest):
    data = Path(path).read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, f"Wrong version of {Path(path).name}")
    return data


def public(name):
    return json.loads(verified(PARENT / name, PINS[name]))


class Cases:
    def __init__(self, csv):
        require(__debug__, "Run without -O, including for parent assertions")
        verified(csv, SOURCE)
        for name, digest in PINS.items():
            verified(PARENT / name, digest)
        parent = runpy.run_path(str(PARENT / "opener_bounds.py"))
        train, self.rows = parent["collect"](csv)
        r = self.rows
        old = public("opener-bounds.json")
        require(Counter(x["status"] for x in r) == old["status_counts"], "Changed eligibility")
        cross = {x["anchor"]: x for x in public("opener-crosswalk.json")["tolerances"]["1.0"]["cases"]}
        self.ids = np.array([x["anchor"] for x in r])
        require(len(set(self.ids)) == len(cross) == len(r) == 45 and
                np.all(np.diff(self.ids) > 0) and len(train) == 32, "Row geometry")
        extra = {}
        for row, frozen in zip(r, old["case_predictions"], strict=True):
            require(all(frozen[k] == row[k] for k in ("anchor", "date", "target", "y", "status")),
                    "Changed parent case")
            alt = cross[row["anchor"]]
            require(alt["old_h"] == row["y"] and alt["date"] == row["date"] and
                    alt["status"] == row["status"], "Crosswalk mismatch")
            if alt["h"] is not None:
                if row["y"] is None:
                    extra[row["anchor"]] = alt["h"]
                else:
                    require(alt["h"] == row["y"], "Conflicting views")
        require(extra == {1211: 0}, "Alternate view")
        self.date = np.array([x["date"] for x in r])
        self.days = sorted(set(self.date.tolist()))
        require([sum(self.date == d) for d in self.days] == [2, 5, 14, 3, 6, 4, 1, 1, 4, 2, 3],
                "Date geometry")
        self.kept = np.array([x["status"] == "retained" for x in r])
        self.eight = np.array([x["status"] == "excluded_recorded" for x in r])
        self.ninth = self.ids == 1211
        self.free = ~(self.kept | self.eight)
        self.ref = np.array([x["y"] or 0 for x in r])
        self.x = [np.array([x["base"] for x in r]), np.array([x["base"] + x["extra"] for x in r])]
        require([a.shape for a in self.x] == [(45, 93), (45, 125)] and self.ref[self.kept].sum() == 5,
                "Features or labels")
        self.y = np.tile(self.ref, (8192, 1))
        self.y[:, ~self.kept] = (np.arange(8192)[:, None] >> np.arange(12, -1, -1)) & 1
        known = np.all(self.y[:, self.eight] == self.ref[self.eight], axis=1)
        self.worlds = {"32": np.ones(len(known), bool), "40": known,
                       "41": known & (self.y[:, self.ninth].ravel() == 0)}
        require([m.sum() for m in self.worlds.values()] == [8192, 32, 16], "Worlds")

    def scenarios(self, linked):
        return [FULL, *self.days] + ([PAIR] if linked else [])

    def active(self, omitted):
        return ~np.isin(self.date, LINK) if omitted == PAIR else self.date != omitted

    def folds(self, pool, omitted, linked):
        active = self.active(omitted)
        block = np.where(np.isin(self.date, LINK), PAIR, self.date) if linked else self.date
        for held in sorted(set(block[active].tolist())):
            train = pool & active & (block != held)
            test = active & (block == held)
            yield held, train, test

    def weights(self, mask):
        counts = Counter(self.date[mask])
        return np.array([1 / (len(counts) * counts[d]) for d in self.date[mask]])


def operators(data, pool, omitted, linked):
    """Weighted primal normal equations, intercept included and unpenalized."""
    folds = list(data.folds(pool, omitted, linked))
    failed = {d: [int(t.sum()), len(set(data.date[t]))] for d, t, _ in folds
              if t.sum() < 20 or len(set(data.date[t])) < 4}
    if failed:
        return None, failed
    op = np.zeros((2, len(data.ids), len(data.ids)))
    for _, train, held in folds:
        w = data.weights(train)
        for x, matrix in zip(data.x, op):
            mu = w @ x[train]
            sd = np.sqrt(w @ np.square(x[train] - mu))
            sd[sd < 1e-12] = 1.
            a = np.column_stack((np.ones(len(pool)), (x - mu) / sd))
            rhs = a[train].T * w
            gram = rhs @ a[train] + np.diag([0.] + [.1] * x.shape[1])
            matrix[np.ix_(held, train)] = np.linalg.solve(gram, a[held].T).T @ rhs
        require(not np.any(op[:, held][:, :, ~train]), "Influence from a non-training label")
        agree(op[:, held].sum(axis=2), np.ones((2, held.sum())), "Lost intercept")
    return op, {}


def predict(op, y):
    positive = np.clip(y @ op.transpose(0, 2, 1), 0., 1.)
    negative = np.clip((1 - y) @ op.transpose(0, 2, 1), 0., 1.)
    denom = positive + negative
    return np.divide(positive, denom, out=np.full_like(denom, .5), where=denom > 0)


@dataclass
class Scores:
    b: np.ndarray
    l: np.ndarray
    q: np.ndarray

    @property
    def gain(self):
        return self.l - self.q

    def take(self, index):
        return Scores(self.b[index], self.l[index], self.q[index])

    def margin(self, r, step=1.):
        return step * (self.l - step * self.q) - r * self.b


def score(data, pred, omitted):
    ok = data.active(omitted)
    w = data.weights(ok)
    p, a = pred[:, :, ok]
    diff = a - p
    e = data.y[:, ok] - p
    b = 2 * np.square(e) @ w
    l = 4 * (e * diff) @ w
    q = np.broadcast_to(2 * np.square(diff) @ w, b.shape)
    require(np.all(b > 0) and np.all(q >= 0), "Undefined baseline or curvature")
    s = Scores(b, l, q)
    agree(b - s.gain, 2 * np.square(data.y[:, ok] - a) @ w, "Brier expansion", 1e-12)
    return s


def replay_retained(data, pred):
    ref = public("opener-bounds.json")
    agree(pred[:, 0].T, [[x["p0"], x["p1"]] for x in ref["case_predictions"]],
          "Parent forecasts")
    scores = public("result.json")["endpoints"]["initiation"]["date_scores"]
    require([s[0] for s in scores] == data.days, "Parent date list")
    for d, n, b, a, *_ in scores:
        m = data.kept & (data.date == d)
        require(m.sum() == n, "Retained counts")
        agree(2 * np.square(data.ref[m] - pred[:, 0, m]).mean(axis=1), [b, a], d)


def calculate(data):
    panels, refusals = {}, {}
    for name, kept, linked in [("retained", True, False), ("refit", False, False),
                               ("linked", False, True)]:
        pool = data.kept if kept else np.ones(len(data.ids), bool)
        fixed, rebuilt = {}, {}
        for omitted in data.scenarios(linked):
            op, failed = operators(data, pool, omitted, linked)
            if omitted == FULL:
                require(not failed, "Unsupported full fit")
                original = predict(op, data.y[:1] if kept else data.y)
                if kept:
                    replay_retained(data, original)
            fixed[omitted] = score(data, original, omitted)
            if failed:
                require(kept, "Unsupported refit")
                refusals[omitted] = failed
            else:
                fresh = predict(op, data.y[:1] if kept else data.y)
                rebuilt[omitted] = score(data, fresh, omitted)
        panels[name + "_eval"] = fixed
        panels[name + "_both"] = rebuilt
    return panels, refusals
