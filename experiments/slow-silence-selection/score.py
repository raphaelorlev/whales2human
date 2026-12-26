"""Reapply the listener count gate to the shift trials of #2773."""
import csv
import hashlib
import zlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "slow-listeners"
TRIALS = 1000


@dataclass
class Case:
    name: str
    onset: float
    row: int
    counts: np.ndarray
    seconds: int

    @property
    def day(self):
        return date.fromisoformat(self.name.split(".")[1][:8])

    @property
    def week(self):
        return (self.day - date(1970, 1, 1)).days // 7

    @property
    def k(self):
        return round(self.onset / 5)


def inputs():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, file = line.split()
        if hashlib.sha256((DATA / file).read_bytes()).hexdigest() != digest:
            raise ValueError(file)


def cohort():
    seen, cases = set(), []
    for season in ("2022", "2024"):
        def read(table):
            with (DATA / f"{season}-{table}.csv").open() as f:
                yield from csv.DictReader(f)

        seconds, bouts, rows = {}, defaultdict(list), defaultdict(list)
        for r in read("recordings"):
            name = r["recording"]
            assert name not in seen
            seen.add(name)
            seconds[name] = int(r["seconds"])
        for r in read("bouts"):
            assert r["recording"] in seconds
            bouts[r["recording"]].append(float(r["begin"]))
        for j, r in enumerate(read("listeners")):
            name = r["recording"]
            assert name in seconds
            if r["who"] == "listener":
                rows[name].append((j, np.array([int(c, 36) for c in r["clicks_in_5s"]])))
        local, tally = [], Counter()
        for name, times in sorted(bouts.items()):
            last = -1e9
            for t in sorted(times):
                gap, last = t - last, t
                if gap < 90:
                    tally["spacing"] += 1
                elif not 60 <= t <= seconds[name] - 60:
                    tally["edge"] += 1
                else:
                    tally["exact90"] += int(gap == 90)
                    tally["with rows" if rows[name] else "empty"] += 1
                    for j, counts in rows[name]:
                        case = Case(name, t, j, counts, seconds[name])
                        assert 12 <= case.k <= len(counts) - 12 and counts.sum() >= 30
                        local.append(case)
        print(season, len(seconds), "files,", len(bouts), "with bouts,", dict(tally))
        describe(local)
        cases.extend(local)
    return cases


def describe(cases):
    print(len(cases), "cases,", len({(c.name, c.row) for c in cases}), "rows,",
          len({c.name for c in cases}), "files,", len({c.day for c in cases}), "days,",
          len({c.week for c in cases}), "weeks")
    a, b, lost = [], [], []
    for c in cases:
        k, x = c.k, c.counts
        a.append(sum(x[k-12:k] >= 2))
        b.append(sum(x[k:k+12] >= 2))
        lost.append(x.sum() - sum(x[k:k+12]) < 30)
    for label, mask in [("all", np.ones(len(a), bool)), ("below 30", np.array(lost))]:
        u, v = np.array(a)[mask], np.array(b)[mask]
        print(label, len(u), "active before/after", u.sum(), v.sum(),
              "with activity after", sum(v > 0), "change", round((v-u).mean()/12, 6))


def prepare(cases):
    # An onset can overlap the preceding after window only in its before minute.
    # Precompute the number of active bins that would disappear there.
    rng = np.random.default_rng(77)
    previous, moments, features, null = {}, {}, [], []
    for j, c in enumerate(cases):
        key, k, x = (c.name, c.row), c.k, c.counts
        first = (c.name, c.onset)
        if first not in moments:
            moments[first] = np.rint(rng.uniform(60, c.seconds-60, 400)/5).astype(int)
        h = moments[first]
        active = np.r_[0, np.cumsum(x >= 2)]
        null.append((active[h+12]-2*active[h]+active[h-12])/12)
        prev = previous.get(key, j)
        overlap = 0
        if prev != j:
            end = cases[prev].k + 12
            assert end <= k and cases[prev].k <= k-12
            overlap = active[max(k-12, end)] - active[k-12]
        features.append((active[k]-active[k-12], active[k+12]-active[k],
                         x.sum(), x[k:k+12].sum(), j-prev, overlap))
        previous[key] = j
    return np.array(features).T, np.array(null)


def decide(total, size, band, boot):
    if size.sum() < 300 or np.count_nonzero(size) < 12:
        return False, True
    denom = size[boot].sum(axis=1)
    if denom.min() == 0:
        return False, True
    lo, hi = np.percentile(total[boot].sum(axis=1)/denom, [2.5, 97.5])
    low, high = np.percentile(band, [2.5, 97.5])
    return (lo > 0 or hi < 0) and not low <= total.sum() <= high, False


def simulations(cases):
    features, chance = prepare(cases)
    offset = (features[1]/12 - features[0]/12).mean()
    weeks, w = np.unique([c.week for c in cases], return_inverse=True)
    n = len(weeks)
    groups = [np.flatnonzero(w == i) for i in range(n)]
    lengths = np.bincount(w)
    by_week = np.array([chance[g].sum(axis=0) for g in groups])
    rows = {key: i for i, key in enumerate(dict.fromkeys((c.name, c.row) for c in cases))}
    row = np.array([rows[c.name, c.row] for c in cases])
    rng = np.random.default_rng(zlib.crc32(b"testshift"))
    for p in (0, .05, .10):
        for trial in range(TRIALS):
            draw = rng.integers(0, n, n)
            idx = np.concatenate([groups[v] for v in draw])
            size = lengths[draw]
            slot = np.repeat(np.arange(n), size)
            plant = rng.random(len(idx)) < p
            boot = rng.integers(0, n, (2000, n))
            clock = rng.integers(0, 400, (200, n))
            band = by_week[draw, clock].sum(axis=1)
            a, b, total, remove, back, overlap = features[:, idx]
            # Week copies have independent plants but share the source rows.
            label = slot * len(rows) + row[idx]
            deleted = np.bincount(label, weights=plant*remove)[label]
            prior = a - overlap * plant[np.arange(len(idx))-back]
            results = []
            for before, loss in ((a, plant*remove), (prior, deleted)):
                change = b * ~plant / 12 - before/12 - offset
                sums = np.bincount(slot, weights=change)
                fail = total - loss < 30
                dropped = slot[fail]
                # Remove the same cases from each of the 200 comparison draws.
                adjustment = chance[idx[fail], clock[:, dropped]].sum(axis=1)
                kept = size - np.bincount(dropped, minlength=n)
                reduced = sums - np.bincount(dropped, change[fail], minlength=n)
                results.extend([decide(sums, size, band, boot),
                                decide(reduced, kept, band-adjustment, boot)])
            yield p, trial, results, (plant.sum(), (total-plant*remove < 30).sum(), fail.sum())


def rate(values):
    p, n, z = np.mean(values), len(values), 1.96
    mid = (p + z*z/(2*n))/(1+z*z/n)
    half = z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return f"{sum(values)} [{100*(mid-half):.2f},{100*(mid+half):.2f}]"


def report(cases, full):
    for p, trial, results, totals in simulations(cases):
        if trial == 0:
            outcomes, counts = [], []
        outcomes.append(results)
        counts.append(totals)
        if trial+1 != TRIALS:
            continue
        hits, errors = np.array(outcomes, int).transpose(2, 1, 0)
        print(f"p={p:.2f} planted/local drops/joint drops", np.sum(counts, axis=0),
              "unsupported", errors.sum(axis=1))
        if full and p != .05:
            assert sum(hits[0]) == (905 if p else 33)
        for mode, (base, gate) in zip(("local", "joint"), hits.reshape(2, 2, -1)):
            d = base-gate
            m, h = 100*d.mean(), 196*d.std(ddof=1)/np.sqrt(TRIALS)
            print(mode, rate(base), "->", rate(gate), "lost/gained", sum(d>0), sum(d<0),
                  f"loss {m:.2f} [{m-h:.2f},{m+h:.2f}] pp", flush=True)


if __name__ == "__main__":
    inputs()
    all_cases = cohort()
    describe(all_cases)
    report(all_cases, True)
    largest = Counter(c.week for c in all_cases).most_common(1)[0][0]
    print("Omit week", largest)
    reduced_cases = [c for c in all_cases if c.week != largest]
    describe(reduced_cases)
    report(reduced_cases, False)
