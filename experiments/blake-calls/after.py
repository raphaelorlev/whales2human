"""What T-3213 reports without a vote, and what was looked at after the score.

  python3 after.py DominicaCodas.csv pacific_coda_data.csv KNOWN.csv [OTHERS.csv]

KNOWN is experiments/coda-listeners/blake-codas.csv of T-3099. OTHERS: every call with clear pulses that does not end late, one by one.
test.csv holds every row of the test part, open.csv those of the open part, company.csv those of the test part if fainter clicks from there may stand beside a row."""

import collections
import csv
import pathlib
import sys

import calls
import numpy as np

HERE = pathlib.Path(__file__).parent
HUNT = 0.35  # s, mean gap: longer ones are mostly pieces of hunting


def rows(name):
    with open(HERE / name) as f:
        return [(r, np.diff(np.array(r["times"].split(), float))) for r in csv.DictReader(f)]


def pacific(path):
    """The seven clans: (day, gaps)"""
    out = collections.defaultdict(list)
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            n = int(r["nclicks"])
            g = np.array([float(r[f"ICI{i}"] or 0) for i in range(1, n)]) if 5 <= n <= 31 else np.zeros(1)
            if r["clan_name"] not in ("", "#N/A") and (g > 0).all():
                out[r["clan_name"]].append((r["loc"] + r["date"], g))
    return out


def three_oceans(some):
    """As in T-1762: calls of 5 to 8 clicks, days equal inside a length, lengths by their number of calls. Times chance"""
    total = weight = 0
    words = []
    for n in (5, 6, 7, 8):
        days = collections.defaultdict(list)
        for day, g in some:
            if len(g) == n - 1:
                days[day].append(calls.late(g))
        if days:
            k, share = sum(map(len, days.values())), np.mean([np.mean(v) for v in days.values()])
            total, weight = total + share * (n - 1) * k, weight + k
            words.append(f"{n} clicks {100 * share:.0f}% ({k}, {len(days)} days)")
    return f"{total / weight:.2f} times chance: " + ", ".join(words)


def again(known, some):
    """Which rows of the older list lie in the test part, and which calls here are the same? The older list has every row that the rules of #3090 and T-1524 find, with pulses or without"""
    with open(known) as f:
        old = [r for r in csv.DictReader(f) if r["recording"] >= "20190101" and not (r["recorder"] == calls.TWIN[0] and r["recording"] >= calls.TWIN[1])]
    by = collections.defaultdict(list)
    for r, _ in some:
        t = r["times"].split()
        by[r["recorder"], r["recording"]].append((float(t[0]), float(t[-1]), float(r["bearing"]), r))
    same = lambda k: [
        v[3]
        for v in by[k["recorder"], k["recording"]]
        if v[0] < float(k["times"].split()[-1]) and v[1] > float(k["times"].split()[0]) and abs((float(k["bearing"]) - v[2] + 180) % 360 - 180) < 10
    ]
    hit = [(k["shown_by"], same(k)) for k in old]
    return sum(bool(s) for s, _ in hit), sum(bool(s and h) for s, h in hit), {id(r) for _, h in hit for r in h}


def repaired(g):
    """If one gap before the last hid a lost click, being 1.6 to 2.4 times the median of the others: would the call then end late?"""
    for i in range(len(g) - 1):
        if 1.6 <= g[i] / np.median(np.delete(g, i)) <= 2.4 and calls.late(np.r_[g[:i], g[i] / 2, g[i] / 2, g[i + 1 :]]):
            return True
    return False


def main(dominica, ocean, known, others=None):
    test, first, company = rows("test.csv"), rows("open.csv"), rows("company.csv")
    clear = [(r, g) for r, g in test if r["clear"] == "1"]
    unclear = [(r, g) for r, g in test if r["clear"] != "1"]
    share = lambda some, f: f"{100 * np.mean([f(g) for _, g in some]):.0f}%"
    line = lambda name, some: print(
        f"  {name:58s}{len(some):5d}   last {share(some, calls.late):>4s}   first {share(some, calls.early):>4s}   by chance {share(some, lambda g: 1 / len(g)):>4s}"
    )

    print("THE CALLS, test part, clear pulses")
    q = lambda v, d=0: ", ".join(f"{x:.{d}f}" for x in np.quantile(v, (0.05, 0.25, 0.5, 0.75, 0.95)))
    print(
        "  5, 25, 50, 75 and 95% of the calls stay below: clicks "
        + q([len(g) + 1 for _, g in clear])
        + " | length in s "
        + q([g.sum() for _, g in clear], 2)
        + " | mean gap in ms "
        + q([1000 * g.mean() for _, g in clear])
    )
    end = [g[-1] / np.median(g[:-1]) for _, g in clear if calls.late(g)]
    print(f"  in the {len(end)} that end late the last gap is so many times the median of the others: {q(end, 2)}")

    print("\nWHERE IS THE LONGEST GAP? Calls with clear pulses and a mean gap of up to 350 ms, against the same number at every place")
    quick = [(r, g) for r, g in clear if g.mean() <= HUNT]
    back, even = collections.Counter(len(g) - 1 - int(g.argmax()) for _, g in quick), collections.Counter()
    for _, g in quick:
        for k in range(len(g)):
            even[k] += 1 / len(g)
    for k in range(8):
        print(f"  {'the last' if not k else f'{k} before it':14s}{back[k]:4d}   by chance {even[k]:5.1f}")
    print(f"  {'earlier':14s}{sum(v for k, v in back.items() if k >= 8):4d}   by chance {sum(v for k, v in even.items() if k >= 8):5.1f}")

    print("\nIS IT THE SAME IN OTHER ROWS? All rows together, each the same weight")
    for lo, hi, name in (
        (0, 0.06, "below 60 ms"),
        (0.06, 0.25, "60 to 250 ms"),
        (0.25, HUNT, "250 to 350 ms"),
        (HUNT, 0.5, "350 to 500 ms, mostly pieces of hunting"),
    ):
        line(f"clear pulses, mean gap {name}", [(r, g) for r, g in clear if lo <= g.mean() < hi])
        line(f"no clear pulses, mean gap {name}", [(r, g) for r, g in unclear if lo <= g.mean() < hi])

    print("\nTHE PREDICTION OF T-1762 for a sea that it did not use: at least 1.5 times chance")
    day = lambda some: [(r["recording"][:8], g) for r, g in some]
    print("  test part, clear pulses                  " + three_oceans(day(clear)))
    print("  of these, mean gap up to 350 ms          " + three_oceans(day(quick)))
    print("  with the open part                       " + three_oceans(day(clear) + day([v for v in first if v[0]["clear"] == "1"])))
    print("  rows without clear pulses                " + three_oceans(day(unclear)))
    for name, some in sorted(calls.dominica(dominica).items()):
        print(f"  Dominica, clan {name:26s}" + three_oceans(some))

    print("\nWHAT WAS KNOWN BEFORE. The older list has the rows with a slow end that #3090 and T-1524 find")
    for name, some in (("test.csv", test), ("company.csv", company)):
        n, k, seen = again(known, some)
        new = [(r, g) for r, g in some if r["clear"] == "1" and id(r) not in seen]
        print(
            f"  {name}: of {n} codas of the test part with the pulses of a sperm whale {k} are found here. Calls with clear pulses that are not on the older list: {len(new)}, of these end late {share(new, calls.late)}, first gap longest {share(new, calls.early)}, by chance {share(new, lambda g: 1 / len(g))}"
        )

    print("\nLOST CLICKS, calls with clear pulses")
    double = [(r, g) for r, g in clear if not 1.6 <= g[-1] / np.median(g[:-1]) <= 2.4]
    line("without those whose last gap is 1.6 to 2.4 times the median", double)
    rest = [g for _, g in clear if not calls.late(g)]
    print(f"  {len(rest)} calls do not end late. {sum(map(repaired, rest))} of them would, if one gap of 1.6 to 2.4 times the median hid a lost click")

    print("\nA STRAY CLICK AFTER THE CALL? A check by @crimeacs in the review of #3213, the 197 scored calls, every encounter the same")
    every = calls.encounters([r for r, _ in test])
    size = collections.Counter(k for k, _, c in every if c)
    scored = [(k, g) for k, g, c in every if c and size[k] >= calls.FEW]
    for words, cut, f in (
        ("last click taken off, last gap longest", lambda g: g[:-1], calls.late),
        ("first click taken off, first gap longest", lambda g: g[1:], calls.early),
    ):
        some = [(k, cut(g)) for k, g in scored]
        less = calls.interval(calls.by_unit(some, lambda g, f=f: f(g) - 1 / len(g)))
        print(
            f"  {words:42s}{calls.say(calls.interval(calls.by_unit(some, f)))}, by chance {100 * calls.by_unit(some, lambda g: 1 / len(g)).mean():.0f}%, {calls.points(less)}"
        )
    slow = [(k, g) for k, g in scored if calls.late(g)]
    print(
        f"  in the {len(slow)} that end late the gap before the last is longer than the median of those before it in {calls.say(calls.interval(calls.by_unit(slow, lambda g: g[-2] > np.median(g[:-2]))))}, typically {np.median([g[-2] / np.median(g[:-2]) for _, g in slow]):.1f} times as long, the last gap {np.median([g[-1] / np.median(g[:-1]) for _, g in slow]):.1f} times"
    )

    print("\nTHE TWO CALLS OF DOMINICA in all rows of the test part, clear pulses or not")
    for name, f in (("1+1+3", calls.two_three), ("the even five", calls.even_five)):
        some = [(r["clear"], g) for r, g in test if f(g)]
        print(
            f"  {name}: {len(some)} of {len(test)} rows, {sum(c == '1' for c, _ in some)} with clear pulses. Mean gaps of these in ms: "
            + " ".join(f"{1000 * v:.0f}" for v in sorted(g.mean() for c, g in some if c == "1"))
            + " | of the others: "
            + " ".join(f"{1000 * v:.0f}" for v in sorted(g.mean() for c, g in some if c != "1"))
        )

    print("\nSEVEN CLANS OF THE PACIFIC by the same measures, calls of five clicks and more, every day counts the same")
    for name, some in sorted(pacific(ocean).items()):
        by = lambda f, some=some: calls.interval(calls.by_unit(some, f))
        print(
            f"  {name:5s}{len(some):6d} calls, {len({d for d, _ in some}):3d} days: last gap longest {calls.say(by(calls.late))}, first {calls.say(by(calls.early))}, by chance {100 * by(lambda g: 1 / len(g))[0]:.0f}%, 1+1+3 {calls.say(by(calls.two_three))}, even five {calls.say(by(calls.even_five))}"
        )

    if others:
        with open(others, "w") as f:
            f.write("recorder,recording,second,bearing,height,loud,spacing,longest_gap,gaps_ms\n")
            for r, g in clear:
                if not calls.late(g):
                    f.write(
                        ",".join(
                            (
                                r["recorder"],
                                r["recording"],
                                r["second"],
                                r["bearing"],
                                r["height"],
                                r["loud"],
                                r["spacing"],
                                str(int(g.argmax()) + 1),
                                " ".join(f"{1000 * v:.0f}" for v in g),
                            )
                        )
                        + "\n"
                    )


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) in (4, 5) else sys.exit(__doc__)
