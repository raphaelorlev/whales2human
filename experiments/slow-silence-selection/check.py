"""Independent extraction, integer decision check and gap sensitivity (#3151)."""
import csv
import hashlib
import zlib
from collections import Counter
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def read():
    tables = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, file = line.split()
        path = HERE.parent / "slow-listeners" / file
        with path.open("rb") as source:
            assert hashlib.file_digest(source, "sha256").hexdigest() == digest
        with path.open() as f:
            tables.setdefault(file[5:-4], []).extend(csv.DictReader(f))
    duration = {r["recording"]: int(r["seconds"]) for r in tables["recordings"]}
    assert len(duration) == len(tables["recordings"])
    tracks = {}
    for i, r in enumerate(tables["listeners"]):
        assert r["recording"] in duration
        if r["who"] == "listener":
            tracks.setdefault(r["recording"], []).append((i, r))

    rng = np.random.default_rng(77)
    rows, random_bins, keys = [], [], []
    order = sorted(((r["recording"], round(100*float(r["begin"]))) for r in tables["bouts"]),
                   key=lambda pair: (pair[0].split(".")[1], pair))
    for name, group in groupby(order, lambda r: r[0]):
        day = datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ")
        week = int(day.replace(tzinfo=timezone.utc).timestamp()) // 604800
        starts = [b for _, b in group]
        for j, b in enumerate(starts):
            if j and b - starts[j-1] < 9000:
                continue
            if min(b, 100*duration[name]-b) < 6000 or name not in tracks:
                continue
            k = round(b/500)
            grid = np.rint((60 + rng.random(400)*(duration[name]-120))/5).astype(int)
            for i, r in tracks[name]:
                x = [int(ch, 36) for ch in r["clicks_in_5s"]]
                active = np.array(x) >= 2
                diff = np.correlate(active.astype(int), [-1]*12+[1]*12, "valid")
                random_bins.append(diff[grid-12])
                left = sum(x[:k] + x[k+12:])
                gone = sum(x[k:k+12])
                safe = sum(q > 0 for t, q in enumerate(map(int, r["pace_in_10s_ms"].split()))
                           if 10*t+10 <= 5*k or 10*t >= 5*k+61.6)
                a, y = sum(active[k-12:k]), sum(active[k:k+12])
                assert y-a == diff[k-12]
                rows.append((week, a, y, left, gone, gone > 0 and left >= 30 and safe < 7))
                keys.append((name, b, i))
    return keys, np.array(rows).T, np.array(random_bins)


def recount(keys, rows):
    # Compare every case in memory only. The second simulation never calls score.
    import sys
    sys.path.insert(0, str(HERE))
    import score
    cases = score.cohort()
    data, _ = score.prepare(cases)
    assert [(c.name, round(c.onset*100)) for c in cases] == [key[:2] for key in keys]
    # Directly edit copies of each repeated direction for every combination
    # of plants. Check the overlap and disjoint-removal arithmetic separately.
    by_row = {}
    for j, (_, _, track) in enumerate(keys):
        by_row.setdefault(track, []).append(j)
    tested = 0
    for indices in by_row.values():
        if len(indices) < 2:
            continue
        for bits in range(1 << len(indices)):
            x = cases[indices[0]].counts.copy()
            planted = {j for i, j in enumerate(indices) if bits & (1 << i)}
            expected = int(x.sum())
            for j in planted:
                k = cases[j].k
                x[k:k+12] = 0
                expected -= data[3, j]
            assert x.sum() == expected
            for j in indices:
                k = cases[j].k
                prior = data[0, j] - data[5, j] * int(j-data[4, j] in planted)
                assert sum(x[k-12:k] >= 2) == prior
                assert sum(x[k:k+12] >= 2) == (0 if j in planted else data[1, j])
            tested += 1
    print("Repeated-row combinations checked", tested)
    week, a, b, left, gone, unknown = rows
    assert np.array_equal(week, [c.week for c in cases])
    assert np.array_equal(data[:4], np.array([a, b, left+gone, gone]))
    fail = left < 30
    print("All single deletions match. Week, cases, before, after, failures, uncertain")
    for v in np.unique(week):
        mask = week == v
        print(v, mask.sum(), *(x[mask].sum() for x in (a, b, fail, unknown)))
    print("Click removals, fail, uncertain, pass (includes unchanged)",
          (gone > 0).sum(), fail.sum(), unknown.sum(), len(keys)-fail.sum()-unknown.sum())
    print("Failure weeks", len(set(week[fail])), "failures with prior activity", sum(a[fail]>0))
    for label, subset in [("fail", fail), ("uncertain", unknown == 1), ("pass", ~fail & (unknown == 0))]:
        j = max(np.flatnonzero(subset), key=lambda t: (a[t], b[t]))
        print(label, "example: week, active before/after, remaining", week[j], a[j], b[j], left[j])


def test(rows, random_bins):
    week, a, b, left, _, uncertain = rows
    groups = [np.where(week == w)[0] for w in sorted(set(week))]
    n, scale = len(groups), len(a)
    rng = np.random.default_rng(zlib.crc32(b"testshift"))
    for p in (0, .05, .10):
        counts = Counter()
        for _ in range(1000):
            replicas = [groups[i] for i in rng.integers(n, size=n)]
            idx = np.hstack(replicas)
            remove = rng.random(len(idx)) < p
            slots = np.repeat(np.arange(n), list(map(len, replicas)))
            boot = rng.integers(n, size=(2000, n))
            clock = rng.integers(400, size=(200, n))
            # Integer units of 1/(12 * scale), with fixed centring.
            delta = (np.where(remove, 0, b[idx])-a[idx])*scale - sum(b-a)
            reference = random_bins[idx, clock[:, slots]]*scale
            keep = ~remove | (left[idx] >= 30)
            mandatory = keep & ~(remove & (uncertain[idx] == 1))
            starts = np.flatnonzero(np.r_[True, np.diff(slots) != 0])

            def by_slot(x):
                return np.add.reduceat(x, starts)

            def detection(mask):
                size = by_slot(mask.astype(int))
                denom = size[boot].sum(axis=1)
                if size.sum() < 300 or sum(size > 0) < 12 or not denom.all():
                    counts["unsupported"] += 1
                    return False
                total = by_slot(delta*mask)
                values = total[boot].sum(axis=1)/denom
                lo, hi = np.quantile(values, [.025, .975])
                low, high = np.quantile(reference[:, mask].sum(axis=1), [.025, .975])
                return bool((lo*hi > 0) and (total.sum() < low or total.sum() > high))

            fixed, gated = detection(np.ones(len(idx), bool)), detection(keep)
            counts[fixed, gated] += 1
            if p == .10:
                strict = detection(mandatory)
                counts["strict"] += strict
                optional = keep & ~mandatory
                upper = by_slot(delta*(mandatory | (optional & (delta > 0))))
                diff = reference - delta
                lower = diff[:, mandatory].sum(axis=1) + np.minimum(diff[:, optional], 0).sum(axis=1)
                supported = (mandatory.sum() >= 300 and sum(by_slot(mandatory.astype(int)) > 0) >= 12
                             and by_slot(mandatory.astype(int))[boot].sum(axis=1).all())
                certain = (supported and np.sort(upper[boot].sum(axis=1))[1950] < 0
                           and np.sort(lower)[4] > 0)
                assert not certain or (strict and gated)
                counts["guaranteed"] += int(certain)
        result = tuple(counts[pair] for pair in [(True, True), (True, False), (False, True), (False, False)])
        print(p, "both, fixed only, gate only, neither", result, "unsupported", counts["unsupported"])
        assert result == {0: (33, 0, 0, 967), .05: (329, 5, 0, 666), .10: (896, 9, 1, 94)}[p]
        if p == .10:
            print("Drop all uncertain", counts["strict"], "guaranteed", counts["guaranteed"])


if __name__ == "__main__":
    locators, values, comparison = read()
    recount(locators, values)
    test(values, comparison)
