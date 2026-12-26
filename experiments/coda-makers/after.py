#!/usr/bin/env python3
"""Checks that came after the score. They have no vote. 1 and 2 answer comments of @lemonleks and take all rows, 3 and 4 came with the correction and take the corrected test,
5 and 6 come from the review by @crimeacs.

  after.py             reads results/sets.csv and the whales of experiments/whale-minutes, writes results/after.txt. Needs numpy and scipy

1. Do clear rows have the spacing of a sperm whale that hunts there? A row fits if a whale followed at its recorder within two hours (60 clicks, measured spacing) has a
   spacing at most 0.2 ms from its own. By chance: the same rows against the whales near the rows of other encounters of the group.
2. The share of clear rows over that of the hunting sets in the same recordings, with an interval from resampled encounters.
3. How near to the limit does the test at Blake Escarpment end? All ways to draw its encounters again, not a random part of them.
4. Rows with a sperm whale near at Blake Escarpment against rows with none near: how often is the difference as large if encounters are shuffled between the two?
5. The corrected test at Blake Escarpment if each encounter counts the same, whatever number of rows it holds, again with all ways to draw the encounters.
6. The list blake.csv: how many of its clear rows could be false? Of the rows of other animals a share f looks clear. If no unclear row were a sperm whale's, the false
   ones would be f / (1 - f) times the unclear rows. That is an upper end. f comes from days with dolphins or pilot whales alone (plan.md) and from the rows with no sperm whale near.
7. The list blake.csv: whose listeners have been looked at already? The development run of #3090 took every row of BLE2018-384 up to 60 degrees high, at the real times."""
import argparse, csv, datetime as dt, gzip, itertools, math, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import makers as M

NEAR, FITS = 2 * 3600, 0.2


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args(); out = []; say = lambda x: (print(x), out.append(x))
    when = lambda s: dt.datetime.strptime(s, "%Y%m%dT%H%M%SZ").timestamp(); test = [r for r in M.read(HERE / "results/sets.csv") if r["split"] == "test"]; whales = {}
    for name in {r["recorder"] for r in test}: whales[name] = [(when(r["recording"]), float(r["pulses"])) for r in csv.DictReader(gzip.open(HERE.parent / f"whale-minutes/whales/{name}.csv.gz", "rt")) if int(r["clicks"]) >= 60 and r["pulses"]]
    say("1. Rows with the spacing of a sperm whale that hunts there within two hours")
    for g in ("blake", "near"):
        rows = [r for r in test if M.TESTED[r["group"]] == g and r["kind"] == "run"]; e = M.encounters(rows); size = [np.array([p for t, p in whales[r["recorder"]] if abs(t - when(r["recording"])) <= NEAR]) for r in rows]; ms = np.array([float(r["spacing"]) for r in rows])
        fit = lambda i, j: (abs(size[j] - ms[i]) <= FITS).any()
        for name, k in (("clear", [i for i, r in enumerate(rows) if r["clear"] == "1"]), ("not clear", [i for i, r in enumerate(rows) if r["clear"] != "1"])):
            own = np.mean([fit(i, i) for i in k]); by = np.mean([np.mean([fit(i, j) for j in range(len(rows)) if e[j] != e[i]]) for i in k]); say(f"  {M.NAMES[g] + ', ' + name:54s} {sum(fit(i, i) for i in k):3d} of {len(k):3d} = {own:4.0%}, against whales of other encounters {by:4.0%}; under 2.6 ms {np.mean(ms[k] < 2.6):4.0%}")
    say("2. Share of clear rows over that of the hunting sets in the same recordings"); rng = np.random.default_rng(0)
    for g in ("blake", "near"):
        rows = [r for r in test if M.TESTED[r["group"]] == g and r["kind"] in ("run", "hunting")]; e = M.encounters(rows); ok = np.array([int(r["clear"]) for r in rows]); run = np.array([r["kind"] == "run" for r in rows]); n = e.max() + 1; c = [np.bincount(e, w, n) for w in (ok * run, run, ok * ~run, ~run)]
        i = rng.integers(0, n, (M.TIMES, n)); a, b, x, y = (v[i].sum(1) for v in c)
        with np.errstate(divide="ignore", invalid="ignore"): q = (a / b) / (x / y)
        say(f"  {M.NAMES[g]:40s} {c[0].sum() / c[1].sum():.0%} over {c[2].sum() / c[3].sum():.0%} = {(c[0].sum() / c[1].sum()) / (c[2].sum() / c[3].sum()):.1f} times ({np.nanpercentile(q, 2.5):.1f} to {np.nanpercentile(q, 97.5):.1f})")
    new = [r for r in M.fresh(M.read(HERE / "results/sets.csv")) if r["kind"] == "run"]; a, b = ([r for r in new if M.TESTED[r["group"]] == g] for g in ("blake", "far"))
    count = lambda rows, e, n: (np.bincount(e, [int(r["clear"]) for r in rows], n), np.bincount(e, minlength=n))
    e = M.encounters(a); n = e.max() + 1; k, v = count(a, e, n); draws = np.array([np.bincount(d, minlength=n) for d in itertools.combinations_with_replacement(range(n), n)]); p = np.array([math.factorial(n) / math.prod(map(math.factorial, d)) for d in draws.tolist()]) / float(n) ** n
    say("3. The corrected test at Blake Escarpment, drawn again in every way"); say(f"  {n} encounters, {len(draws)} ways: {p[draws @ k / (draws @ v) <= M.LIMIT].sum():.1%} lie at or below {M.LIMIT:.0%}, the test asks for less than 2.5%")
    e = M.encounters(a + b); n = e.max() + 1; k, v = count(a + b, e, n); near = np.zeros(n, bool); near[e[:len(a)]] = True; gap = lambda m: k[m].sum() / v[m].sum() - k[~m].sum() / v[~m].sum(); times = 100000; more = sum(gap(rng.permutation(near)) >= gap(near) - 1e-9 for _ in range(times))
    say("4. The two groups of the corrected test against each other"); say(f"  {near.sum()} encounters against {(~near).sum()}: {gap(near) * 100:.0f} points more clear rows, as much or more in {more / times:.2%} of shuffles")
    e = M.encounters(a); n = e.max() + 1; k, v = count(a, e, n); s = draws @ (k / v) / n; o = np.argsort(s); low, high = (s[o][np.searchsorted(np.cumsum(p[o]), q)] for q in (.025, .975))
    say("5. The corrected test at Blake Escarpment, each encounter alike"); say(f"  {(k / v).mean():.0%} ({low:.0%} to {high:.0%}), {(k > 0).sum()} of {n} encounters have a clear row; {p[s <= M.LIMIT].sum():.1%} of the ways lie at or below {M.LIMIT:.0%}")
    rows = M.read(HERE / "results/blake.csv"); own = [r for r in rows if r["shown_by"] == "own pulses"]; rest = len(rows) - len(own); far = [int(r["clear"]) for r in b]
    say(f"6. The list blake.csv: {len(own)} of {len(rows)} rows have clear pulses, {sum(float(r['hours']) > 2 for r in own)} of them with no sperm whale followed within 2 hours")
    for name, x, y in (("dolphins or pilot whales alone", 11, 66), ("no sperm whale near", sum(far), len(far))): say(f"  {name + ':':32s} {x} of {y} = {x / y:.0%} look clear, so at most {rest * x / (y - x):.1f} of the {len(own)} are false")
    seen = [r for r in rows if r["recorder"] == "BLE2018-384" and float(r["height"]) <= 60]; shown = [r for r in rows if r["shown_by"]]
    say(f"7. Listeners looked at in the development run of #3090: {len(seen)} rows of the list, {sum(bool(r['shown_by']) for r in seen)} of the {len(shown)} that are probably a sperm whale's")
    (HERE / "results/after.txt").write_text("\n".join(out) + "\n")


if __name__ == "__main__": main()
