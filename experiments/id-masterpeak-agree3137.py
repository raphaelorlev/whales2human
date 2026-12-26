"""Audit agreement of choices without fitting a similarity gate."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import csv
import runpy
import sys

HERE = Path(__file__).resolve().parent
CHANNELS = ("near", "second-near", "far")
TRUTH = {"stay": "recent", "turn": "older"}


def choice(scores, rule):
    if scores is None:
        return None
    recent, older = scores
    if rule == "sound" and older == recent:
        return None
    return "older" if older-recent > (1.5 if rule == "checked" else 0) else "recent"


def decide(rows):
    for r in rows:
        scores = [r["scores"][channel] for channel in CHANNELS]
        r["complete"] = all(x is not None for x in scores)
        r["recency"] = "recent"
        for rule in ("checked", "sound"):
            votes = [choice(x, rule) for x in scores]
            assert votes[0] == r[rule]
            r["near_"+rule] = votes[0]
            r["unanimous_"+rule] = votes[0] if len(set(votes)) == 1 else None
            r["recent_on_"+rule] = "recent" if r["unanimous_"+rule] else None
            r["matched_"+rule] = None
            r["tie_"+rule] = r["complete"] and None in votes
    for date in sorted({r["date"] for r in rows}):
        day = [r for r in rows if r["date"] == date]
        for rule in ("checked", "sound"):
            n = sum(r["unanimous_"+rule] is not None for r in day)
            pool = [r for r in day if r["complete"] and r["near_"+rule] is not None]
            pool.sort(key=lambda r: (-max(r["scores"]["near"]), r["encounter"], float(r["query"])))
            assert len(pool) >= n
            for r in pool[:n]:
                r["matched_"+rule] = r["near_"+rule]


def summary(rows, policy):
    c = Counter()
    for r in rows:
        y = r["label"]
        action = r[policy]
        c.update(n=1, complete=int(r["complete"]), issued=int(action is not None),
                 missing=int(not r["complete"]), held=int(action is None))
        for label in ("stay", "turn", "outside", "unresolved"):
            c[label] += int(label == y)
            c[label+"_issued"] += int(label == y and action is not None)
        c.update(stay_wrong=int(y == "stay" and action == "older"),
                 turn_wrong=int(y == "turn" and action == "recent"),
                 correct=int(y in TRUTH and action == TRUTH[y]),
                 wrong=int(y in TRUTH and action is not None and action != TRUTH[y]),
                 represented_held=int(y in TRUTH and action is None),
                 outside_recent=int(y == "outside" and action == "recent"),
                 outside_older=int(y == "outside" and action == "older"))
        if policy.startswith("unanimous_"):
            rule = policy.split("_")[1]
            near, match = r["near_"+rule], r["matched_"+rule]
            near_wrong = y in TRUTH and near != TRUTH[y]
            c.update(outside_also_pure=int(y == "outside" and action is not None and action == r["unanimous_sound"]),
                     wrong_also_pure=int(near_wrong and action is not None and action == r["unanimous_sound"]),
                     tied=int(r["tie_"+rule]),
                     disagree=int(r["complete"] and not r["tie_"+rule] and action is None),
                     correct_withheld=int(y in TRUTH and not near_wrong and action is None),
                     wrong_withheld=int(near_wrong and action is None),
                     outside_withheld=int(y == "outside" and action is None))
            for name, applies in (("correct", y in TRUTH and not near_wrong), ("wrong", near_wrong),
                                  ("outside", y == "outside"), ("unresolved", y == "unresolved")):
                c[name+"_shared"] += int(applies and action is not None and match is not None)
                c[name+"_only_unanimous"] += int(applies and action is not None and match is None)
                c[name+"_only_matched"] += int(applies and action is None and match is not None)
    assert c["correct"]+c["wrong"]+c["represented_held"] == c["stay"]+c["turn"]
    assert c["issued"] == c["correct"]+c["wrong"]+c["outside_issued"]+c["unresolved_issued"]
    return c


def audit(tables, helpers, driver):
    if sha256(driver.read_bytes()).hexdigest() != "1478f75fe43400d0f0e066f3a270b27a8125f32d70fd60fb5a291f656bd2a213":
        raise ValueError("Expected #3144 id-bandcopy-agree3137.py")
    api = runpy.run_path(str(driver))
    rows, metadata = api["load"](tables, helpers)
    for r in rows:
        r["field"], = [x[6:] for x in metadata[r["encounter"]] if x.startswith("field ")]
    decide(rows)
    groups = [("all", rows)]
    groups += [(d, [r for r in rows if r["date"] == d]) for d in sorted({r["date"] for r in rows})]
    groups += [("omit_"+f, [r for r in rows if r["field"] != f]) for f in sorted({r["field"] for r in rows})]
    policies = ["recency"]+[prefix+rule for rule in ("checked", "sound")
                            for prefix in ("near_", "unanimous_", "matched_", "recent_on_")]
    for scope, group in groups:
        results = {p: summary(group, p) for p in policies}
        for rule in ("checked", "sound"):
            u = results["unanimous_"+rule]
            assert u["issued"] == results["matched_"+rule]["issued"]
            assert u["held"] == u["missing"] + u["disagree"] + u["tied"]
        for p, counts in results.items():
            yield dict(scope=scope, policy=p, **counts)


if __name__ == "__main__":
    assert choice((0, 1.5), "checked") == "recent" and choice((1, 1), "sound") is None
    helpers = Path(sys.argv[2]) if len(sys.argv)>2 else HERE
    directory = Path(sys.argv[3]) if len(sys.argv)>3 else HERE
    records = list(audit(Path(sys.argv[1]), helpers, directory/"id-bandcopy-agree3137.py"))
    with Path(__file__).with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(dict.fromkeys(k for r in records for k in r)), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
