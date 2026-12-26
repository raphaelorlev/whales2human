"""Calls of any rhythm at Blake Escarpment: rows of 5 to 14 clicks from one direction that stand alone. Nothing is asked of their rhythm, and the rule is the same if time runs backwards.

python3 calls.py find OUT.csv JOBS FROM TO KEPT[,KEPT2]         rows in recordings from FROM to TO (YYYYMMDD). KEPT is what hear.py of T-3099 kept
python3 calls.py turned OUT.csv JOBS FROM TO KEPT[,KEPT2]       the same with time running backwards. It should find the same rows
python3 calls.py company OUT.csv JOBS FROM TO KEPT[,KEPT2]      after the score: clicks from there more than 8 dB fainter than the middle of the row may stand beside it
python3 calls.py pulses FOUND.csv LISTS OUT.csv JOBS            the pulse test on their clicks, and on the first five alone. LISTS: hear.py list and listen.py files, with a comma
python3 calls.py planted CODAS.csv CALLS.csv JOBS FROM TO KEPT  would calls of other whales be found as well? Real ones of Dominica and of here, put among the clicks at random moments
python3 calls.py score CALLS.csv CODAS.csv                      the planned score. CODAS.csv is DominicaCodas.csv (S01)"""

import collections
import csv
import datetime
import hashlib
import json
import multiprocessing
import os
import pathlib
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("whale-minutes", "adeon", "", "adeon-onsets")]

SAME, STEP, LOUD, SPREAD = (
    4.5,
    8.0,
    16.0,
    4.0,
)  # degrees around the middle, dB a click may be fainter than the middle, dB of the middle over the background, SD in dB
GAP, ALONE, CLICKS = 0.5, 1.5, (5, 14)  # s from click to click, s without any click from there before and after, number of clicks
RATE, TWIN = 16000, ("BLE2018-384", "20191028T143956Z")  # from then on BLE2019-705 lay 90 m away
LONG, EVEN, FEW, SEED = (
    1.4,
    0.12,
    3,
    20261226,
)  # the two calls of Dominica: how much longer the first two gaps are, SD over mean of an even call. Calls that an encounter needs
DOMINICA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


# ---------------------------------------------------------------- rows


def merged(t, u):
    """Later pulses and near reflections of a click come from its direction at once (adeon_codas.clicks of T-1524)"""
    import adeon_codas

    keep, recent = [], []
    for i in range(len(t)):
        recent = [j for j in recent if t[i] - t[j] < adeon_codas.MERGE]
        if not any(u[i] @ u[j] >= np.cos(np.radians(adeon_codas.SAME)) for j in recent):
            keep.append(i)
            recent.append(i)
    return np.array(keep, int)


def rows_of(t, level, u, end, company=False):
    """Lists of click numbers. A row can be found from any of its clicks, so it does not matter which way time runs. company: clicks from there that are too faint for the row may stand beside it"""
    out, seen, near = [], set(), np.cos(np.radians(SAME))
    for i in np.flatnonzero(level >= LOUD - STEP):
        if i in seen:
            continue
        m, mid, own = u[i], level[i], None
        lo, hi = np.searchsorted(t, [t[i] - CLICKS[1] * GAP, t[i] + CLICKS[1] * GAP])
        for _ in range(8):  # the middle of the row, until it stays
            k = np.arange(lo, hi)
            k = k[(u[k] @ m > near) & (level[k] >= mid - STEP)]
            if i not in k:
                own = None
                break
            at, wide = int(np.searchsorted(k, i)), np.diff(t[k]) > GAP
            left, right = np.flatnonzero(wide[:at]), np.flatnonzero(wide[at:])
            new = k[(left[-1] + 1 if len(left) else 0) : (at + right[0] + 1 if len(right) else len(k))]
            if own is not None and np.array_equal(new, own):
                break
            own = new
            if len(own) > CLICKS[1]:
                break
            m, mid = np.median(u[own], 0), np.median(level[own])
            m = m / np.linalg.norm(m)
        else:
            own = None
        if own is None:
            continue
        seen.update(own.tolist())
        if not CLICKS[0] <= len(own) <= CLICKS[1] or mid < LOUD or level[own].std() >= SPREAD:
            continue
        a, z = t[own[0]], t[own[-1]]
        others = np.flatnonzero((t >= a - ALONE) & (t <= z + ALONE) & (u @ m > near) & (not company or level >= mid - STEP))
        if a >= ALONE and z <= end - ALONE and np.isin(others[(t[others] < a) | (t[others] > z)], own).all():
            out.append(own)
    return out


def clicks_of(path):
    """Time, loudness and direction of the clicks of a recording, or nothing if the array does not fit"""
    import listen
    import tables
    from listen import lander

    recorder, recording = path.parent.name, path.stem.split(".")[1]
    cal = listen.array(recorder, recording)
    with np.load(path) as z:
        d, end = z["d"], float(len(z["noise"]))
    if not CLICKS[0] <= len(d) <= listen.MOST or not tables.fit(d, cal) >= 70:
        return None
    c, u = lander.directions(d, cal, 0)
    k = merged(c[:, 0].astype(float), u)
    return c[k, 0].astype(float), c[k, 1].astype(float), u[k], end, cal


def find_one(job):
    import adeon_codas
    import tables
    from listen import lander

    path, turned, company = job
    got = clicks_of(path)
    if got is None or len(got[0]) < CLICKS[0]:
        return []
    t, level, u, end, cal = got
    if turned:
        found = [np.sort(len(t) - 1 - r) for r in rows_of(end - t[::-1], level[::-1], u[::-1], end, company)]
    else:
        found = rows_of(t, level, u, end, company)
    table, out = np.column_stack([t, level, np.zeros((len(t), 2)), u]), []
    for r in found:
        m = np.median(u[r], 0)
        (az,), (el,) = lander.azel((m / np.linalg.norm(m))[None], cal["up"])
        copy = adeon_codas.copy_of(table, r)
        about = len(r), f"{np.median(level[r]):.1f}", f"{tables.compass(az):.1f}", f"{el:.1f}", "" if copy is None else f"{copy:.3f}"
        out.append((path.parent.name, path.stem.split(".")[1], f"{t[r[0]]:.3f}", *about, " ".join(f"{v:.4f}" for v in t[r])))
    return sorted(out, key=lambda r: float(r[2]))


def files_of(kept, first, last):
    files = [q for f in kept.split(",") for q in sorted(pathlib.Path(f).glob("*/*Z.npz")) if first <= q.stem.split(".")[1][:8] <= last]
    return [q for q in files if not (q.parent.name == TWIN[0] and q.stem.split(".")[1] >= TWIN[1])]


def write(path, head, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head.split())
        w.writerows(rows)


def find(out, jobs, first, last, kept, turned=False, company=False):
    files = files_of(kept, first, last)
    with multiprocessing.Pool(int(jobs)) as pool:
        rows = [r for some in pool.imap(find_one, [(q, turned, company) for q in files], chunksize=8) for r in some]
    write(out, "recorder recording second clicks loud bearing height copy times", rows)
    print(f"{len(files)} recordings, {len(rows)} rows in {len({r[:2] for r in rows})} of them, {sum(r[7] != '' for r in rows)} are echoes of others")


# ---------------------------------------------------------------- pulses


def pulses_one(job):
    import length
    import listen
    from scipy import signal

    parts, rows = job
    x, _ = listen.sound(parts)
    y, out = np.stack([signal.sosfiltfilt(length.SOS, h).astype("f4") for h in x]), []

    def clear(t):
        c = length.cepstra(y, t)
        s, height, ok = length.spacing(np.stack([c[0::2].mean(0), c[1::2].mean(0)]).astype(float))
        return f"{s:.3f}", f"{height:.1f}", int(ok)

    for r in rows:
        t = np.array(r["times"].split(), float)
        t = t[(t * RATE > 110) & (t * RATE < x.shape[1] - 400)]
        if len(t) >= 5:
            out.append((*(r[k] for k in ("recorder", "recording", "second", "clicks", "loud", "bearing", "height")), *clear(t), clear(t[:5])[2], r["times"]))
    return out


def pulses(found, lists, out, jobs):
    parts, by = {}, collections.defaultdict(list)
    for name in lists.split(","):
        some = json.loads(pathlib.Path(name).read_text())
        parts |= {(r, n.split(".")[1]): p for r, n, p in (some["take"] if isinstance(some, dict) else some)}
    with open(found) as f:
        for r in csv.DictReader(f):
            if not r["copy"]:
                by[r["recorder"], r["recording"]].append(r)
    with multiprocessing.Pool(int(jobs)) as pool:
        rows = [r for some in pool.imap(pulses_one, [(parts[k], v) for k, v in sorted(by.items())]) for r in some]
    write(out, "recorder recording second clicks loud bearing height spacing peak clear clear_five times", rows)
    print(f"{len(by)} recordings heard again, {len(rows)} rows, {sum(r[9] for r in rows)} with clear pulses")


# ---------------------------------------------------------------- score


def dominica(path):
    """The calls of five clicks and more of the two clans, by day"""
    data = pathlib.Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != DOMINICA:
        sys.exit(f"{path}: not the table of S01")
    out = collections.defaultdict(list)
    for r in csv.DictReader(data.decode("utf-8-sig").splitlines()):
        g = np.array([float(r[f"ICI{i}"]) for i in range(1, 10)])
        g = g[g > 0]
        if int(r["nClicks"]) >= CLICKS[0] and len(g) == int(r["nClicks"]) - 1:
            out[r["Clan"]].append((r["Date"], g))
    return out


late = lambda g: g.argmax() == len(g) - 1  # the last gap is the longest
early = lambda g: g.argmax() == 0  # the first one is
two_three = lambda g: len(g) == 4 and min(g[:2]) >= LONG * max(g[2:])  # 1+1+3
even_five = lambda g: len(g) == 4 and g.std() / g.mean() < EVEN  # 5R
either = lambda g: two_three(g) or even_five(g)


def encounters(rows):
    """Recordings less than six hours apart: a number for each row, and its gaps"""
    when = lambda r: datetime.datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ").timestamp()
    out, last, n = [], -np.inf, -1
    for r in sorted(rows, key=when):
        n += when(r) - last >= 6 * 3600
        last = when(r)
        out.append((n, np.diff(np.array(r["times"].split(), float)), r["clear"] == "1"))
    return out


def by_unit(calls, measure):
    """The mean of a measure in each encounter or day. Each counts the same"""
    some = collections.defaultdict(list)
    for k, g in calls:
        some[k].append(measure(g))
    return np.array([np.mean(v) for v in some.values()])


def interval(x, y=None):
    """Mean of x, less that of y if there is one, and its 95% interval by Student's t (Welch)"""
    from scipy.stats import t as student

    part = [v.var(ddof=1) / len(v) for v in (x, y) if v is not None]
    free = sum(part) ** 2 / sum(p**2 / (len(v) - 1) for p, v in zip(part, (x, y), strict=False)) if sum(part) else len(x) - 1
    m, half = x.mean() - (0 if y is None else y.mean()), student.ppf(0.975, free) * np.sqrt(sum(part))
    return m, m - half, m + half


say = lambda v: f"{100 * v[0]:.0f}% ({100 * v[1]:.0f} to {100 * v[2]:.0f})"
points = lambda v: f"{100 * v[0]:+.0f} points ({100 * v[1]:+.0f} to {100 * v[2]:+.0f})"


def score(calls, codas):
    from scipy.stats import beta

    with open(calls) as f:
        every = encounters(list(csv.DictReader(f)))
    size = collections.Counter(k for k, _, clear in every if clear)
    print(
        f"{len(every)} rows that stand alone, {sum(size.values())} with clear pulses, in {len(size)} encounters. {sum(n >= FEW for n in size.values())} encounters have {FEW} or more and count"
    )
    every = [v for v in every if size[v[0]] >= FEW]
    here = [(k, g) for k, g, clear in every if clear]
    sets = {"Blake Escarpment": here} | {f"Dominica, clan {c}": v for c, v in sorted(dominica(codas).items())}
    print("Every encounter counts the same, and every day off Dominica")
    excess = {}
    for name, some in sets.items():
        print(f"{name}: {len(some)} calls of five clicks and more, {len({k for k, _ in some})} {'encounters' if some is here else 'days'}")
        for word, measure in (
            ("the last gap is the longest", late),
            ("the first one is", early),
            ("by chance", lambda g: 1 / len(g)),
            ("five clicks, 1+1+3", two_three),
            ("five clicks, even", even_five),
        ):
            print(f"  {word}: {say(interval(by_unit(some, measure)))}, of all calls together {100 * np.mean([measure(g) for _, g in some]):.0f}%")
        excess[name] = by_unit(some, lambda g: late(g) - 1 / len(g))
    enough = len(here) >= 40 and len({k for k, _ in here}) >= 8
    chance, first = interval(excess["Blake Escarpment"]), interval(by_unit(here, lambda g: float(late(g)) - early(g)))
    print(f"QUESTION 1. Last gap longest, more often than by chance: {points(chance)}; more often than the first: {points(first)}")
    print(
        "READING 1:",
        "too few calls"
        if not enough
        else "calls end late, also if nobody asks for it"
        if min(chance[1], first[1]) > 0
        else "they do not"
        if max(chance[2], first[2]) < 0
        else "cannot tell",
    )
    for name in list(sets)[1:]:
        d = interval(excess["Blake Escarpment"], excess[name])
        print(f"  against {name}: {points(d)} ->", "too few calls" if not enough else "more often" if d[1] > 0 else "less often" if d[2] < 0 else "cannot tell")

    # question 2: five clicks pass the pulse test less often. So every row of the two kinds counts here, with clear pulses or without, and of the others only those with clear pulses
    known = {k for k, _ in here}
    of = [(k, g) for k, g, clear in every if k in known and (clear or either(g))]
    share = by_unit(of, either)
    top = max(interval(share)[2], beta.ppf(0.975, share.sum() + 1, len(share) - share.sum()))  # the second is the law for one call drawn from each encounter
    k = sum(either(g) for _, g in of)
    print(
        f"QUESTION 2. Rows of the two kinds, clear or not: {k}, beside {len(of) - k} other calls with clear pulses. Of the two kinds at most: {100 * share.mean():.0f}%, upper end {100 * min(top, 1):.0f}%"
    )
    low = {name: interval(by_unit(some, either)) for name, some in sets.items() if some is not here}
    print("  in the clans: " + ", ".join(f"{name[10:]} {say(v)}" for name, v in low.items()))
    print(
        "READING 2:",
        "too few calls"
        if not enough
        else "the two commonest calls of Dominica are rarer here than there"
        if top < min(v[1] for v in low.values())
        else "cannot tell",
    )
    for word, use in (
        ("without the largest encounter", lambda k, g: k != collections.Counter(k for k, _ in here).most_common(1)[0][0]),
        ("mean gap 60 to 250 ms only", lambda k, g: 0.06 <= g.mean() <= 0.25),
    ):
        some = [(k, g) for k, g in here if use(k, g)]
        print(
            f"No vote, {word}: {len(some)} calls, last gap longest {say(interval(by_unit(some, late)))}, first {say(interval(by_unit(some, early)))}, by chance {100 * by_unit(some, lambda g: 1 / len(g)).mean():.0f}%"
        )


# ---------------------------------------------------------------- would other calls be found?


def planted_one(job):
    path, calls, seed = job
    got = clicks_of(path)
    if got is None or got[3] < 60:
        return []
    t, level, u, end, _ = got
    rng, out = np.random.default_rng(seed), []
    for name, gaps, loud in calls:
        a = rng.uniform(ALONE + 1, end - ALONE - 1 - sum(gaps))
        way = np.array([np.cos(b := rng.uniform(0, 2 * np.pi)) * np.cos(h := np.radians(rng.uniform(10, 40))), np.sin(b) * np.cos(h), np.sin(h)])
        times = a + np.r_[0, np.cumsum(gaps)]
        more = way + rng.normal(0, np.radians(0.7), (len(times), 3))
        T, V, W = np.r_[t, times], np.r_[level, loud + rng.normal(0, 2, len(times))], np.r_[u, more / np.linalg.norm(more, axis=1)[:, None]]
        k = np.argsort(T, kind="stable")
        found = [T[k][r] for r in rows_of(T[k], V[k], W[k], end)]
        out.append((name, any(len(f) == len(times) and np.allclose(f, times) for f in found)))
    return out


def planted(codas, calls, jobs, first, last, kept):
    rng = np.random.default_rng(SEED)
    with open(calls) as f:
        own = [r for r in csv.DictReader(f) if r["clear"] == "1"]
    loud = [float(r["loud"]) for r in own]
    sets = {f"clan {c}": [g for _, g in v] for c, v in dominica(codas).items()} | {"the open part": [np.diff(np.array(r["times"].split(), float)) for r in own]}
    files = files_of(kept, first, last)
    files = [files[i] for i in rng.permutation(len(files))[:400]]
    jobs_ = [(q, [(name, some[rng.integers(len(some))], loud[rng.integers(len(loud))]) for name, some in sets.items()], n) for n, q in enumerate(files)]
    with multiprocessing.Pool(int(jobs)) as pool:
        got = [r for some in pool.imap(planted_one, jobs_, chunksize=4) for r in some]
    for name in sets:
        v = [y for n, y in got if n == name]
        print(f"calls of {name}: {len(v)} planted, found {100 * np.mean(v):.0f}%")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    steps = {
        "find": (find, 5),
        "turned": (lambda *a: find(*a, True), 5),
        "company": (lambda *a: find(*a, False, True), 5),
        "pulses": (pulses, 4),
        "planted": (planted, 6),
        "score": (score, 2),
    }
    steps[step][0](*rest) if step in steps and len(rest) == steps[step][1] else sys.exit(__doc__)
