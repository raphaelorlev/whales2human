"""Compare every row with a separate integer reader and direct clamped contrasts."""
import csv
import hashlib
import subprocess
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "forward-pace"
assert hashlib.sha256((PARENT / "audit.py").read_bytes()).hexdigest() == (
    "fca60ccf08d0309943bb4610ef7b6d4d404d3739a0042ea93128da342b685b40")
sys.path.insert(0, str(PARENT))
import audit


def compare(target, pred):
    assert abs(float(target)-pred) < 1e-8, (target, pred)


def clamped_difference(h, q, before, after):
    low, high = sorted([h, q])
    left = min(high, max(low, before))
    right = min(high, max(low, after))
    return (200 if q > h else -200) * (left-right)


def check(rows):
    results = defaultdict(list)
    for view, data in audit.independently_read():
        donors = []
        for b, a, c in audit.forecast(data):
            r = rows.pop((view, b.line))
            assert (int(r["A"]), r["date"]) == (a.line, b.date)
            assert date.fromisoformat(b.date).strftime("%G-%V") == (
                date.fromisoformat(r["week"]).strftime("%G-%V"))
            left, p = audit.find(data, b.t, b.x, -1)
            right, f = audit.find(data, b.t, b.x, 1)
            assert (left, right) == (r["past"], r["future"])
            assert r["before"] == (str(p.line) if p else "")
            assert r["after"] == (str(f.line) if f else "")
            history = [w for w in data if b.t-648000 < w.t < b.t-600]
            alternatives = {"parent": (c, a.p)}
            if p:
                without = (c*len(history)-p.p)/(len(history)-1)
                alternatives["row"] = without, a.p
                alternatives["file"] = mean(w.p for w in history if w.t != p.t), a.p
            old = [w.p for w in history if w.t < b.t-5400]
            assert bool(old) == bool(int(r["old_history"]))
            if old:
                ref = mean(old)
                alternatives["old"] = ref, a.p
                prior = [d for d in donors if d[0] <= b.t-86400]
                if prior:
                    alternatives["decoy"] = ref, ref+min(prior, key=lambda d: (-d[0], d[1]))[2]
                donors.append((b.t, b.number, a.p-ref))
            if p and f:
                assert int(r["similar"]) == (abs(2*b.t-p.t-f.t) <= 60)
            expected = set()
            for method, (base, other) in alternatives.items():
                h, q = (7*b.p+3*base)/10, (7*b.p+base+2*other)/10
                for side, target in [("past", p), ("future", f)]:
                    if target:
                        for label, prediction in [("H", h), ("Q", q)]:
                            key = "_".join((method, side, label))
                            compare(r[key], 100*abs(target.p-prediction))
                            expected.add(key)
                if p and f:
                    d = clamped_difference(h, q, p.p, f.p)
                    def gain(side):
                        k = method+"_"+side
                        return float(r[k+"_H"])-float(r[k+"_Q"])
                    compare(d, gain("past")-gain("future"))
                    results[method].append((d, view, b.line, r["week"]))
                    if method == "old" and int(r["similar"]):
                        results["similar"].append(results[method][-1])
            assert expected == {k for k in r if k.endswith(("_H","_Q")) and r[k]}
    assert not rows and len(results["row"]) == 93
    print("All 386 decisions, match statuses, locators and absolute errors agree.")
    for method, values in results.items():
        diffs = [v[0] for v in values]
        print(method, len(values), "D", round(mean(diffs), 6))
        if method in ("row", "similar"):
            pos, neg = sum(d > 1e-10 for d in diffs), sum(d < -1e-10 for d in diffs)
            print("backward/tie/forward", pos, len(diffs)-pos-neg, neg)
            print("extremes (D, view, B, week)", min(values), max(values))
            omit = [mean(d for d, _, _, week in values if week != w)
                    for w in {v[3] for v in values}]
            print("omit week range", min(omit), max(omit))


if __name__ == "__main__":
    with TemporaryDirectory() as td:
        path = Path(td) / "cases.csv"
        subprocess.run([sys.executable, "-IB", str(HERE/"score.py"), str(path)],
                       check=True, stdout=subprocess.DEVNULL)
        with path.open() as source:
            records = list(csv.DictReader(source))
        assert len(records) == 386
        check({(r["view"], int(r["B"])): r for r in records})
