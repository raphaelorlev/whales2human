#!/usr/bin/env python3
"""Do coda-like rows of clicks come from sperm whales? Looks for the row of pulses inside their clicks. Rules and limits stand in plan.md.

  makers.py hear FOLDER [--split development|test|opened] [--jobs 2] [--sound LOCAL]
                          reads the recordings of sound.csv and keeps only the clicks of sets.csv, one small file a recording in FOLDER.
                          They come from the open NOAA bucket (test: 4.2 GB), or from LOCAL if a file of that name lies there. Can be started again
  makers.py table FOLDER  measures the pulses of every set in FOLDER: results/sets.csv
  makers.py score         reads results/sets.csv, writes results/score.txt and results/blake.csv
  makers.py try           made-up clicks with and without pulses, to see what the measurement does

--lists MINE reads sets.csv and sound.csv from the folder MINE and writes to MINE/results: for rows of clicks of your own (hear and table).

score needs numpy and scipy, the others also soundfile and numba. The pulses are measured by adeon/length.py of @abarsegov, unchanged."""
import argparse, base64, collections, csv, datetime as dt, hashlib, io, itertools, multiprocessing, os, pathlib, sys

os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
import numpy as np
try: import lander, length      # they need numba, the score does not need them
except ImportError as e: lander = length = None; WHY = e

LIMIT = 0.24                # a group is told from sperm whales if its whole interval lies above this share of clear sets, from others if below
LEAST, FEWEST = 20, 5       # fewer runs or encounters: too few to tell
TIMES, GAP = 10000, 2       # resamples of the encounters; an encounter is a chain of days at one place at most so many days apart
BESIDE, ALIKE, SOON = 8.0, 0.10, 120.0   # one caller: runs of one recording so many degrees apart; spacings this close (ms); neighbours in the list so many seconds apart
PAIRS = 10                  # fewer pairs: too few to tell
BEFORE, AFTER = 64, 352     # samples of a click that are looked at, as in length.cepstra
NAMES = {"blake": "Blake Escarpment, a sperm whale near", "near": "other places, a sperm whale near", "far": "no sperm whale near"}
TESTED = {"blake-near": "blake", "near": "near", "blake-far": "far", "none": "far"}


def read(path): return list(csv.DictReader(open(path)))


def write(path, head, rows):
    with open(path, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)


def sound(files, local):
    """The four hydrophones, and the SHA-256 of each file"""
    import soundfile
    x, sums = [], []
    for r in files:
        here = pathlib.Path(local or "/nowhere") / r["file"].split("/")[-1]; b = here.read_bytes() if here.exists() else lander.fetch(r["file"])
        if base64.b64encode(hashlib.md5(b).digest()).decode() != r["md5"]: raise ValueError("not the file of the list: " + r["file"])
        sums.append((r["file"], hashlib.sha256(b).hexdigest()))
        if r.get("sha256") and r["sha256"] != sums[-1][1]: raise ValueError("another SHA-256: " + r["file"])
        with soundfile.SoundFile(io.BytesIO(b)) as f:
            if f.samplerate != length.FS: raise ValueError(f"{f.samplerate} samples a second")
            x.append(f.read(-1, dtype="float32", always_2d=True).T)
    if sum(len(y) for y in x) != 4 or len({y.shape[1] for y in x}) > 1: raise ValueError(f"{[y.shape for y in x]}")
    return np.concatenate(x), sums


def one(job):
    path, files, sets, local = job
    x, sums = sound(files, local); y = np.stack([length.sosfiltfilt(length.SOS, h).astype("f4") for h in x]); del x; keep = {}
    for i, r in sets:
        t = np.array(r["times"].split(), float); k = np.round(t * length.FS).astype(int); k = k[(k > 110) & (k < y.shape[1] - 400)]
        if len(k) < 5: continue
        c = length.cepstra(y, t); keep[f"c{i}"] = np.stack([c[0::2].mean(0), c[1::2].mean(0)]).astype("f4")
        keep[f"w{i}"] = np.stack([y[:, a - BEFORE:a + AFTER] * 1000 for a in k]).astype("f2")
    np.savez_compressed(str(path) + ".part.npz", sums=np.array(sums), **keep); os.replace(str(path) + ".part.npz", path); return path.name, len(keep) // 2


def hear(a):
    a.folder.mkdir(parents=True, exist_ok=True); files, sets = collections.defaultdict(list), collections.defaultdict(list)
    for r in read(HERE / "sound.csv"): files[r["split"], r["recorder"], r["recording"]].append(r)
    for i, r in enumerate(read(HERE / "sets.csv")): sets[r["split"], r["recorder"], r["recording"]].append((i, r))
    jobs = [(a.folder / f"{k[1]}.{k[2]}.npz", files[k], sets[k], a.sound) for k in sorted(files) if k[0] == a.split]; jobs = [j for j in jobs if not j[0].exists()]
    print(len(jobs), "recordings to read", flush=True)
    with multiprocessing.Pool(a.jobs, maxtasksperchild=8) as pool:
        for n, (name, k) in enumerate(pool.imap_unordered(one, jobs), 1): print(n, name, k, "sets", flush=True)


def table(a):
    rows, sums = [], {}
    sets = read(HERE / "sets.csv")
    for path in sorted(a.folder.glob("*.npz")):
        with np.load(path) as z:
            sums.update(dict(z["sums"]))
            for i in sorted(int(k[1:]) for k in z.files if k[0] == "c"):
                r = sets[i]; s, h, ok = length.spacing(z[f"c{i}"]); rows.append((i, [r[k] for k in "split group kind recorder recording second clicks bearing height loud hours pulses".split()] + [len(z[f"w{i}"]), f"{s:.3f}", f"{h:.1f}", int(ok)]))
    (HERE / "results").mkdir(exist_ok=True); write(HERE / "results/sets.csv", "split group kind recorder recording second clicks bearing height loud hours pulses used spacing peak clear".split(), [r for _, r in sorted(rows)])
    files = read(HERE / "sound.csv"); write(HERE / "sound.csv", "split group recorder recording file md5 bytes sha256".split(), [[r[k] for k in "split group recorder recording file md5 bytes".split()] + [sums.get(r["file"], r.get("sha256") or "")] for r in files])
    print(len(rows), "sets measured of", len(sets))


def encounters(rows):
    """Number of the encounter of each row: a chain of days at one place"""
    day = lambda r: dt.datetime.strptime(r["recording"][:8], "%Y%m%d").date(); have = sorted({(r["recorder"][:3], day(r)) for r in rows}); n, out = -1, {}
    for i, (p, d) in enumerate(have):
        n += i == 0 or have[i - 1][0] != p or (d - have[i - 1][1]).days > GAP; out[p, d] = n
    return np.array([out[r["recorder"][:3], day(r)] for r in rows], int)


def share(rows):
    """Clear sets, all sets, encounters, share and its 95% interval: resampled encounters, never narrower than the exact binomial one"""
    from scipy.stats import beta
    ok = np.array([int(r["clear"]) for r in rows]); e = encounters(rows); k, n = np.bincount(e, ok), np.bincount(e); i = np.random.default_rng(0).integers(0, len(n), (TIMES, len(n))); low, high = np.percentile(k[i].sum(1) / n[i].sum(1), [2.5, 97.5])
    a, b = ok.sum(), len(ok); return int(a), b, len(n), a / b, min(low, beta.ppf(.025, a, b - a + 1) if a else 0), max(high, beta.ppf(.975, a + 1, b - a) if a < b else 1)


def fresh(every):
    """The test without each encounter that holds a recording opened before the plan: one of the development part, one of split 'opened' or one of before.csv"""
    test = [r for r in every if r["split"] == "test"]; early = [r for r in every if r["split"] != "test"] + read(HERE / "before.csv"); e = encounters(test + early); known = set(e[len(test):]); return [r for r, k in zip(test, e) if k not in known]


def line(name, rows):
    if not rows: return f"{name:58s} none"
    a, b, e, p, low, high = share(rows); return f"{name:58s} {a:4d} of {b:4d} = {p:4.0%} ({low:.0%} to {high:.0%}), {e} encounters, median level {np.median([float(r['loud']) for r in rows]):.0f} dB"


def unit(r): b, h = np.radians([float(r["bearing"]), float(r["height"])]); return np.array([np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h)])


def angle(a, b): return np.degrees(np.arccos(np.clip(unit(a) @ unit(b), -1, 1)))


def tests(test, say):
    """Both tests of the plan and the rival on these rows"""
    mine = lambda g, kind: [r for r in test if TESTED[r["group"]] == g and r["kind"] == kind]
    say("Test 1. Share of runs whose clicks show a clear row of pulses"); told = {}
    for g, name in NAMES.items():
        runs, hunt = mine(g, "run"), mine(g, "hunting"); k, n, e, p, low, high = share(runs); say(line(name, runs))
        told[g] = "too few to tell" if n < LEAST or e < FEWEST else "from sperm whales" if low > LIMIT else "not shown to be from sperm whales" if high < LIMIT and (g == "far" or share(hunt)[3] >= LIMIT) else "cannot tell"
        say(f"    -> {told[g]}"); say("   ", line("hunting sperm whales there", hunt)); say("   ", line("runs found backwards in time there", mine(g, "backwards")))
    for g in ("near", "far"):
        top = share(mine("blake", "run"))[3]; k, n, e, p, low, high = share(mine(g, "run")); say(f"  {NAMES[g]}: about {min(p / top, 1):.0%} sperm whales ({min(low / top, 1):.0%} to {min(high / top, 1):.0%}), if their codas show pulses as often as at Blake Escarpment")
    say("  hypothesis:", "held" if told["blake"] == "from sperm whales" and told["far"].startswith("not shown") else "failed")
    say("\nTest 2. Do two calls from one direction have the same spacing?"); clear = [r for r in mine("blake", "run") if r["clear"] == "1"]; e = dict(zip(map(id, clear), encounters(clear))) if clear else {}
    both = list(itertools.combinations(clear, 2)); one_ = [(x, y) for x, y in both if (x["recorder"], x["recording"]) == (y["recorder"], y["recording"]) and angle(x, y) <= BESIDE]; other = [(x, y) for x, y in both if e[id(x)] != e[id(y)]]
    like = lambda v: np.mean([abs(x["ms"] - y["ms"]) <= ALIKE for x, y in v]) if v else np.nan
    say(f"  within {BESIDE:.0f} degrees in one recording: {like(one_):.0%} of {len(one_)} pairs ({len({e[id(x)] for x, _ in one_})} encounters) agree within {ALIKE} ms; from two encounters: {like(other):.0%} of {len(other)}")
    say("  ->", "too few to tell" if len(one_) < PAIRS else "the spacing goes with the caller" if like(one_) >= .5 and like(one_) >= 2 * like(other) else "not shown")
    say("\nThe rival, an echo off the surface: it would make the spacing grow like the sine of the height, slope 1"); callers = []
    for r in clear:
        old = [c for c in callers if (c[0]["recorder"], c[0]["recording"]) == (r["recorder"], r["recording"]) and angle(c[0], r) <= BESIDE]; old[0].append(r) if old else callers.append([r])
    if len(callers) >= 5:
        y = np.log([np.median([r["ms"] for r in c]) for c in callers]); x = np.log(np.sin(np.radians([np.median([float(r["height"]) for r in c]) for c in callers]))); g = encounters([c[0] for c in callers]); rng = np.random.default_rng(0); slopes = []
        for _ in range(2000):
            i = np.concatenate([np.flatnonzero(g == k) for k in rng.integers(0, g.max() + 1, g.max() + 1)]); slopes.append(np.polyfit(x[i], y[i], 1)[0] if np.ptp(x[i]) > 0 else np.nan)
        say(f"  {len(callers)} callers, {min(float(r['height']) for r in clear):.0f} to {max(float(r['height']) for r in clear):.0f} degrees high: slope {np.polyfit(x, y, 1)[0]:+.2f} ({np.nanpercentile(slopes, 2.5):+.2f} to {np.nanpercentile(slopes, 97.5):+.2f})")


def score(a):
    every = read(HERE / "results/sets.csv"); out = []; say = lambda *x: (print(*x), out.append(" ".join(map(str, x))))
    for r in every: r["ms"] = float(r["spacing"])
    test = [r for r in every if r["split"] == "test"]; mine = lambda g, kind: [r for r in test if TESTED[r["group"]] == g and r["kind"] == kind]; new = fresh(every)
    say("CORRECTED: only encounters of which no recording had been opened before the plan\n"); tests(new, say); say("\nThe same without the largest encounter of each group, and encounter by encounter at Blake Escarpment")
    for g in NAMES:
        x = [r for r in new if TESTED[r["group"]] == g and r["kind"] == "run"]; e = encounters(x); big = np.bincount(e).argmax(); say(" ", line(NAMES[g], [r for r, k in zip(x, e) if k != big]))
    x = [r for r in new if TESTED[r["group"]] == "blake" and r["kind"] == "run"]; e = encounters(x); say("  clear of all, by first day:", ", ".join(f"{min(r['recording'][:8] for r, k in zip(x, e) if k == n)} {sum(int(r['clear']) for r, k in zip(x, e) if k == n)} of {(e == n).sum()}" for n in range(e.max() + 1)))
    say("\n\nAS FIRST SCORED: with encounters of which a recording had been opened before\n"); tests(test, say); say("\nNo vote"); runs = [r for r in test if r["kind"] == "run"]
    for name, f in (("other places, whale in the same recording", lambda r: r["group"] == "near" and float(r["hours"]) == 0), ("other places, whale within 2 h, not in it", lambda r: r["group"] == "near" and float(r["hours"]) > 0), ("Blake Escarpment, none within 2 h", lambda r: r["group"] == "blake-far"), ("other places, none within 24 h", lambda r: r["group"] == "none")): say(" ", line(name, [r for r in runs if f(r)]))
    for p in sorted({r["recorder"][:3] for r in runs}): say(" ", line(f"place {p}, a sperm whale near", [r for r in runs if r["recorder"][:3] == p and TESTED[r["group"]] != "far"]))
    for lo, hi in ((0, 17), (17, 20), (20, 24), (24, 99)):
        for g in ("blake", "near", "far"): say(" ", line(f"{lo} to {hi} dB, {NAMES[g]}", [r for r in mine(g, "run") if lo <= float(r["loud"]) < hi]))
    edge = [1.9, 2.2, 2.6, 3.0, 3.4, 4.0, 5.0, 9.01]; say("  spacing of clear sets, ms, from:", " ".join(f"{v:5.1f}" for v in edge[:-1]))
    for g in NAMES:
        for kind in ("run", "hunting"): say(f"    {NAMES[g] + ', ' + kind:56s}", " ".join(f"{v:5d}" for v in np.histogram([r["ms"] for r in mine(g, kind) if r["clear"] == "1"], edge)[0]))
    d = [r for r in every if r["split"] == "development"]; say("\nDevelopment, on which the hypothesis was made"); say(" ", line("runs", [r for r in d if r["kind"] == "run"])); say(" ", line("hunting sperm whales there", [r for r in d if r["kind"] == "hunting"]))
    blake = [r for r in every if r["kind"] == "run" and r["recorder"].startswith("BLE")]; rows = []
    for r in blake:
        beside = [q for q in blake if q is not r and q["clear"] == "1" and (q["recorder"], q["recording"]) == (r["recorder"], r["recording"]) and angle(q, r) <= BESIDE and abs(float(q["second"]) - float(r["second"])) <= SOON and abs(q["ms"] - r["ms"]) <= ALIKE]
        rows.append([r[k] for k in "recorder recording second clicks bearing height loud hours spacing peak".split()] + ["own pulses" if r["clear"] == "1" else "as its neighbour" if beside else "", r["split"]])
    write(HERE / "results/blake.csv", "recorder recording second clicks bearing height loud hours spacing peak shown_by split".split(), sorted(rows)); c = collections.Counter(r[-2] for r in rows)
    say(f"\nBlake Escarpment, all {len(rows)} runs at 16,000 samples a second: {c['own pulses']} with clear pulses of their own, {c['as its neighbour']} more with a clear neighbour of the same spacing"); (HERE / "results/score.txt").write_text("\n".join(out) + "\n")


def made(rng, pulses, level, clicks, spacing=2.8):
    """A made-up set at a level in dB over the background: clicks of one pulse, or of four that fade by half"""
    n = int(clicks * .13 * length.FS) + 2000; x = rng.normal(0, 1, (4, n)); t = 0.05 + np.arange(clicks) * .13; s = np.arange(-24, 25) / length.FS; loud = 10 ** (level / 20) * 1.4
    for a in t:
        for h in range(4):
            for j in range(pulses): d = s * length.FS; k = int((a + j * spacing / 1000) * length.FS); x[h, k - 24:k + 25] += loud * .5 ** j * rng.uniform(.7, 1.3) * np.exp(-(d / 3.0) ** 2) * np.cos(2 * np.pi * 4500 * s + rng.uniform(0, .5))
    return length.sosfiltfilt(length.SOS, x, axis=1).astype("f4"), t


def attempt(a):
    rng = np.random.default_rng(0); say = []
    for level in (14, 18, 22, 28):
        for pulses in (1, 4):
            v = []
            for _ in range(300): c = length.cepstra(*made(rng, pulses, level, int(rng.integers(5, 13)))); v.append(length.spacing(np.stack([c[0::2].mean(0), c[1::2].mean(0)])))
            say.append(f"{level} dB, {pulses} pulse{'s' if pulses > 1 else ' '}: clear {sum(x[2] for x in v):3d} of 300, with the planted spacing {sum(x[2] and abs(x[0] - 2.8) < .1 for x in v):3d}"); print(say[-1], flush=True)
    (HERE / "results").mkdir(exist_ok=True); (HERE / "results/try.txt").write_text("\n".join(say) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("--lists", type=pathlib.Path, default=HERE, help=argparse.SUPPRESS); q = p.add_subparsers(dest="what", required=True)
    h = q.add_parser("hear"); h.add_argument("folder", type=pathlib.Path); h.add_argument("--split", default="test", choices=("development", "test", "opened")); h.add_argument("--jobs", type=int, default=2); h.add_argument("--sound")
    q.add_parser("table").add_argument("folder", type=pathlib.Path); q.add_parser("score"); q.add_parser("try"); a = p.parse_args()
    if a.what != "score" and length is None: sys.exit(f"{a.what} needs adeon/length.py and what it imports: {WHY}")
    {"hear": hear, "table": table, "score": score, "try": attempt}[a.what](a)
