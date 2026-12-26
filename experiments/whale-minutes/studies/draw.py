"""Draw matched negative-control omissions. Uses without.py's four disposable trees.
Run from an empty /tmp/touched-control with the same Python as the replays:
  /tmp/touched-run/.venv/bin/python /path/to/studies/draw.py
Optional arguments are study numbers. No downloads. Fixed seeds 29860000+PR.

Number studies ranked by largest absolute relative change of their primary
reported effect, not p-values, confidence bounds, sample sizes or auxiliary arms.
For #2443 use the corrected published arm. For #1954 use the historical arm
whose decision changed. For composite studies use the affected test, not an
unrelated table in the paper. Control days retain the actual flagged days.
Never duplicate a control mask. Match the count per deployment for day tests;
for directions use retained deployments, contiguous blocks of the same length
where possible, otherwise individual days. Require overall removed rows within
20% of target, and count only completed tests. Every sampled day is recorded.
"""

import os, sys, subprocess, hashlib, random, json, collections, gzip, shutil, signal, time, datetime, math, itertools
from pathlib import Path
import without as w

BASE = Path("/tmp/touched-run")
CP = Path("/tmp/touched-control")
SEED = 29860000
MODES = {
    1731: "days",
    1782: "directions",
    1789: "days",
    1954: "days",
    2035: "days",
    2222: "days",
    2903: "days",
    2576: "both",
    1255: "days",
    2239: "days",
    2620: "days",
    1152: "directions",
    1999: "days",
    2443: "days",
    2577: "days",
    1977: "days",
}
MAIN = {
    1731: ["adeon/heading-windows.csv"],
    1782: ["adeon/far-test.csv.gz"],
    1789: ["adeon/vertical-forecasts.csv"],
    1954: ["adeon/heading-windows.csv", "adeon/season-windows.csv"],
    2035: ["adeon/vertical-forecasts.csv"],
    2222: ["adeon-wideband-ipi-days.csv"],
    2903: ["crowd-pace/atlantic.csv.gz"],
    2576: ["../rawpins/2017-2018.csv.gz", "../rawpins/2018-2019.csv.gz", "../rawpins/2019-2020.csv.gz"],
    1255: ["adeon/neighbours-days.csv"],
    2239: ["adeon/first-minutes.csv", "adeon/vertical-minutes.csv"],
    2620: ["adeon/tide-depth-development.csv", "adeon/tide-depth-test.csv"],
    1152: ["adeon-onsets/results/decisions.csv"],
    1999: ["adeon/corrected/heading-windows.csv", "adeon/corrected/season-windows.csv"],
    2443: ["adeon/corrected/heading-windows.csv", "adeon/corrected/season-windows.csv"],
    2577: ["adeon/season-forecasts.csv", "adeon/later-forecasts.csv"],
    1977: ["adeon/heading-windows.csv", "adeon/season-windows.csv"],
}
LINKS = {
    1255: ["adeon/neighbours-bins.csv"],
    1731: ["adeon/heading-pairs.csv", "adeon/heading-days.csv"],
    1789: ["adeon/test-files.csv"],
    2035: ["adeon/test-files.csv"],
    1954: ["adeon/heading-pairs.csv", "adeon/corrected/heading-windows.csv"],
    1999: ["adeon/heading-pairs.csv"],
    1977: ["adeon/heading-pairs.csv"],
    2239: ["adeon/first-pairs.csv", "adeon/heading-pairs.csv"],
    2576: ["adeon/season-pairs.csv", "adeon/first-pairs.csv", "adeon/heading-pairs.csv"],
    2903: ["crowd-pace/atlantic-even.csv.gz"],
}
CMD = {
    1731: "python3 -I experiments/adeon/heading_leverage.py",
    1782: "cd experiments/adeon && python3 far_tilts.py far-test.csv.gz --spent far-spent.csv --until hat=20191019 chb=20191031 jax=20200112",
    1789: "python3 -I experiments/depth-refresh/score.py",
    1954: "python3 -I experiments/rank-spacing/range_fix.py experiments/adeon/corrected",
    2035: 'python3 -I experiments/depth-yield/score.py --rows "$out/directions.csv"',
    2222: 'python3 -I experiments/adeon_wideband_ipi_score.py --out-json "$D/result.json"',
    2903: "cd experiments/crowd-pace/known && python3 loss.py score",
    2576: "python3 -I experiments/depth-choice/score.py rawpins",
    1255: "cd experiments/adeon && python3 neighbours_checks.py --days neighbours-days.csv --bins neighbours-bins.csv",
    2239: "python3 -IB experiments/id_trackoverlap.py experiments/adeon-trains",
    2620: 'cd experiments/tide-by-pressure && python3 -B -c \'import tide,sys; sys.argv=["tide.py","","","../adeon","--blake"]; tide.SHA={}; tide.main()\'',
    1152: "cd experiments/adeon-onsets && python3 -I independent.py results/decisions.csv",
    1999: "python3 -I experiments/gap-keeping/gap_keeping.py corrected experiments/adeon/corrected",
    2443: "python3 -I corrected-replay/2443/score.py --repo-root corrected-replay",
    2577: "python3 -I experiments/bearing-reversal/score.py",
    1977: "cd experiments/adeon && python3 tide.py score heading-windows.csv season-windows.csv",
}
REPS = {
    1731: 40,
    1782: 40,
    1789: 40,
    1954: 15,
    2035: 40,
    2222: 5,
    2903: 40,
    2576: 40,
    1255: 40,
    2239: 40,
    2620: 40,
    1152: 40,
    1999: 15,
    2443: 40,
    2577: 40,
    1977: 5,
}  # observed 96–143 seconds a draw at background priority
PROGRAM = {
    1731: "adeon/heading_leverage.py",
    1789: "depth-refresh/score.py",
    2035: "depth-yield/score.py",
    1954: "rank-spacing/range_fix.py",
    1999: "gap-keeping/gap_keeping.py",
    2577: "bearing-reversal/score.py",
    2239: "id_trackoverlap.py",
    2576: "depth-choice/inputs.sha256",
    2443: "../corrected-replay/2443/score.py",
}


def readfile(name):
    path = BASE / "experiments" / name
    raw = (gzip.open(path, "rb") if name.endswith(".gz") else path.open("rb")).read()
    records = []
    counts = collections.Counter()
    off = 0
    for line, row in w.lines_of(name, raw):
        end = off + len(line.encode())
        key = None
        if row is not None:
            key = w.identity(row, files, dates)
            counts[key] += 1
        records.append((off, end, key))
        off = end
    assert off == len(raw), name
    return counts, raw, records


def minus(panel, name, bad):
    counts, raw, record = panel
    if not any(k in bad for k in counts):
        return (BASE / "experiments" / name).read_bytes()
    out = bytearray()
    last = 0
    for start, end, k in record:
        if k in bad:
            out.extend(raw[last:start])
            last = end
    out.extend(raw[last:])
    return gzip.compress(out, compresslevel=2, mtime=0) if name.endswith(".gz") else bytes(out)


def draw(n, counts, day, dr, rng):
    bad = day | dr
    full = sum(counts[k] for k in bad)
    # Preserve the exact recorder order logged for the original seeded runs.
    # Otherwise Python's process-local string hash can change a stratified draw.
    order = {
        2239: ["BLE2018-384", "BLE2019-705", "SAV2018-509", "CHB2019-706"],
        2577: ["BLE2019-705", "BLE2018-384"],
        2576: ["BLE2018-384", "BLE2019-705", "CHB2019-706", "SAV2018-509"],
        2222: ["CHB2019-706", "BLE2018-384", "BLE2019-705", "SAV2018-509"],
        2903: ["BLE2018-384", "BLE2019-705", "SAV2018-509", "JAX2020-495", "CHB2019-706"],
    }
    counts_by_rec = collections.Counter(r for r, d in day)
    allocated = {k: counts_by_rec[k] for k in order.get(n, sorted(counts_by_rec))}
    available = sorted(k for k in counts if k not in bad and k not in w.BAD and k[0] in w.REC)
    byrec = {r: [k for k in available if k[0] == r] for r in allocated}
    print(
        "target",
        len(bad),
        full,
        "available",
        len(available),
        sum(counts[k] for k in available),
        "same-recorder",
        [(r, z, len(byrec[r])) for r, z in allocated.items()],
        flush=True,
    )
    if any(len(byrec[r]) < z for r, z in allocated.items()):
        print("too few unflagged days on same recorder")
        return
    if len(available) < len(bad) or sum(sorted((counts[k] for k in available), reverse=True)[: len(bad)]) * 5 < 4 * full:
        print("insufficient days or rows, even without blocks")
        return
    # A block consists of consecutive eligible recording days on one retained recorder.
    # Only accept a block if successive days are calendar neighbours too.
    groups = collections.defaultdict(list)
    for k in available:
        groups[k[0]].append(k)
    size = collections.Counter(r for r, d in dr)
    plans = []
    for length in size.values():
        blocks = []
        for g in groups.values():
            for i in range(len(g) - length + 1):
                z = g[i : i + length]
                if (datetime.datetime.strptime(z[-1][1], "%Y%m%d") - datetime.datetime.strptime(z[0][1], "%Y%m%d")).days == length - 1:
                    blocks.append(z)
        plans.append((length, blocks))
    masks = set()
    for fallback in [False, True] if dr else [False]:
        if not fallback and any(not b for _, b in plans):
            continue
        # Direct enumeration prevents over-counting small pools of possible controls.
        size0 = math.prod(math.comb(len(byrec[r]), z) for r, z in allocated.items())
        if not dr and size0 <= 50000:
            combos = list(itertools.product(*(itertools.combinations(byrec[r], z) for r, z in allocated.items())))
            rng.shuffle(combos)
        # A fallback sample can be a large fraction of all dates. Allow
        # more proposals, without changing the seed or row-count tolerance.
        else:
            combos = itertools.repeat(None, 200000 if fallback else 50000)
        for c in combos:
            take = set(itertools.chain.from_iterable(c)) if c else {x for r, z in allocated.items() for x in rng.sample(byrec[r], z)}
            if dr:
                if fallback:
                    take.update(rng.sample([x for x in available if x not in take], len(dr)))
                else:
                    for length, options in plans:
                        take.update(rng.choice(options))
            if len(take) != len(bad):
                continue
            removed = sum(counts[x] for x in take)
            if abs(removed - full) * 5 > full:
                continue
            key = tuple(sorted(take))
            if key in masks:
                continue
            masks.add(key)
            yield key, removed, ("single-day fallback" if fallback else "block" if dr else "matched days")
            if len(masks) >= REPS[n]:
                return
        if masks:
            break


def has_primary(n, result, rc):
    if not rc:
        return True
    # #2576 prints the planned equal-weight score at score.py:219. Its later
    # grouping check at :229 can have a missing date after a random deletion.
    if n != 2576:
        return False
    log = result.with_suffix(".txt").read_text()
    return "\nequal " in log and 'compare("consecutive dates", runs(rows))' in log and "KeyError:" in log


def run(n):
    mode = MODES[n]
    fld = CP / str(n)
    fld.mkdir(exist_ok=True)
    print("START", n, mode, "seed", SEED + n, flush=True)
    primary = MAIN[n]
    allnames = primary + LINKS.get(n, [])

    def excluded(m):
        return {tuple(t.split("@")) for name in primary for t in led[m][name]["removed"]}

    day = excluded("days") if mode != "directions" else set()
    dr = excluded("directions") - day if mode != "days" else set()
    # Full three-day matching is impossible: 8 August is CHB's only date.
    # Neither 8 August nor 17 March contributes a scored case to either paper.
    # Match the one actual scored date, 3 May (15 raw rows), separately.
    if n in (1789, 2035):
        day = {("BLE2019-705", "20200503")}
    if sum(led[mode][f]["left"] for f in primary) * 5 < 4 * sum(led[mode][f]["all"] - led[mode][f]["left"] for f in primary):
        print("insufficient surviving rows even with single days", flush=True)
        return
    panels = {f: readfile(f) for f in allnames}
    counts = sum((panels[x][0] for x in primary), collections.Counter())
    root = CP / "experiments"
    template = BASE.parent / ("touched-" + mode) / "experiments"
    program = PROGRAM.get(n)
    if program:
        code = (template / program).read_text() if n != 2443 else (BASE / "corrected-replay/2443/score.py").read_text()
    t = time.monotonic()
    done = 0
    try:
        for i, (mask, nrow, method) in enumerate(draw(n, counts, day, dr, random.Random(SEED + n)), 1):
            if n in (1954, 1999, 2443) and i == 6:
                # Background priority can be considerably slower than the original
                # benchmark. Use the median of the first five actual timed runs.
                cost = sorted(json.loads((fld / f"{j}.json").read_text())["elapsed"] for j in range(1, 6))[2]
                REPS[n] = 5 if cost > 60 else 15 if cost >= 10 else 40
                if i > REPS[n]:
                    break
            previous = fld / f"{i}.json"
            if previous.exists():
                saved = json.loads(previous.read_text())
                if has_primary(n, previous, saved["rc"]):
                    assert saved["days"] == [list(k) for k in mask]
                    done += 1
                    continue
            old = code if program else ""
            bad = set(mask)
            for f, panel in panels.items():
                data = minus(panel, f, bad)
                (root / f).write_bytes(data)
                if n == 2443:
                    (CP / "corrected-replay/experiments/adeon" / Path(f).name).write_bytes(data)
                if program:
                    a = hashlib.sha256(((BASE / "experiments" if n == 2443 else template) / f).read_bytes()).hexdigest()
                    old = old.replace(a, hashlib.sha256(data).hexdigest())
            if program:
                (root / program).write_text(old)
            output = fld / f"{i}.txt"
            res = fld / f"{i}.json"
            work = fld / f"data-{i}"
            work.mkdir(exist_ok=True)
            env = dict(os.environ, D=str(work), out=str(work), OUT=str(work))
            st = time.monotonic()
            with output.open("w") as stream:
                p = subprocess.Popen(CMD[n], cwd=CP, env=env, shell=True, start_new_session=True, stdout=stream, stderr=subprocess.STDOUT)
                try:
                    rc = p.wait(timeout=550)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid, signal.SIGKILL)
                    p.wait()
                    rc = 124
                if not rc and n == 2222:
                    print((work / "result.json").read_text(), file=stream)
            res.write_text(json.dumps(dict(seed=SEED + n, days=mask, rows=nrow, method=method, rc=rc, elapsed=time.monotonic() - st)))
            if not has_primary(n, res, rc):
                print("ERROR", n, i, output.read_text()[-420:], flush=True)
                break
            done += 1
            if i == 1 or i % 10 == 0:
                print(n, i, method, nrow, round(time.monotonic() - t, 1), flush=True)
    finally:
        for f in panels:
            shutil.copyfile(BASE / "experiments" / f, root / f)
        if program:
            shutil.copyfile(BASE / "experiments" / program, root / program)
    print("DONE", n, done, round(time.monotonic() - t, 1), flush=True)


def measured(n, text):
    import re

    def hit(pattern, idx=0):
        return float(re.findall(pattern, text, flags=re.M)[idx])

    if n == 1731:
        return hit(r"drop two:.*?, ([+-][0-9.]+)\]$", -1)
    if n == 1782:
        return hit(r"^wrong, tilt 5\s+\S+\s+([+-][0-9.]+)")
    if n == 1789:
        return hit(r"^M - F .*?drop one ([+0-9.e-]+)")
    if n == 2035:
        return hit(r"^savings .*? ([+0-9.e-]+)$")
    if n == 1954:
        return hit(r"Near neighbour:.*? near on (\d+) days")
    if n == 2222:
        payload, _ = json.JSONDecoder().raw_decode(text[text.index("{") :])
        return payload["H1_primary_blind"]["H1b_ipi_group_vs_small"]["p_perm"]
    if n == 2903:
        return hit(r"^slower, upper end: below 0 in (\d+) of 12 seas")
    if n == 1255:
        return hit(r"pace, r: ([+-][0-9.]+)")
    if n == 2239:
        return float(next(line for line in text.splitlines() if line.startswith("first base apart shift total")).split()[12]) * 100
    if n == 2576:
        return float(next(line for line in text.splitlines() if line.startswith("equal ")).split()[6])
    if n == 2577:
        return float(next(line for line in text.splitlines() if re.match(r"^later\s+\d", line)).split()[-1])
    if n == 2620:
        return hit(r"ble384: swing ([0-9.]+)")
    if n == 2443:
        return hit(r"P1_v_sq\s+:.*?diff=([+-][0-9.]+)")
    if n == 1999:
        return hit(r"movement now: ([+-][0-9.]+)")
    if n == 1977:
        return hit(r"M2 12.42 h\s+([+-][0-9.]+)")
    raise ValueError(n)


# Decision rows count the same threshold crossing. For the other rows
# count absolute changes at least as large as observed.
# Rank 1 = most extreme in the failure direction or by absolute displacement.
# Tie ranges include the real estimate; zero matched draws mean no rank.
def report():
    import csv

    labels = {
        1731: "Upper endpoint after removing two heavy days: zero enters the equal-day interval.",
        1782: "JAX511 and HAT501 screen using #2069 as a proxy. Tilt five misses at least one condition. The fitted test remains inconclusive.",
        1789: "3 May alone; no CHB alternative for a full mask. Worst remaining date omission.",
        1954: "Legacy spacing arm only: fewer than twenty near-neighbour days. Corrected verdict unchanged.",
        2035: "3 May alone; no CHB alternative for a full mask. One of four tracks matches and has high clicks.",
        2069: "No longer a decision change. No controls run for the revised pace estimate.",
        2222: "H1b permutation probability exceeds 0.05; five draws cannot resolve fragility.",
        2721: "No direction omission in test 3. The allowed range is unchanged.",
        2722: "No direction omission in test 3. The simulated fall check is unchanged.",
        2903: "All twelve seas stay below zero in the upper slow-loss check; simulated slopes fixed.",
        2576: "Percent saved over equal weights. Match the combined source-row deletion.",
        2613: "Previous unmatched mask superseded. No control draws for the revised estimate.",
        1255: "Pace correlation in the main table, not a selected time bin.",
        2239: "First-panel overlap excess in percentage points.",
        2620: "First-season Blake swing in metres; comparator only, not the tag result.",
        1152: "No alternative single recorder-day removes 22–32 onset decisions.",
        1999: "Approach per kilometre of gap, metres per second.",
        2443: "Corrected speed comparison, not the original double projection.",
        2577: "Later bearing-reversal forecast gain.",
        1977: "Original course table, not the range-corrected analysis. 2019–2020 M2 component.",
    }
    no_draw = {1152: (-0.000566, -0.000708)}
    tests = {
        1731: lambda v: v >= 0,
        1782: lambda v: v <= 0,
        1789: lambda v: v <= 0,
        2035: lambda v: v <= 0,
        1954: lambda v: v < 20,
        2222: lambda v: v >= 0.05,
        2903: lambda v: v == 12,
    }
    root = Path(__file__).parent
    output = []
    for n, mode in MODES.items():

        def actual(s):
            text = (root / "runs" / f"{n}-{s}.txt").read_text()
            return measured(n, text.split("$ python3 -I corrected-replay/")[-1] if n == 2443 else text)

        pub, real = no_draw[n] if n in no_draw else (actual("all"), actual(mode))
        completed = []
        for j in (CP / str(n)).glob("*.json"):
            details = json.loads(j.read_text())
            if has_primary(n, j, details["rc"]):
                completed.append((j, details))
        vals = [measured(n, j.with_suffix(".txt").read_text()) for j, d in completed]
        if n == 1782:
            turns = sum("missed" in next(x for x in j.with_suffix(".txt").read_text().splitlines() if "wrong, tilt 5 " in x) for j, d in completed)
        elif n in tests:
            turns = sum(map(tests[n], vals))
        else:
            turns = sum(abs(v - pub) >= abs(real - pub) - 1e-12 for v in vals)

        def size(x):
            if n in (1782, 1789, 1954, 2035):
                return -x
            return x if n in tests else abs(x - pub)

        lo = 1 + sum(size(v) > size(real) + 1e-12 for v in vals)
        hi = lo + sum(abs(size(v) - size(real)) <= 1e-12 for v in vals)
        rank = ((str(lo) if lo == hi else f"{lo}–{hi}") + f"/{1 + len(vals)}") if vals else ""
        call = "cannot tell" if len(vals) < 10 else "ours" if 10 * turns <= len(vals) else "fragile"
        note = labels[n]
        if any(d["method"] == "single-day fallback" for j, d in completed):
            note += " Single days: no eligible complete block."
        partial = sum(d["rc"] != 0 for j, d in completed)
        if partial:
            note += f" {partial} secondary consecutive-date checks failed after scoring."
        output.append([n, mode, len(vals), turns if vals else "", rank, call, f"{real:.9g}", f"{pub:.9g}", note])
    # Preserve the original twenty-study inventory. Old axis-mask non-results
    # do not provide control draws or ranks for the measured mask.
    for n in (2069, 2721, 2722, 2613):
        output.append([n, "directions", 0, "", "", "cannot tell", "", "", labels[n]])
    with (root / "studies-control.csv").open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow("number,step,draws,turned,rank,call,real_value,published_value,sentence".split(","))
        wr.writerows(output)
    for r in output:
        print(*r[:8])


def may3():
    """Inspect the original #2035 scored cases, not all tracks heard that day."""
    import re

    rows = list(w.rows(BASE / "experiments/adeon/vertical-forecasts.csv"))
    scored = list(w.rows(BASE / "cache/2035/all/directions.csv"))
    # depth-yield/score.py:47,181: B is a source CSV line number, not a whale.
    focal = [rows[int(r["B"]) - 2] for r in scored if r["day"] == "20200503"]
    pace = {(r["recording"], r["whale"]): float(r["pace"]) for r in w.rows(BASE / "experiments/adeon/pace-ranged-2018-2020.csv")}
    active = {(r["recording"], r["whale"], int(r["minute"])) for r in w.rows(w.WM / "minutes/BLE2019-705.csv.gz") if int(r["clicks"])}
    own = [r for r in w.rows(w.WM / "whales/BLE2019-705.csv.gz") if r["recording"].startswith("20200503") and r["interval"]]
    matches = []
    for x in focal:
        name = x["recording"].removesuffix(".flac")
        stamp = name.split(".")[1]
        minute = (int(x["second"]) - 36) // 60
        for y in own:
            if y["recording"] != stamp or (stamp, y["whale"], minute) not in active:
                continue
            if abs(pace[name, x["whale"]] / float(y["interval"]) - 1) > 0.02:
                continue
            if sum(f == name and abs(v / float(y["interval"]) - 1) <= 0.02 for (f, _), v in pace.items()) != 1:
                continue
            matches.append((name, x["whale"], y["whale"], y["low"], y["uneven"], y["pulses"]))
    print("ordered cases", len(focal), "reciprocal matches", [m for m in matches if sum(k[:2] == m[:2] for k in matches) == 1])
    # The paper gives each date equal weight; score.py:116–121 prints every term.
    log = (Path(__file__).parent / "runs/2035-all.txt").read_text()
    daily = {s.split()[0]: float(s.split()[-1]) for s in log.splitlines() if re.match(r"^2020[0-9]{4} [0-9]+ ", s)}
    for day in daily:
        print("without", day, "half-difference U−F", round((sum(daily.values()) - daily[day]) / (len(daily) - 1), 8))


if __name__ == "__main__":
    if sys.argv[1:] == ["may3"]:
        may3()
        sys.exit()
    if sys.argv[1:] == ["report"]:
        report()
        sys.exit()
    os.environ.update(
        PATH=str(BASE / ".venv/bin") + ":" + os.environ["PATH"],
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
        VECLIB_MAXIMUM_THREADS="1",
        NUMBA_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        PYTHONHASHSEED="0",
        PYTHONDONTWRITEBYTECODE="1",
    )
    CP.mkdir(exist_ok=True)
    for part in ("experiments", "rawpins", "corrected-replay"):
        if not (CP / part).exists():
            subprocess.run(["cp", "-cR" if sys.platform == "darwin" else "-R", BASE / part, CP / part], check=True)
    files, dates = w.index_files()
    led = {m: json.loads((BASE.parent / ("touched-" + m) / "ledger.json").read_text()) for m in ("days", "directions", "both")}
    for n in list(map(int, sys.argv[1:])) or MODES:
        run(n)
    if not sys.argv[1:]:
        report()
