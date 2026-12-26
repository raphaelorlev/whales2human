"""The second program. GPT-6.3 Astra wrote it from the text of plan.md alone, before the test part was searched, and never saw listeners.py or its results.

  python3 second.py selftest OUT ...                            one moved time for each recording, nothing at the real times
  python3 second.py real OUT ... --i-know-the-gate-is-public    the real times and 999 moves. Seven minutes with 8 processes

OUT holds what whale-minutes/listen.py or hear.py kept. Writes real-codas.csv, real-encounters.csv and real-recordings.csv beside itself. The encounters that count are in second-test.csv.
Changed since: only this text, the place of the other programs, and the layout of the lines."""

import argparse
import csv
import math
import os
import re
import sys
import time
from collections import Counter
from contextlib import nullcontext
from datetime import datetime
from itertools import groupby
from multiprocessing import Pool
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(EXPERIMENTS / "whale-minutes"))
for key in ("OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["NUMBA_CACHE_DIR"] = str(HERE / "__pycache__")
import listen
import lander
import length
import numpy as np
from numba import njit

C3, C45, C6, C15 = np.cos(np.radians([3, 4.5, 6, 15]))
HIGH = np.sin(np.radians(70))
MOVES = 999


class Coda(NamedTuple):
    start: float
    end: float
    v: np.ndarray


class Recording(NamedTuple):
    path: Path
    recorder: str
    stamp: str
    date: datetime
    seconds: int
    whales: int
    clear: int
    codas: list
    chance: list


@njit(inline="always")
def dot(x, y):
    return x[0] * y[0] + x[1] * y[1] + x[2] * y[2]


@njit(cache=True)
def middle(v):
    m = np.empty(3)
    for i in range(3):
        m[i] = np.median(v[:, i])
    return m / math.sqrt(dot(m, m))


@njit(cache=True)
def groups(t, db, v):
    # Isolation is reset by any matching arrival, membership only by a new click.
    found = []
    ids = np.empty(15, np.int64)
    for i in range(len(t)):
        floor = db[i] - 8
        j = i - 1
        while j >= 0 and t[i] - t[j] <= 0.5:
            if db[j] > floor and dot(v[i], v[j]) >= C45:
                break
            j -= 1
        else:
            ids[0] = i
            n = 1
            latest = t[i]
            for k in range(i + 1, len(t)):
                if t[k] - latest > 0.5:
                    break
                if db[k] <= floor or dot(v[i], v[k]) < C45:
                    continue
                latest = t[k]
                if latest - t[ids[n - 1]] > 0.025:
                    ids[n] = k
                    n += 1
                    if n == 15:
                        break
            if not 5 <= n <= 14 or not 0.060 <= (t[ids[3]] - t[i]) / 3 <= 0.200:
                continue
            ix = ids[:n]
            gaps = np.diff(t[ix])
            if np.median(np.abs(np.diff(np.log(gaps)))) >= 0.15:
                continue
            levels = db[ix]
            if np.median(levels) >= 15 and np.std(levels) < 4:
                found.append((t[i], t[ids[n - 1]], middle(v[ix])))
    return found


def detect(t, db, v, up):
    kept = []
    recent = []
    for start, end, w in groups(t, db, v):
        az, _ = lander.azel(w, up)
        recent = [(s, a) for s, a in recent if start - s < 0.8]
        if not any(abs((az - a + 180) % 360 - 180) <= 10 for _, a in recent):
            recent.append((start, az))
            kept.append(Coda(start, end, w))
    return kept


def shuffle(t):
    rng = np.random.default_rng(0)
    idx = np.arange(len(t))
    lo = 0
    for hi in t.searchsorted(np.arange(20, t[-1] + 20, 20)):
        rng.shuffle(idx[lo:hi])
        lo = hi
    rng.shuffle(idx[lo:])
    return idx


def find(job):
    recorder, stamp, path = job
    with np.load(path, allow_pickle=False) as z:
        d = lander.usable(z["d"])
        if not 60 <= len(d) <= 40000:
            return None
        cal = listen.array(recorder, stamp)
        d, v = lander.directions(d, cal, 0)
        t, db = d[:, :2].astype(float).T
        if np.any(t[1:] <= t[:-1]):
            raise ValueError(f"not in click order: {path}")
        codas, chance = [], []
        if len(t) >= 5:
            codas = detect(t, db, v, cal["up"])
            idx = shuffle(t)
            chance = detect(t, db[idx], v[idx], cal["up"])
        pulses = [k for k in z.files if re.fullmatch(r"pulses\d+", k)]
        clear = sum(length.spacing(z[k].astype(float))[2] for k in pulses)
        seconds = len(z["noise"]) if codas or chance else 0
    date = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
    return Recording(path, recorder, stamp, date, seconds, len(pulses), clear, codas, chance)


@njit(cache=True)
def period(clicks):
    if len(clicks) < 9:
        return np.nan
    gaps = np.diff(clicks)
    regular = np.empty_like(gaps)
    n = 0
    for i, gap in enumerate(gaps):
        center = np.median(gaps[max(0, i - 5) : i + 6])
        if 0.3 <= center <= 2 and abs(gap - center) <= 0.25 * center:
            regular[n] = gap
            n += 1
    return np.median(regular[:n]) if n >= 8 else np.nan


@njit(cache=True)
def train(t, v, w):
    clicks = np.empty(len(t))
    last = -np.inf
    n = 0
    for i, x in enumerate(t):
        if dot(v[i], w) >= C3:
            if x - last > 0.120:
                clicks[n] = x
                n += 1
            last = x
    return clicks[:n], last


@njit(cache=True)
def silence(t, v, w, last, rawlast, end, threshold):
    for i, x in enumerate(t):
        if last > end + 4:
            return 0
        if dot(v[i], w) < C3:
            continue
        if x - rawlast > 0.120:
            if x - last >= threshold:
                return 1 if x - last <= 12 else 2
            last = x
        rawlast = x
    return 2 if last <= end + 4 else 0


@njit(cache=True)
def close_bearings(x, y, up):
    # Compare projections on the horizontal, without a discontinuity at north.
    a, b = dot(x, up), dot(y, up)
    return dot(x, y) - a * b > C15 * math.sqrt((1 - a * a) * (1 - b * b))


@njit(cache=True)
def window(t, v, up, caller, start, end, pace):
    lo, hi = np.searchsorted(t, start - 15), np.searchsorted(t, start)
    u = v[lo:hi]
    n = len(u)
    listeners = pauses = losses = paced = earlier = 0
    change = before = 0.0
    if n < 9:
        return listeners, pauses, losses, paced, change, earlier, before
    counts = np.zeros(n, np.int32)
    for i in range(n):
        for j in range(i):
            if dot(u[i], u[j]) >= C3:
                counts[i] += 1
                counts[j] += 1
    stop = np.searchsorted(t, end + 16, side="right")
    taken = np.empty((n, 3))
    cluster = np.empty((n, 3))
    while True:
        seed = np.argmax(counts)
        if counts[seed] < 8:
            break
        k = 0
        for i in range(n):
            if dot(u[seed], u[i]) >= C3:
                cluster[k] = u[i]
                k += 1
        w = middle(cluster[:k])
        for i in range(n):
            if dot(u[i], w) >= C6:
                counts[i] = -1
        counts[seed] = -1
        if abs(dot(w, up)) > HIGH or dot(w, caller) > C15 or close_bearings(w, caller, up):
            continue
        if any_close(w, taken[:listeners], up):
            continue
        pre, rawlast = train(t[lo:hi], u, w)
        m = period(pre)
        if np.isnan(m) or start - pre[-1] > 2 * m:
            continue
        threshold = max(4.0, 3 * m)
        if pre[0] - (start - 15) >= threshold or np.diff(pre).max() >= threshold:
            continue
        taken[listeners] = w
        listeners += 1
        state = silence(t[hi:stop], v[hi:stop], w, pre[-1], rawlast, end, threshold)
        pauses += state == 1
        losses += state == 2
        if pace:
            a = np.searchsorted(t, end + 1)
            after = period(train(t[a:stop], v[a:stop], w)[0])
            q = math.log(after) - math.log(m)
            if abs(q) <= 0.3:
                paced += 1
                change += q
            if start >= 31:
                a = np.searchsorted(t, start - 31)
                b = np.searchsorted(t, start - 16, side="right")
                early = period(train(t[a:b], v[a:b], w)[0])
                q = math.log(m) - math.log(early)
                if abs(q) <= 0.3:
                    earlier += 1
                    before += q
    return listeners, pauses, losses, paced, change, earlier, before


@njit(cache=True)
def any_close(w, taken, up):
    for other in taken:
        if close_bearings(w, other, up):
            return True
    return False


FIELDS = (
    "eligible",
    "listeners",
    "pauses",
    "losses",
    "paced",
    "bouts",
    "log_sum",
    "eligible_before",
    "listeners_before",
    "pauses_before",
    "losses_before",
    "paced_before",
    "bouts_before",
    "log_sum_before",
)
N = len(FIELDS)


@njit(cache=True)
def placements(t, v, up, caller, original, duration, first, seconds, offsets):
    result = np.zeros((len(offsets), N))
    if abs(dot(caller, up)) > HIGH:
        return result
    for i, move in enumerate(offsets):
        start = (original + move) % seconds
        end = start + duration
        if move != 0 and start == original:
            raise ValueError("move did not change coda time")
        if start < 15 or end + 16 > seconds:
            continue
        pairs, pauses, lost, n, total, m, prior = window(t, v, up, caller, start, end, first)
        row = result[i]
        row[0], row[1], row[2], row[3] = 1, pairs, pauses, lost
        if n:
            row[4], row[5], row[6] = n, 1, total / n
        if m:
            row[11], row[12], row[13] = m, 1, prior / m
        lead_end = start - 16
        lead_start = lead_end - duration
        if lead_start >= 15:
            p, a, b, _, _, _, _ = window(t, v, up, caller, lead_start, lead_end, False)
            row[7], row[8], row[9], row[10] = 1, p, a, b
    return result


def measure(job):
    rec, firsts, real = job
    cal = listen.array(rec.recorder, rec.stamp)
    with np.load(rec.path, allow_pickle=False) as z:
        d, v = lander.directions(lander.usable(z["d"]), cal, 11.8)
    keep = d[:, 8] < 4.6
    t, v = d[keep, 0].astype(float), v[keep]
    seed = int.from_bytes(f"25dec26/{rec.recorder}/{rec.stamp}".encode(), "big")
    rng = np.random.Generator(np.random.Philox(seed))
    offsets = rng.random(MOVES if real else 1) * rec.seconds
    if not np.all((offsets > 0) & (offsets < rec.seconds)):
        raise ValueError(f"invalid circle move: {rec.path}")
    if real:
        offsets = np.r_[0.0, offsets]
    sums = np.zeros((2, len(offsets), N))
    rows = []
    for j, codas in enumerate((rec.codas, rec.chance)):
        for c, first in zip(codas, firsts[j]):
            results = placements(t, v, cal["up"], c.v, c.start, c.end - c.start, first, rec.seconds, offsets)
            sums[j] += results
            rows.append((("coda", "chance")[j], c.start, c.end, *c.v, int(first), offsets[0], (c.start + offsets[0]) % rec.seconds, *results[0]))
    # Only pooled moved counts are needed; don't send 999 rows per file over IPC.
    return summary(sums[:, 0]), summary(sums[:, 1:].sum(axis=1)) if real else None, rows


def place(recorder):
    if recorder in ("2022", "2023", "2024"):
        return "NEC"
    if recorder.startswith(("BLE", "HAT", "VAC", "WIL", "SAV", "CHB", "JAX", "AE2")):
        return recorder[:3]
    raise ValueError(f"no place specified for recorder {recorder}")


def recordings(roots):
    paths = {}
    for root in roots:
        found = False
        for path in root.glob("*/AMAR*.npz"):
            match = re.fullmatch(r"AMAR\d+\.(\d{8}T\d{6}Z)\.npz", path.name)
            if not match:
                continue
            found = True
            recorder, stamp = path.parent.name, match[1]
            if recorder == "BLE2018-384" and stamp >= "20191028T143956Z":
                continue
            key = recorder, stamp
            if key in paths and not paths[key].samefile(path):
                raise ValueError(f"conflicting recordings: {paths[key]} and {path}")
            paths[key] = path
        if not found:
            raise ValueError(f"no recorder inputs in {root}")
    order = sorted(paths, key=lambda key: (place(key[0]), key[1], key[0]))
    return [(*key, paths[key]) for key in order]


def encounters(records):
    previous = None
    for rec in records:
        site = place(rec.recorder)
        if previous is None or site != place(previous.recorder) or (rec.date - previous.date).total_seconds() >= 6 * 3600:
            name = f"{site}/{rec.stamp}"
        yield name, rec
        previous = rec


def jobs(records, real):
    work = [(r, [[], []], real) for r in records if r.codas or r.chance]
    if not work:
        return
    # A recording starting before the cutover can extend into the next one.
    # Order bouts by click time, independently of the order of the files.
    origin = work[0][0].date
    for j in range(2):
        events = []
        for i, (rec, _, _) in enumerate(work):
            dt = (rec.date - origin).total_seconds()
            codas = rec.codas if j == 0 else rec.chance
            events.extend((dt + c.start, i) for c in codas)
        last = -math.inf
        for start, i in sorted(events):
            if start != last:
                first = start - last > 30
                last = start
            work[i][1][j].append(first)
    yield from work


META = ("recordings", "with_coda", "whales", "clear", "codas", "chance", "first", "chance_first")
OUTCOMES = ("pause", "loss", "pause_or_loss", "pace")


def summary(values):
    return {prefix + field: x for prefix, series in zip(("", "chance_"), values) for field, x in zip(FIELDS, series)}


def contrast(observed, expected):
    scores = {}
    for prefix in ("", "chance_"):
        for suffix in ("", "_before"):

            def key(field):
                return prefix + field + suffix

            for outcome, numerator, denominator in zip(OUTCOMES, ("pauses", "losses", "pauses", "log_sum"), ("listeners", "listeners", "listeners", "bouts")):
                num, den = key(numerator), key(denominator)
                seen, base = observed[num], expected[num]
                if outcome == "pause_or_loss":
                    seen += observed[key("losses")]
                    base += expected[key("losses")]
                scores[key(outcome)] = seen / observed[den] if observed[den] else ""
                scores[key(outcome) + "_usual"] = base / observed[den] if observed[den] and np.isfinite(base) else ""
                scores[key(outcome) + "_excess"] = (seen - base) / observed[den] if observed[den] and np.isfinite(base) else ""
    return scores


def baseline(observed, moved):
    # Expected counts at the actual number of pairs/bouts of THIS encounter.
    expected = {}
    for prefix in ("", "chance_"):
        for suffix in ("", "_before"):
            for field, denominator in (("pauses", "listeners"), ("losses", "listeners"), ("log_sum", "bouts")):
                name = prefix + field + suffix
                den = prefix + denominator + suffix
                expected[name] = moved[name] / moved[den] * observed[den] if moved[den] else np.nan if observed[den] else 0.0
    return expected


def report(mode, name, accepted, counts, expected, writer):
    row = dict(encounter=name, accepted=accepted, **counts)
    if mode == "real":
        row.update(contrast(counts, expected))
    if not writer.fieldnames:
        writer.fieldnames = list(row)
        writer.writeheader()
    writer.writerow(row)
    keys = [
        "codas",
        "chance",
        "first",
        "listeners",
        "pauses",
        "losses",
        "paced",
        "bouts",
        "listeners_before",
        "pauses_before",
        "losses_before",
        "paced_before",
        "bouts_before",
    ]
    if mode == "real":
        keys += ["pause_excess", "pace_excess", "pause_before_excess", "pace_before_excess"]
    print(name, f"accepted={accepted}", *(f"{k}={row[k]:.7g}" if row[k] != "" else f"{k}=NA" for k in keys))


def run(mode, roots, processes):
    started = time.monotonic()
    paths = recordings(roots)
    real = mode == "real"
    totals, expected = Counter(), Counter()
    qualified, qualified_expected = Counter(), Counter()
    passing = eligible = 0
    with (
        Pool(processes) if processes > 1 else nullcontext() as pool,
        (HERE / f"{mode}-recordings.csv").open("w", newline="") as rf,
        (HERE / f"{mode}-codas.csv").open("w", newline="") as cf,
        (HERE / f"{mode}-encounters.csv").open("w", newline="") as ef,
    ):

        def dispatch(fn, items, chunk):
            return pool.imap(fn, items, chunksize=chunk) if pool else map(fn, items)

        rw, cw, ew = csv.writer(rf), csv.writer(cf), csv.DictWriter(ef, fieldnames=[])
        identity = ["encounter", "accepted", "recorder", "stamp"]
        blank = summary(np.zeros((2, N)))
        rw.writerow([*identity, *META, *blank])
        cw.writerow([*identity, "kind", "start", "end", "ux", "uy", "uz", "first", "offset", "placed", *FIELDS])
        records = (r for r in dispatch(find, paths, 16) if r is not None)
        groups = [(name, [r for _, r in items]) for name, items in groupby(encounters(records), key=lambda x: x[0])]
        work = (job for _, group in groups for job in jobs(group, real))
        results = iter(dispatch(measure, work, 1))
        for name, group in groups:
            eligible += len(group)
            whales = sum(r.whales for r in group)
            clear = sum(r.clear for r in group)
            hits = sum(len(r.codas) for r in group)
            chance = sum(len(r.chance) for r in group)
            accepted = int(hits >= 5 and hits >= 3 * chance and whales > 0 and 4 * clear >= whales)
            passing += accepted
            counts = Counter(dict.fromkeys(META, 0))
            counts.update(blank)
            moved = Counter(blank)
            for r in group:
                ident = (name, accepted, r.recorder, r.stamp)
                obs = blank
                rows = []
                if r.codas or r.chance:
                    obs, shifted, rows = next(results)
                    if real:
                        moved.update(shifted)
                    cw.writerows((*ident, *row) for row in rows)
                meta = (
                    1,
                    int(bool(r.codas)),
                    r.whales,
                    r.clear,
                    len(r.codas),
                    len(r.chance),
                    sum(row[6] for row in rows if row[0] == "coda"),
                    sum(row[6] for row in rows if row[0] == "chance"),
                )
                rw.writerow([*ident, *meta, *obs.values()])
                counts.update(dict(zip(META, meta)))
                counts.update(obs)
            base = baseline(counts, moved) if real else {}
            if real:
                counts.update({"moved_" + k: v / MOVES for k, v in moved.items()})
            totals.update(counts)
            expected.update(base)
            if accepted:
                qualified.update(counts)
                qualified_expected.update(base)
            report(mode, name, accepted, counts, base, ew)
        if not eligible:
            totals.update(dict.fromkeys(META, 0))
            totals.update(blank)
            if real:
                totals.update({"moved_" + k: 0 for k in blank})
                expected.update(baseline(totals, blank))
        if not passing:
            qualified.update(dict.fromkeys(totals, 0))
            qualified_expected.update(dict.fromkeys(expected, 0))
        report(mode, "ALL", passing, totals, expected, ew)
        report(mode, "QUALIFIED", passing, qualified, qualified_expected, ew)
    print(f"files={len(paths)} rule1={eligible} processes={processes} moves={MOVES if real else 1} seconds={time.monotonic() - started:.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("mode", choices=("selftest", "real"))
    parser.add_argument("out", nargs="+", type=Path)
    parser.add_argument("-j", "--processes", type=int, default=1)
    parser.add_argument("--i-know-the-gate-is-public", action="store_true")
    args = parser.parse_args()
    if (args.mode == "real") != args.i_know_the_gate_is_public:
        parser.error("real requires --i-know-the-gate-is-public; selftest does not accept it")
    if args.processes < 1:
        parser.error("processes must be positive")
    run(args.mode, args.out, args.processes)
