"""Rebuild raw slot keys and predictions, then explicitly enumerate all bin shifts."""

import csv
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import expected_turn_check as check


def verify_group(train, rows, calls, reported):
    # Recover R and both hypothetical forecasts by scoring cloned test rows.
    prior = sum(row["cue"] for row in train) / len(train)
    bins, origins = defaultdict(list), {}
    previous = defaultdict(list)
    for row in rows:
        tag, u, v, mark = row["key"]
        anchor = calls[v]
        voice = (tag, anchor.rec, anchor.role)
        now = 2 * anchor.ts - calls[u].ts + Decimal(".6")
        slot = (now - origins.setdefault(voice, now)) // 20
        bins[voice, slot].append(row)
        old = previous[voice]
        while old and old[0][0] < now - 20:
            old.pop(0)
        n, hits = len(old), sum(bit for _, bit in old)
        old.append((now, int(mark != 0)))
        row["recent"] = dict(row, cue=(prior + hits) / (n + 1))
        row["zero"] = dict(row, cue=0)
        row["one"] = dict(row, cue=1)
        assert [int(reported[row["key"]][k]) for k in ("n", "hits")] == [n, hits]
    check.forecast(train, rows + [r[k] for r in rows for k in ("recent", "zero", "one")])
    for group in bins.values():
        for i, row in enumerate(group):
            shifts = []
            for shift in range(len(group)):
                bit = group[i - shift]["cue"]
                pred = row["one" if bit else "zero"]["cue_prediction"]
                shifts.append((pred - row["y"]) ** 2)
            result = reported.pop(row["key"])
            got = [float(result[k]) for k in ("y", "H", "R", "M", "shift")]
            wanted = [
                row["y"],
                row["history"],
                row["recent"]["cue_prediction"],
                row["cue_prediction"],
                np.mean(shifts),
            ]
            np.testing.assert_allclose(got, wanted, atol=1e-9, rtol=0)


def details(future, alternatives):
    later = [r for r in future if r["tag"] in check.LATER]

    def saving(r):
        return float(r["R2"]) - float(r["M2"])

    marked = [r for r in later if int(r["mark"])]
    print("wins on later marks", sum(saving(r) > 0 for r in marked))
    for pick in min, max:
        r = pick(marked, key=saving)
        print("marked extreme", *(r[k] for k in ("tag", "u", "v", "mark", "y", "R", "M")))
    for cold in True, False:
        subset = [r for r in later if (int(r["n"]) == 0) == cold]
        gains = [mean(saving(r) for r in subset if r["tag"] == t) for t in check.LATER]
        print("cold" if cold else "warm", len(subset), mean(gains))

    def wins(rows):
        return {
            (r["tag"], r["u"], r["v"]): saving(r) > 0
            for r in rows
            if r["target"] == "future" and r["tag"] in check.LATER
        }

    raw = wins(later)
    for path in alternatives:
        with Path(path).open() as f:
            other = wins(csv.DictReader(f))
        common = raw.keys() & other.keys()
        print(
            Path(path).name,
            "common",
            len(common),
            "winner changes",
            sum(raw[k] != other[k] for k in common),
        )


def main(root, path, alternatives):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with path.open() as f:
        future = [row for row in csv.DictReader(f) if row["target"] == "future"]
    reported = {(r["tag"], int(r["u"]), int(r["v"]), int(r["mark"])): r for r in future}
    assert len(future) == len(reported)
    tags = check.DEV + check.LATER
    retag, files = check.verify(root, tags)
    data = check.annotations(retag, tags)
    calls = {m.line: m for marks, _ in data.values() for m in marks}
    by_tag = {t: check.build(t, files[t], *data[t]) for t in tags}
    for group in (["106a"], ["114b"], ["119a"], ["061b"], ["078a", "085a"], ["090a"], check.LATER):
        train = [r for t in check.DEV if t not in group for r in by_tag[t]]
        test = [r for t in group for r in by_tag[t]]
        verify_group(train, test, calls, reported)
    assert not reported
    details(future, alternatives)
    print("Verified", len(future), "future rows including R and exact shifted losses")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:])
