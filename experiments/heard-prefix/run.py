"""Calibrate #3145 on pairs from different dates. See plan.md."""
import argparse
import csv
import gzip
import hashlib
import sys
from collections import defaultdict
from copy import copy, deepcopy
from math import isfinite, sqrt
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import numpy as np

BASE = Path(__file__).resolve().parents[1] / "heard-click"
TABLES = BASE.parent / "whale-minutes"
RESERVE = BASE.parent / "adeon-coupling-files.csv"


def verify(path, digest, alternative=None):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() not in (digest, alternative):
            raise ValueError(f"Wrong version of {path.name}")


def checked_parent():
    # PR #3637 changes only how the parent fetches its pinned inputs.
    verify(BASE / "heard.py", "9c1311e49a7ceb5ec8a46fbccff522fcf53574cd800746e8d77ddb003f4958ed",
           "2fa06343cca9ec8847291ca5fd6294a166960397ba7dc6b869a4ad6690c057be")
    return BASE / "heard.py"


def rows(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def inputs(folder):
    """Apply recording exclusions before requesting any click rows from DuckDB."""
    import duckdb

    parent = checked_parent()
    verify(BASE / "inputs.csv", "e0b670bc61e6a89f280b8d4727d46c8faf0928c6cf173132dbacd966b0da838f")
    verify(BASE / "left-out.csv", "88977ac16913a80ee94a77667e772140f06df0e8a84979aaaa4bc6cb31464049")
    verify(RESERVE, "945ae98bf5473196c2e7701ad8860bdb595e0c23f73b66832f7a7c6133488c01")
    for r in rows(BASE / "inputs.csv"):
        key = r["file"]
        # T-3158 changed nine VAC dolphin values, no BLE row or kind.
        updated = "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308" if key == "days.csv" else None
        verify((folder if key.endswith(".parquet") else TABLES) / key, r["sha256"], updated)

    h = SimpleNamespace(**run_path(str(parent)))
    held = {tuple(Path(r["path"]).name.split(".")[:2])
            for r in rows(RESERVE) if r["split"] == "held"}
    left = {(r["recorder"], r["recording"]) for r in rows(BASE / "left-out.csv")}
    kinds = {(r["recorder"], r["day"]): r["kind"] for r in rows(TABLES / "days.csv")}
    sample = []
    with duckdb.connect(config={"threads": 1}) as db:
        for name in h.RECORDERS:
            unit = "AMAR" + name.split("-")[1]
            allowed = set()
            for r in rows(TABLES / "recordings" / (name + ".csv.gz")):
                rec = r["recording"]
                if (unit, rec) in held or (name, rec) in left:
                    continue
                if name == h.TWICE[0] and rec >= h.TWICE[1]:
                    continue
                if float(r["fit"] or 0) >= 70 and kinds.get((name, rec[:8])) != "other":
                    allowed.add(rec)
            places = defaultdict(lambda: defaultdict(list))
            for r in rows(TABLES / "minutes" / (name + ".csv.gz")):
                if r["recording"] in allowed and r["range"] and r["depth"]:
                    places[r["recording"]][int(r["whale"])].append(
                        (int(r["minute"]), float(r["range"]), float(r["depth"])))
            data = db.execute("""
                SELECT recording, second::DOUBLE AS t, bearing::FLOAT AS b, whale::INT AS w
                FROM read_parquet(?) WHERE NOT echo AND whale IS NOT NULL
                AND recording IN (SELECT unnest(?)) ORDER BY recording, t
                """, [str(folder / (name + ".parquet")), sorted(places)]).fetchnumpy()
            keys = data["recording"]
            edges = np.r_[0, np.flatnonzero(keys[1:] != keys[:-1]) + 1, len(keys)]
            for lo, hi in zip(edges, edges[1:]):
                rec = str(keys[lo])
                tracks = {}
                for ident, positions in sorted(places[rec].items()):
                    mask = data["w"][lo:hi] == ident
                    if mask.sum() < h.HEARD:
                        continue
                    track = h.Whale(data["t"][lo:hi][mask], data["b"][lo:hi][mask], positions)
                    if track.at:
                        tracks[ident] = track
                if tracks:
                    sample.append((name, rec, tracks))
            group = [w for n, _, w in sample if n == name]
            counts = (len(group), sum(map(len, group)),
                      sum(len(b.minutes) for w in group for b in w.values()),
                      sum(len(h.together(a, b)) for w in group for a in w.values()
                          for b in w.values() if b is not a))
            print(name, counts, file=sys.stderr, flush=True)
            expected = [(132, 188, 731, 415), (271, 985, 5386, 6995),
                        (360, 823, 3978, 4227), (385, 975, 4962, 7251)]
            if counts != expected[h.RECORDERS.index(name)]:
                raise ValueError("Reconcile input counts with T-3145")
    return h, sample


def baseline(h, sample):
    """First all-pairs gate of each kind. Same random stream as the stored gate."""
    path = BASE / "results/gate.csv"
    verify(path, "36d36552570563d44dc991ef1694f9d423a7aff57c3da2c6156505bbdf7ec52b")
    for seed, amplitude in [(300, 0.), (400, 2.06)]:
        rng = np.random.default_rng(seed)
        donors = h.strangers(sample, rng)
        scored = h.table(sample, donors, amplitude, "all", False, rng)
        e, sd, p, n, _ = h.total(scored, rng)
        old = next(r for r in rows(path) if r["seed"] == str(seed) and r["set"] == "1"
                   and r["who"] == "all" and float(r["push_in_table_ms"]) == amplitude)
        computed = (n, round(e, 4), round(sd, 4), round(p, 4))
        print("parent gate", seed, *computed, flush=True)
        if computed != tuple(float(old["all_" + k]) for k in ("pair_minutes", "estimate", "sd_by_chance", "p")):
            raise ValueError("Gate replay disagrees with T-3145")


def prefix(raw):
    """A period at mark j uses only marks j−7 through j. No phase after that period."""
    period = np.full(len(raw), np.nan)
    if len(raw) >= 8:
        gaps = np.lib.stride_tricks.sliding_window_view(np.diff(raw), 7)
        period[7:] = np.median(gaps, axis=1)
        period[(period <= .2) | (period >= 2.5)] = np.nan
    return SimpleNamespace(beats=raw, beat=period)


def proxies(sample):
    known = {}
    for _, _, tracks in sample:
        for a in tracks.values():
            proxy = prefix(a.raw)
            proxy.at, proxy.age = a.at, a.age
            known[a] = proxy
    return known


def phase(a, u):
    if not len(a.beats):
        return np.full(len(u), np.nan)
    j = np.searchsorted(a.beats, u, "right") - 1
    age = u - a.beats[j]
    return np.where((j >= 0) & (age < a.beat[j]), 2 * np.pi * age / a.beat[j], np.nan)


def overlap(h, sample, donors, known):
    """Availability before planting, at nominal delays. Includes inactive queries."""
    queries = complete = past = both = 0
    alignment = 0.
    for (_, _, tracks), others in zip(sample, donors):
        for b in tracks.values():
            if not b.minutes:
                continue
            for a in others.values():
                for m in a.at.keys() & b.at.keys():
                    ticks = b.t[(b.t >= m * 60) & (b.t < (m + 1) * 60)]
                    u = ticks - h.way(a.at[m], b.at[m])[1]
                    x, y = phase(a, u), phase(known[a], u)
                    ok = np.isfinite(x) & np.isfinite(y)
                    queries += len(u)
                    complete += np.isfinite(x).sum()
                    past += np.isfinite(y).sum()
                    both += ok.sum()
                    alignment += np.cos(x[ok] - y[ok]).sum()
    return queries, complete, past, both, alignment / both


def plant(h, sample, donors, rho, clock, size, rng):
    """As in heard.table. Change A only in pushed(), never in pair()."""
    rows = []
    for i, (name, rec, tracks) in enumerate(sample):
        sources = donors[i]
        if not sources:
            continue
        if any(sample[j][1][:8] == rec[:8] for j, _ in sources):
            raise ValueError("Donor on same date")
        sender = [clock.get(a, a) for a in sources.values()]
        for n, b in tracks.items():
            if not b.minutes:
                continue
            response = b
            if size:
                response = copy(b)
                response.set(h.pushed(b, sender, size, "all", False, rng), b.n)
            for o, a in sources.items():
                rows.extend((i, n, o, *v) for v in h.pair(a, response, rho[name]))
    return rows


def result(h, part, rng):
    e, sd, p, n, _ = h.total(part, rng, 4000)
    valid = isfinite(e) and isfinite(sd) and e >= -2 * sd
    limit = sqrt(max(0., e + 1.645 * sd) / .50) if valid else None
    return n, e, sd, p, limit


def simulate(h, sample, first, last):
    known, rho = proxies(sample), h.hang(sample)
    out = csv.writer(sys.stdout, lineterminator="\n")
    fields = ["minutes", "estimate", "sd", "p", "limit"]
    out.writerow(["seed", "clock", "ms", "heaviest", *fields, *["omit_" + x for x in fields],
                  "queries", "completed", "past", "both", "cosine"])
    for seed in range(first, last + 1):
        rng = np.random.default_rng(seed)
        donors = h.strangers(sample, rng)
        common = overlap(h, sample, donors, known)
        for model, nominal, size in [("none", 0., 0.), ("completed", 2.2, 2.06),
                                     ("past", 2.2, 2.06), ("completed", 1.25, 1.17),
                                     ("past", 1.25, 1.17)]:
            clock = known if model == "past" else {}
            scored = plant(h, sample, donors, rho, clock, size, deepcopy(rng))
            sets, top = h.views(sample, scored)
            slides = np.random.default_rng(seed + 1000000)
            whole = result(h, scored, slides)
            minus = result(h, sets["all, without the heaviest encounter"], slides)
            out.writerow([seed, model, nominal, top, *whole, *minus, *common])
            sys.stdout.flush()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--seed", type=int, default=351400)
    parser.add_argument("--last", type=int, help="inclusive, default to one seed")
    args = parser.parse_args()
    h, sample = inputs(args.folder)
    if args.verify:
        baseline(h, sample)
    else:
        simulate(h, sample, args.seed, args.last if args.last is not None else args.seed)


if __name__ == "__main__":
    main()
