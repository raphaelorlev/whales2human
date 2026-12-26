"""T-1274 control audit. Run with Python -I and the path to S429C clall.txt."""
from bisect import bisect_left, bisect_right
from itertools import permutations
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import partner_silence as old

EXPOSED = {"sw05_199", "sw17_182", "sw17_186", "sw19_241"}


def recount(a, b, u):
    """Independent scalar check from the two lists, no shared-start or bout arrays."""
    full = prefix = False
    for i in range(bisect_right(a, u - 780), min(bisect_right(a, u), len(a) - 4)):
        center = bisect_left(b, a[i])
        for j in range(max(0, center - 6), min(len(b) - 4, center + 7)):
            if abs(a[i] - b[j]) >= 1.5:
                continue
            if all(abs((a[i+k+1] - a[i+k]) - (b[j+k+1] - b[j+k])) < .003
                   for k in range(4)):
                full = True
                if max(a[i+4], b[j+4]) <= u:
                    prefix = True
                    break
        if prefix:
            break
    k = bisect_right(b, u) - 1
    assert 0 <= u - b[k] <= 60 and b[-1] >= u + 780
    while b[k+1] - b[k] < 180 and b[k] <= u + 600:
        k += 1
    return full, prefix, b[k] <= u, b[k] <= u + 600


def inspect_date(tags, rows):
    """Check every cue and control, including those later removed."""
    times = {s: v[0] for s, v in tags.items()}
    lists = {s: t.tolist() for s, t in times.items()}
    ends = {s: old.bouts(t)[1] for s, t in times.items()}
    hits = {(a, b): old.shared(times[a], times[b]) for a, b in permutations(tags, 2)}
    for r in rows:
        a, b = r["a"], r["b"]
        x, y = times[a], times[b]
        starts = hits[a, b]
        flags = []
        for u, outcome in [(r["t"], r["y"]), *r["moments"]]:
            shared = bool(((starts > u - 780) & (starts <= u)).any())
            prefix = False
            if shared:
                # Keep the full B prefix for the original nearest-index rule.
                left = x.searchsorted(u - 780, "right")
                xa = x[left:x.searchsorted(u, "right")]
                yb = y[:y.searchsorted(u, "right")]
                prefix = bool(old.shared(xa, yb).size)
            recent = y[y.searchsorted(u, "right") - 1]
            end = ends[b][ends[b].searchsorted(recent)]
            assert (shared, prefix, end <= u, outcome) == recount(lists[a], lists[b], float(u))
            flags.append((shared, prefix, int(end <= u)))
        assert not flags[0][0]
        r["already"] = flags[0][2]
        r["flags"] = flags[1:]


def select(groups, screen, original=False):
    """Build original, common-support or screened sets, with matching histories."""
    out = {}
    for d, rows in groups.items():
        keep = []
        for r in rows:
            all_ids = range(len(r["moments"]))
            ids = [i for i in all_ids if not r["flags"][i][screen]]
            if len(ids) >= 2:
                if original:
                    ids = all_ids
                keep.append(dict(r, **{k: [r[k][i] for i in ids]
                                      for k in ("moments", "mhist", "flags")}))
        if len(keep) >= 3:
            out[d] = keep
    return out


def describe(groups):
    if not groups:
        print("unsupported")
        return
    rows = [r for rs in groups.values() for r in rs]
    v = old.by_date(groups)
    early = [mean(r["already"] - mean(f[2] for f in r["flags"]) for r in rs)
             for rs in groups.values()]
    expected = sum(mean(y for _, y in r["moments"]) for r in rows)
    past = sum(mean(f[2] for f in r["flags"]) for r in rows)
    print(f'{len(v)} dates {sum(r["y"] for r in rows):.0f}/{len(rows)} vs {expected:.5f}'
          f' excess {mean(v.values()):+.6f} flip {old.flip(v.values()):.6f}'
          f' already {sum(r["already"] for r in rows)} vs {past:.5f}'
          f' excess {mean(early):+.6f} future {mean(v.values())-mean(early):+.6f}')


def compare(before, after):
    if len(after) < 2:
        print("inconclusive")
        return
    a, b = old.by_date(before), old.by_date(after)
    print("omitted original screened change half-original minus screened")
    for omit in [None, *a]:
        x, y = (mean(val for d, val in scores.items() if d != omit) for scores in (a, b))
        print(omit or "none", f"{x:+.6f} {y:+.6f} {y-x:+.6f} {x/2-y:+.6f}")


def detail(moments):
    return f'{int(sum(y for _, y in moments))}/{len(moments)}'


def future_targets(panel):
    out = {}
    for d, rows in panel.items():
        out[d] = []
        for r in rows:
            matches = [(u, y - f[2]) for (u, y), f in zip(r["moments"], r["flags"])]
            out[d].append(dict(r, y=r["y"] - r["already"], moments=matches))
    return out


def main(path):
    data = old.read(path)
    groups = {d: old.cases(t) for d, t in data.items()}
    base = {d: rows for d, rows in groups.items() if len(rows) >= 3}
    flat = [r for rows in base.values() for r in rows]
    assert (len(flat), sum(r["y"] for r in flat)) == (110, 42)
    assert round(sum(mean(y for _, y in r["moments"]) for r in flat), 2) == 40.42
    assert round(mean(old.by_date(base).values()), 3) == .038

    print("date tags A-cues uncovered stale young B-eligible shared-veto <2 original controls veto escaped >=2 >=3-date")
    for d, tags in data.items():
        rows = groups[d]
        inspect_date(tags, rows)
        cues = eligible = veto = 0
        uncovered = stale = young = 0
        for a, b in permutations(tags, 2):
            sa, ea = old.bouts(tags[a][0])
            sb, eb = old.bouts(tags[b][0])
            shared = old.shared(tags[a][0], tags[b][0])
            for s, e in zip(sa[:-1], ea[:-1]):
                if e - s < 600:
                    continue
                cues += 1
                t = e + 180
                now = old.state(tags[b], sb, eb, t)
                x = tags[b][0]
                if t < x[0] or t + 780 > x[-1]:
                    uncovered += 1
                elif now is None:
                    stale += 1
                elif now[1] < 120:
                    young += 1
                else:
                    eligible += 1
                    veto += int(((shared > t - 780) & (shared <= t)).any())
        flags = [f for r in rows for f in r["flags"]]
        n = sum(sum(not f[0] for f in r["flags"]) >= 2 for r in rows)
        print(d, len(tags), cues, uncovered, stale, young, eligible, veto, eligible-veto-len(rows), len(rows),
              len(flags), sum(f[0] for f in flags), sum(f[0] and not f[1] for f in flags),
              n, n if n >= 3 else 0)

    common = select(groups, 0, original=True)
    screened = select(groups, 0)
    for label, panel in [("original", base), ("common", common),
                         ("screened", screened), ("prefix", select(groups, 1))]:
        print(label)
        describe(panel)
        print("excluding exposure dates")
        describe({d: rs for d, rs in panel.items() if d not in EXPOSED})
    print("date original common screened (equal-cue excess within date)")
    for d in screened:
        print(d, *(f"{old.by_date({d: panel[d]})[d]:+.6f}" for panel in (base, common, screened)))
    compare(common, screened)
    for label, panel in [("original", base), ("screened", screened),
                         ("future original", future_targets(base)),
                         ("future screened", future_targets(screened))]:
        if len(panel) >= 2:
            err = old.forecast(panel)
            print(label, "Brier errors, own then with cue, mean gain excluding this test date")
            for d, (x, y) in err.items():
                gain = mean(a-b for day, (a, b) in err.items() if day != d)
                print(d, f"{x:.6f} {y:.6f} {gain:+.6f}")
            print("equal dates", *(f"{x:.6f}" for x in np.mean(list(err.values()), axis=0)),
                  "improved", sum(int(x > y) for x, y in err.values()))

    print("already ended: date A>B index seconds before decision (A offset -1, nominal, +1)")
    for d, rows in base.items():
        for i, r in enumerate(rows, 1):
            if r["already"]:
                t = r["t"]
                b = data[d][r["b"]][0]
                k = bisect_right(b, t) - 1
                assert b[k+1] - b[k] >= 180
                if d == "sw17_186":
                    assert (r["a"], r["b"], round(t)) == ("b", "a", 48619)
                print(d, r["a"] + ">" + r["b"], i,
                      *(f"{t - b[k] + delta:.3f}" for delta in (-1, 0, 1)))

    print("date A>B cue-index ended already original screened (endings/controls before floors)")
    for d, rows in groups.items():
        for i, r in enumerate(rows, 1):
            clean = [m for m, f in zip(r["moments"], r["flags"]) if not f[0]]
            print(d, r["a"] + ">" + r["b"], i, int(r["y"]), r["already"],
                  detail(r["moments"]), detail(clean))


if __name__ == "__main__":
    main(sys.argv[1])
