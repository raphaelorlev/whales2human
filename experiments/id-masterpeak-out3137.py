"""Nested out-of-field calibration for refusing an outside-bearing assignment."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import csv
import runpy
import sys
import numpy as np

HERE = Path(__file__).parent
METHODS = ("near", "context", "sound")


def key(r):
    return r["encounter"], r["query"]


def resources(r):
    return ({"field:"+r["field"], "date:"+r["date"].replace("-", "")} |
            {"file:"+f for f in r["files"]} | {"date:"+f.split("_")[1] for f in r["files"]})


def split(api, rows, field):
    train, test = api["split"](rows, field)
    forbidden = set.union(*(resources(r) for r in test))
    train = [r for r in train if r["y"] is not None and not resources(r) & forbidden]
    assert {key(r) for r in train} == {key(r) for r in rows if r["y"] is not None
                                      and not resources(r) & forbidden}
    assert {key(r) for r in test} == {key(r) for r in rows if r["field"] == field}
    return train, test


def scores(api, train, test):
    out = {"near": [float(r["best"]) for r in test]}
    if train:
        pred = api["predict"](train, test)
        for method in ("context", "sound"):
            out[method] = 1-np.asarray(pred[method])
            assert np.isfinite(out[method]).all()
    return out


def evaluate(api, rows):
    folds, decisions = [], []
    for field in sorted({r["field"] for r in rows}):
        outer, test = split(api, rows, field)
        values = {k: [] for k in METHODS}
        included = []
        for inner in sorted({r["field"] for r in outer}):
            train, valid = split(api, outer, inner)
            outer_test = set.union(*(resources(t) for t in test))
            assert all(not resources(r) & outer_test for r in train+valid)
            outside = [i for i, r in enumerate(valid) if r["y"] == 1]
            included.extend(key(valid[i]) for i in outside)
            for k, v in scores(api, train, valid).items():
                values[k].extend(v[i] for i in outside)
            folds.append(dict(section="inner", field=field, inner=inner, train=len(train),
                              train_outside=sum(r["y"] for r in train), held_n=len(valid),
                              held_outside=len(outside)))
        assert sorted(included) == sorted(key(r) for r in outer if r["y"] == 1)
        full = scores(api, outer, test)
        decisions.extend(dict(r, issue={}) for r in test)
        for k, cal in values.items():
            n = len(cal)
            available = n > 0 and n == len(included) and k in full
            cut = sorted(cal)[(9*n+9)//10-1] if available else float("inf")
            accepted = sum(v > cut for v in cal)
            assert 10*accepted <= n
            for i, r in enumerate(decisions[-len(test):]):
                r["issue"][k] = bool(available and full[k][i] > cut)
            folds.append(dict(section="threshold", field=field, method=k, train=len(outer),
                              train_outside=len(included), calibration=n, calibration_issued=accepted,
                              supported=int(available), threshold=format(cut, ".9g")))
    assert sorted(key(r) for r in decisions) == sorted(key(r) for r in rows)
    return decisions, folds


def summarize(rows, k):
    c = Counter(n=len(rows))
    for r in rows:
        issue = r["issue"][k]
        represented = r["y"] == 0
        correct = (r["label"], r["checked"]) in (("stay", "recent"), ("turn", "older"))
        c.update(issued=int(issue), represented=int(represented), correct=int(issue and correct),
                 wrong=int(issue and represented and not correct), held=int(not issue and represented),
                 outside=int(r["y"] == 1), outside_issued=int(issue and r["y"] == 1),
                 unresolved=int(r["y"] is None), unresolved_issued=int(issue and r["y"] is None))
        for ref in ("near", "context"):
            delta = int(issue)-int(r["issue"][ref])
            for group, flag in (("correct", correct), ("outside", r["y"] == 1)):
                c[group+"_added_vs_"+ref] += int(flag and delta > 0)
                c[group+"_removed_vs_"+ref] += int(flag and delta < 0)
    assert c["correct"]+c["wrong"]+c["held"] == c["represented"]
    assert c["issued"] == c["correct"]+c["wrong"]+c["outside_issued"]+c["unresolved_issued"]
    return c


def audit(folder, driver):
    if sha256(driver.read_bytes()).hexdigest() != "6134917c1450bde9fd1ead573f314bbd6ee521fd115efee3f93351be533fce33":
        raise ValueError("Expected #3144 id-bandcopy-out3137.py")
    api = runpy.run_path(str(driver))
    rows = api["load"](folder)
    assert len(rows) == 235
    assert all(r["checked"] == ("older" if float(r["score"]) < -1.5 else "recent") for r in rows)
    tested, folds = evaluate(api, rows)
    # Check the earlier gate only after freezing every decision.
    assert all(int(r["issue"]["near"]) == int(r["accepted"]) for r in tested)
    for field in ["all"]+sorted({r["field"] for r in tested}):
        group = [r for r in tested if field == "all" or r["field"] == field]
        for k in METHODS:
            yield dict(section="test", field=field, method=k, **summarize(group, k))
    yield from folds


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else HERE
    driver = Path(sys.argv[2]) if len(sys.argv)>2 else HERE/"id-bandcopy-out3137.py"
    data = list(audit(folder, driver))
    with Path(__file__).with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(dict.fromkeys(k for row in data for k in row)), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
