"""T-2930 timing control. Run from the root, stdout is the report, optional CSV via argv."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path

import numpy as np

PARENT = Path(__file__).resolve().parents[1] / "forward-pace"
sys.path.insert(0, str(PARENT))
import tracks as tr


def histories(i, files, past):
    rows = [(t, w) for t, group in files.items()
            if 600 < (i.t - t).total_seconds() < 648000 for w in group]
    assert tr.mean(w.log for _, w in rows) == i.c
    old = tr.mean(w.log for t, w in rows if (i.t - t).total_seconds() > 5400)
    if past is None:
        return dict(parent=i.c, old=old)
    t0, = [t for t, w in rows if w == past]
    return dict(parent=i.c, row=tr.mean(w.log for _, w in rows if w != past),
                file=tr.mean(w.log for t, w in rows if t != t0), old=old)


def errors(i, c, target, cue=None):
    h = .70 * i.b.log + .30 * c
    q = h + .20 * (i.a.log - c if cue is None else cue)
    return 100 * np.abs(np.array([h, q]) - target.log)


def gain(loss):
    return loss[0] - loss[1]


def review():
    for path, digest in [
        ("tracks.py", "9607a6e50af7a9718fb8b95fff4a263c553776fff5eef353ead50bfdc5d64066"),
        ("tables.sha256", "d0b1c3ff0493b9890c77c317c09d1bff1ebb55129c2d688a3802ef5ca9e19c4a"),
        ("results/decisions.csv", "b43425d8971b7b00a9b4dbf9cabcd61c86e6f4f02c942ffb5c5637fbcd6c11f1"),
    ]:
        assert hashlib.sha256((PARENT / path).read_bytes()).hexdigest() == digest
    tr.verify()
    with (PARENT / "results/decisions.csv").open() as f:
        parent = {(r["deployment"], int(r["B"])): r for r in csv.DictReader(f)}
    records, flow, status = [], Counter(), defaultdict(Counter)
    files_by_set = defaultdict(set)
    for name in tr.FILES:
        files = tr.read(name)
        stamp = {w.line: t for t, group in files.items() for w in group}
        issues, counts = tr.issue(name, files)
        flow.update(counts)
        donors = []
        for t in {i.t for i in issues}:
            prefix = {u: v for u, v in files.items() if u <= t}
            assert tr.issue(name, prefix)[0] == [i for i in issues if i.t <= t]
        for i in issues:
            left, p = tr.match(i, files, direction=-1)
            right, f = tr.match(i, files)
            sign = "shorter" if i.a.log < i.c else "longer_or_equal"
            status["past", sign][left] += 1
            status["future", sign][right] += 1
            r = parent.pop(i.key)
            assert (r["date"], int(r["A"]), r["status"], r["target"]) == (
                str(i.t.date()), i.a.line, right, str(f.line) if f else "")
            if f:
                assert abs(float(r["gain"]) - gain(errors(i, i.c, f))) < 1e-8
            cs = histories(i, files, p)
            # Candidates are determined solely by data through the issue file.
            donor = max((d for d in donors if i.t-d[0] >= timedelta(days=1)),
                        key=lambda d: (d[0], -d[1]), default=None)
            if cs["old"] is not None:
                donors.append((i.t, i.b.num, i.a.log - cs["old"]))
            files_by_set["issued"].add((name, i.t))
            if f:
                files_by_set["future"].add((name, i.t))
            if p and f:
                files_by_set["both"].add((name, i.t))
            row = dict(view=name, date=str(i.t.date()), week=i.week, B=i.b.line, A=i.a.line,
                       past=left, future=right, before=p.line if p else "", after=f.line if f else "",
                       old_history=int(cs["old"] is not None))
            if p and f:
                row["similar"] = int(abs((i.t-stamp[p.line])-(stamp[f.line]-i.t)) <= timedelta(seconds=60))
                row["cross_week"] = int(any(stamp[x.line].isocalendar()[:2] !=
                                            i.t.isocalendar()[:2] for x in (p, f)))
            for method, c in cs.items():
                if c is None:
                    continue
                for side, x in [("past", p), ("future", f)]:
                    if x:
                        h, q = errors(i, c, x)
                        row[method+"_"+side+"_H"] = h
                        row[method+"_"+side+"_Q"] = q
                        if method == "old" and donor:
                            row["decoy_"+side+"_H"] = h
                            row["decoy_"+side+"_Q"] = errors(i, c, x, donor[2])[1]
            if p and f and cs["row"] is not None:
                row["bound"] = 80 * abs(i.c-cs["row"])
            records.append(row)
    assert not parent
    print("Index files", {k: len(v) for k, v in files_by_set.items()})
    print("Eligibility", dict(sorted(flow.items())))
    for k in sorted(status):
        print(*k, dict(sorted(status[k].items())))
    return records


def gains(rows, method, side):
    prefix = method + "_" + side
    return np.array([r[prefix+"_H"] - r[prefix+"_Q"] for r in rows])


def gap(rows, method):
    return gains(rows, method, "past") - gains(rows, method, "future")


def show(rows, methods, sides=("past", "future")):
    if not rows:
        print("No support")
        return
    for m in methods:
        for s in sides:
            g = gains(rows, m, s)
            h = np.mean([r[m+"_"+s+"_H"] for r in rows])
            wins, losses = sum(g > 1e-10), sum(g < -1e-10)
            print(f"{m:7} {s:6} {len(rows):3} H {h:.6f} Q {h-g.mean():.6f} "
                  f"gain {g.mean():+.6f} W/T/L {wins}/{len(g)-wins-losses}/{losses}")
        if len(sides) == 2:
            print(f"  D {gap(rows,m).mean():+.6f}")


def uncertainty(rows):
    original, corrected = gap(rows, "parent"), gap(rows, "row")
    change = original-corrected
    bounds = np.array([r["bound"] for r in rows])
    assert np.all(abs(change) <= bounds+1e-10)
    print(f"Mean reduction {change.mean():+.6f}, bound {bounds.mean():.6f}")
    print("Mean D at most half after exclusion:", bool(corrected.mean() <= original.mean()/2))
    print("Week crossings", sum(r["cross_week"] for r in rows))
    labels = np.array([r["week"] for r in rows])
    columns = np.column_stack((corrected, change, gains(rows, "row", "past"),
                               gains(rows, "row", "future"), np.ones(len(rows))))
    mat = np.array([columns[labels == w].sum(axis=0) for w in sorted(set(labels))])
    k = len(mat)
    draws = mat[np.random.default_rng(2930).integers(k, size=(10000, k))].sum(axis=1)
    print("Weeks", k, "95% intervals for D, reduction, past and future gains")
    print(np.percentile(draws[:, :-1]/draws[:, -1:], [2.5, 97.5], axis=0).T)
    for field in ("date", "view"):
        labels = np.array([r[field] for r in rows])
        print(field, "n original_D corrected_D without_original without_corrected cut_at_least_half")
        for label in sorted(set(labels)):
            sel = labels == label
            a, b = original[~sel].mean(), corrected[~sel].mean()
            print(label, sel.sum(), f"{original[sel].mean():+.6f} {corrected[sel].mean():+.6f}",
                  f"{a:+.6f} {b:+.6f}", bool(b <= a/2))


def main():
    rows = review()
    forward = [r for r in rows if r["future"] == "unique"]
    both = [r for r in forward if r["past"] == "unique"]
    assert (len(rows), len(forward), len(both)) == (386,165,93)
    for side, ref in [("past", .656), ("future", -.355)]:
        assert abs(gains(both, "parent", side).mean()-ref) <= .0005
    print("Two-sided dates", len({r["date"] for r in both}))
    print("Old history unavailable among issues", sum(not r["old_history"] for r in rows))
    for method in ("row", "file", "old"):
        sub = [r for r in both if method+"_future_Q" in r]
        print(method, "unsupported", len(both)-len(sub))
        show(sub, ["parent", method])
        if method == "row" and sub:
            uncertainty(sub)
    print("Similar lags, old history", sum(r["similar"] for r in both), "before abstention")
    show([r for r in both if r["similar"] and r["old_history"]], ["parent","old"])
    print("Forward with old history")
    show([r for r in forward if r["old_history"]], ["parent","old"], ("future",))
    print("Displaced cue with old history")
    for cases, sides in [(forward, ("future",)), (both, ("past", "future"))]:
        show([r for r in cases if "decoy_future_Q" in r], ["old", "decoy"], sides)
    if len(sys.argv) == 2:
        with open(sys.argv[1], "w", newline="") as f:
            keys = list(dict.fromkeys(k for r in rows for k in r))
            writer = csv.DictWriter(f, keys, lineterminator="\n")
            writer.writeheader()
            for r in rows:
                writer.writerow({k: round(v, 9) if isinstance(v, float) else v for k,v in r.items()})


if __name__ == "__main__":
    main()
