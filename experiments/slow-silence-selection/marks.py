"""Post-review detector replay of @sergey-nechaev's #3151 comment. See marks.md."""
import csv
import hashlib
import sys
import zlib
from collections import defaultdict
from itertools import groupby
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "slow-listeners")]
import check
import score
from slow import listeners, turn

# Published rounded axes, fitted on the same recordings by the reviewer.
AXES = {
    "2022": ([.877, .433, -.208], [-.41, .9, .145]),
    "2024": ([-.573, -.754, .32], [-.721, .65, .24]),
}
PINS = {
    "2022": "cab02a3e16ace51da1136aa44a4fcf706817b69b19d99ced10fcc62ff4cf74bc",
    "2024": "24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625",
}
DURATIONS = (60, 180, np.inf)


def directions(path, name, axes):
    q = duckdb.execute("""
        SELECT second, x, y, up FROM read_parquet(?)
        WHERE recording = ? AND loud > 11.8 AND alike > 0.4
          AND abs(sqrt(x*x + y*y + up*up) - 1) < 0.12
        ORDER BY second
    """, [str(path), name.split(".")[1]]).fetchnumpy()
    vectors = np.column_stack([q[key] for key in ("x", "y", "up")]).astype(float)
    bearings = np.degrees(np.arctan2(vectors @ axes[1], vectors @ axes[0]))
    return q["second"].astype(float), bearings


def replay(cases, folder):
    callers, bearings, seasons = defaultdict(list), {}, {}
    for year in AXES:
        with (score.DATA / f"{year}-bouts.csv").open() as f:
            for record in csv.DictReader(f):
                callers[record["recording"]].append(float(record["bearing"]))
        with (score.DATA / f"{year}-listeners.csv").open() as f:
            for row, record in enumerate(csv.DictReader(f)):
                name = record["recording"]
                seasons[name] = year
                bearings[name, row] = float(record["bearing"])

    # -1 means no match before deletion, 0 retained, 1 missing afterwards.
    lost = np.full((len(cases), 3), -1)
    touched = np.zeros_like(lost, dtype=bool)
    for name, group in groupby(enumerate(cases), lambda pair: pair[1].name):
        year = seasons[name]
        t, az = directions(folder / f"{year}.parquet", name, AXES[year])
        centres = [c for c, _ in listeners(t, az, callers[name])]
        for i, case in group:
            start = 5*case.k
            for j, seconds in enumerate(DURATIONS):
                stop = None if np.isinf(seconds) else case.k + seconds//5
                touched[i, j] = case.counts[case.k:stop].any()
            distance = abs(turn(np.asarray(centres) - bearings[name, case.row]))
            if not len(distance) or distance.min() > 6:
                continue
            centre = centres[distance.argmin()]
            target = (abs(turn(az-centre)) < 6) & (t >= start)
            for j, seconds in enumerate(DURATIONS):
                keep = ~(target & (t < start + seconds))
                remaining = listeners(t[keep], az[keep], callers[name])
                lost[i, j] = int(all(abs(turn(c-centre)) > 6 for c, _ in remaining))

    prior = np.array([(c.counts[c.k-12:c.k] >= 2).any() for c in cases])
    print("Season, matched, active before, losses at 60 s / 180 s / end, active subset losses")
    for label in (*AXES, "all"):
        match = (lost[:, 0] >= 0) & np.array([label in ("all", seasons[c.name]) for c in cases])
        print(label, match.sum(), sum(match & prior), lost[match].sum(0), lost[match & prior].sum(0))
    print("Fewer than 30 earlier clicks", sum(c.counts[:c.k].sum() < 30 for c in cases))
    # Link the original gap uncertainty to this alternate extraction.
    keys, values, _ = check.read()
    assert [key[:2] for key in keys] == [(c.name, round(100*c.onset)) for c in cases]
    print("At 60 s by original class: unmatched, retained, lost")
    for label, subset in [("below 30", values[3] < 30), ("uncertain", values[5] == 1),
                          ("certified", (values[3] >= 30) & (values[5] == 0))]:
        print(label, np.bincount(1+lost[subset, 0], minlength=3))
    return lost == 1, (lost == 1) | ((lost < 0) & touched)


def sensitivity(cases, masks):
    # The same local trials as score.py. Change only which planted cases drop.
    features, chance = score.prepare(cases)
    a, b = features[:2]/12
    offset = (b-a).mean()
    weeks = np.array([c.week for c in cases])
    groups = [np.flatnonzero(weeks == w) for w in np.unique(weeks)]
    n = len(groups)
    rng = np.random.default_rng(zlib.crc32(b"testshift"))
    hits = np.zeros(masks.shape[1], dtype=int)
    for p in (0, .05, .10):
        for _ in range(score.TRIALS):
            sample = [groups[i] for i in rng.integers(n, size=n)]
            idx = np.concatenate(sample)
            plant = rng.random(len(idx)) < p
            boot = rng.integers(n, size=(2000, n))
            clock = rng.integers(400, size=(200, n))
            if p != .10:
                continue
            slots = np.repeat(np.arange(n), list(map(len, sample)))
            change = b[idx]*~plant - a[idx] - offset
            reference = chance[idx, clock[:, slots]]
            for j, drop in enumerate(masks[idx].T):
                keep = ~(drop & plant)
                sums = np.bincount(slots, change*keep)
                size = np.bincount(slots, keep)
                band = reference[:, keep].sum(axis=1)
                hit, unsupported = score.decide(sums, size, band, boot)
                assert not unsupported
                hits[j] += hit
    print("Detections: fixed, count, then 60 s / 180 s / end with unmatched kept, then stressed")
    print(hits)
    assert tuple(hits[:2]) == (905, 897)


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    for season, digest in PINS.items():
        with (directory / f"{season}.parquet").open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != digest:
                raise ValueError(season)
    score.inputs()
    cohort = score.cohort()
    matched, stressed = replay(cohort, directory)
    count = [c.counts.sum()-c.counts[c.k:c.k+12].sum() < 30 for c in cohort]
    sensitivity(cohort, np.column_stack([np.zeros(len(count), bool), count, matched, stressed]))
