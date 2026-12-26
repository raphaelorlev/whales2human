"""Rebuild recent marks from CSV. Use #737 for date, flag and interval selection only."""
import csv
import importlib.util
import math
import os
import sys
from bisect import bisect_left as left, bisect_right as right
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
from scipy.optimize import minimize

path = Path(__file__).resolve().parents[1] / "wearer_join.py"
spec = importlib.util.spec_from_file_location("wj", path)
wj = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wj)


def disagreement_audit(records, intervals):
    """Post hoc. Repeated membership need not mean distinct calls."""
    counts = Counter()
    unique = set()
    print("B line, recent A lines, preceding A line, gap ms, local label")
    for tag, group in records.items():
        marks, roles = [], {}
        for s, line, row in group:
            if row["Focal"].strip() != "0.0":
                continue
            roles[line] = row["Whale"].strip()
            marks.append((s, line, True))
            for j in range(1, min(int(row["nClicks"]), 41)):
                dt = Decimal(row[f"ICI{j}"])
                if dt <= 0:
                    break
                counts["within gaps"] += 1
                counts["above one second"] += dt > 1
                marks.append((marks[-1][0]+dt, line, False))
        if not marks:
            continue
        marks.sort()
        at = [c for c, _, _ in marks]
        preceding = {}
        for s, line, start in marks:
            if not start:
                continue
            counts["A starts"] += 1
            k = left(at, s)
            if not k:
                counts["first on tag"] += 1
            elif s-at[k-1] <= 1:
                prev = marks[left(at, at[k-1])][1]
                same = "unknown" if not roles[line] or not roles[prev] else (
                    "same" if roles[prev] == roles[line] else "different")
                preceding[line] = prev, s-at[k-1], same
                counts["A preceded within second"] += 1

        for event in intervals[tag]:
            if not event["event"]:
                continue
            for v in intervals[tag]:
                if v["L"] + wj.U // 10**9 < event["L"]:
                    continue
                t = Decimal(v["E"]+event["L"])/wj.U
                window = marks[left(at, t-1):left(at, t)]
                starts = [line for _, line, start in window if start]
                if event is v:
                    counts["event first on tag"] += int(t-1 <= at[0] < t)
                    counts["event C alone"] += int(bool(window) and not starts)
                # When gaps never exceed one second within rows, R is a subset of P.
                if not starts or any(line not in preceding for line in starts):
                    continue
                counts["P-only members"] += 1
                for line in starts:
                    if line not in unique:
                        unique.add(line)
                        counts["unique A "+preceding[line][2]] += 1
                if event is v:
                    prev, gap, label = preceding[starts[0]]
                    print(event["target"], starts, prev, f"{gap*1000:.3f}", label)
    assert not counts["above one second"] and counts["P-only members"] == 1555
    print("Unique P-only A lines", len(unique))
    for label in sorted(counts):
        print(label, counts[label])


def read(root):
    rows = wj.load(root, wj.manifest())
    intervals = wj.build(rows, wj.tag_dates(rows))[0]
    by_tag = defaultdict(list)
    for v in intervals:
        by_tag[v["tag"]].append(v)
    records = defaultdict(list)
    with (root / wj.S19A).open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            records[row["Tag"]].append((Decimal(row["TsTo"]), i, row))

    disagreement_audit(records, by_tag)
    design, offsets, days = [], [], []
    for tag, group in by_tag.items():
        a, b, clicks, beats = [], [], [], []
        last, due = {}, {}
        for s, i, row in sorted(records[tag]):
            if row["Focal"].strip() == "1.0":
                if b and 1.5 <= float(s)-float(b[-1]) <= 8:
                    due[i] = float(s)+(float(s)-float(b[-1]))
                b.append(s)
            if row["Focal"].strip() != "0.0":
                continue
            a.append(s)
            role = row["Whale"].strip()
            gap = s-last.get(role, s)
            if Decimal("1.5") <= gap <= 8:
                beats.extend(s+j for j in [gap, 2*gap] if j <= 12)
            last[role] = s
            clicks.append(s)
            for k in range(1, min(41, int(row["nClicks"]))):
                ici = Decimal(row[f"ICI{k}"])
                if ici <= 0:
                    break
                clicks.append(clicks[-1]+ici)
        beats.sort()
        clicks.sort()
        half = Decimal(".5")
        for event in group:
            if not event["event"]:
                continue
            offsets.append(len(design))
            days.append(event["date"])
            for v in [event]+[v for v in group if v != event]:
                if v["L"] + wj.U // 10**9 < event["L"]:
                    continue
                t = Decimal(v["E"]+event["L"])/wj.U
                due_at = due.get(v["line"])
                # Only the first click inside this one-second window can follow a full gap.
                k = left(clicks, t-1)
                recent = k < len(clicks) and clicks[k] < t
                resume = recent and left(clicks, clicks[k]-1) == k
                design.append([
                    due_at is not None and abs(float(t)-due_at) <= .5,
                    due_at is None,
                    math.log1p(left(b, t)-left(b, t-60)),
                    math.log1p(left(a, t-1)-left(a, t-60)),
                    right(beats, t+half) != left(beats, t-half),
                    math.log(2)*(left(a, t-1) != left(a, t)),
                    math.log(2)*resume,
                ])
    return np.array(design), np.array(offsets), np.array(days)


def verify(root):
    x, offsets, days = read(root)
    print("events members", len(days), len(x))
    for subset in (x, x[offsets]):
        p, r = subset[:, 5] > 0, subset[:, 6] > 0
        print("P only, R only, both", sum(p & ~r), sum(r & ~p), sum(p & r))

    index = np.repeat(np.arange(len(days)), np.diff(np.r_[offsets, len(x)]))
    for keep in (np.ones(len(days), bool), days != "2015-03-02"):
        sums = []
        for extra in [[], [5], [6]]:
            z = x[:, [0, 1, 2, 3, 4]+extra]
            total = 0.
            for d in sorted(set(days[keep])):
                train = keep & (days != d)

                def loss(w):
                    eta = z @ w
                    prob = np.exp(eta - np.maximum.reduceat(eta, offsets)[index])
                    prob /= np.bincount(index, prob)[index]
                    resid = prob*train[index]
                    resid[offsets] -= train
                    return (-np.log(prob[offsets[train]]).sum()+w@w/2, z.T @ resid+w)

                result = minimize(loss, np.zeros(z.shape[1]), jac=True, method="BFGS",
                                  options={"gtol": 1e-7})
                assert np.max(abs(result.jac)) < 1e-4
                eta = z @ result.x
                lp = eta[offsets]-np.logaddexp.reduceat(eta, offsets)
                total += lp[days == d].sum()
            sums.append(total/keep.sum())
        b, p, r = sums
        print(keep.sum(), f"P {p-b:.8f} R {r-b:.8f} R/P {(r-b)/(p-b):.6f}")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
