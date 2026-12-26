#!/usr/bin/env python3
"""Does a hunting whale shift its next click when the click of another whale reaches it?

  heard.py fetch FOLDER [--keep]    download the click tables of T-2986 (224 MB), check them against inputs.csv and keep what we use; --keep leaves them for second.py
  heard.py count FOLDER             how many whales, pair-minutes and days there are; no phase is computed
  heard.py gate  FOLDER [--worlds N] [--seed S] [--push MS] [--who all|nearest] [--lasting]   whales of different days side by side, with or without planted pushes
  heard.py score FOLDER             the planned score (plan.md): real pairs against the same pairs moved in time; writes pairs.csv.gz, recordings.csv.gz and encounters.csv to results/
  heard.py after FOLDER             the looks the plan names for the case that there is a push

gate never puts two whales of one recording together. Every rule stands in the constants below and in words in plan.md.
"""
import argparse, csv, gzip, hashlib, io, pathlib, urllib.request
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
RECORDERS = ("BLE2017-501", "BLE2018-508", "BLE2018-384", "BLE2019-705")   # one place off Florida, 868 m deep, three years
UNSEEN = RECORDERS[:2]                 # nobody looked at two whales at once there; T-1545 did on the other two, with another measure
TWICE = ("BLE2018-384", "20191028T143956Z")   # from then on a second recorder beside it heard the same whales
CLICKS = "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/"
TABLES = HERE.parent / "whale-minutes"
SNAPSHOT = "https://raw.githubusercontent.com/lemonleks/whales2human/ec3e8f423492d92fe9789ec87dec7933ad46bde9/experiments/whale-minutes/"
SOUND, FLOOR = 1500.0, 868.0           # m/s; m, depth of the recorder
FIT, HEARD = 70, 30                    # % of loud clicks that fit the array; clicks a whale needs in a minute
EVEN, LIMITS = 0.25, (0.2, 2.5)        # a click is on the beat if within a quarter of a beat of the expected moment; a beat lasts 0.2 to 2.5 s
BRIDGE, MEMORY = 3, 7                  # up to two missing clicks are bridged; the beat is the median of the last seven intervals
JUMP = 0.5                             # a change of more than 50% is a mistake of the table, not a change of pace
FEW, CLIP = 10, 1.5                    # changes of B that must be left in a pair-minute; changes are cut at 1.5 robust SD
CALM, LEAST, TURNS = 15.0, 0.5, 0.10   # ms: no minute counts as steadier than this; the phases must spread over the cycle (smaller eigenvalue of cosine and sine, per click)
APART, OLD = 15.0, 5                   # degrees of bearing between the two; a distance may be up to 5 minutes old or young
CLOSE = 0.015                          # s: near a click of A at the recorder, B's click is not used
ECHO = (1 / 3, 0.010, 6.0)             # an echo: a third of the clicks at one lag within 10 ms, with a drift of up to 6 ms/s
LAGS = 6                               # clicks over which the changes of one whale hang together
ALIKE = 1.1                            # beats are alike if the longer is less than 1.1 times the shorter
SLIDES = np.r_[0.0, [s * d for d in np.arange(5, 60.1, 2.5) for s in (1, -1)]]   # s: A is moved by this inside the recording; 0 is the real moment
SETS = 20000                           # sets by chance for the planned score (4,000 for the gate)
GAIN = {"all": 0.50, "nearest": 0.38}  # estimate for each squared ms of a push made at the whale: a little below the mean of the gate, so that the limit holds in every planted set
EXTRA = 0.0                            # s: "after" adds this to the delay
WRONG, DRIFT = 0.15, 1.0               # planted pushes only: our distances are off by 15%, and the whales swim at 1 m/s, since the minute of their place and within the minute


# ---------------------------------------------------------------- one whale
def follow(t):
    """Walk along one whale's clicks from beat to beat. Returns the clicks kept and how many beats each lies after the one before (0: a new run)."""
    t = t.tolist(); keep, step, i, N = [], [], 0, len(t)
    while i + 3 < N:
        x = sorted((t[i + 1] - t[i], t[i + 2] - t[i + 1], t[i + 3] - t[i + 2])); m = x[1]
        if not (LIMITS[0] < m < LIMITS[1] and x[0] > (1 - EVEN) * m and x[2] < (1 + EVEN) * m): i += 1; continue
        keep.append(i); step.append(0); last, j, recent = t[i], i + 1, [m]
        while True:
            m = sorted(recent)[len(recent) // 2]; found = None
            for n in range(1, BRIDGE + 1):
                best = EVEN * m
                while j < N and t[j] < last + n * m - EVEN * m: j += 1
                k = j
                while k < N and t[k] <= last + n * m + EVEN * m:
                    if abs(t[k] - last - n * m) < best: best, found = abs(t[k] - last - n * m), k
                    k += 1
                if found is not None: break
            if found is None: break
            recent = (recent + [(t[found] - last) / n])[-MEMORY:]; keep.append(found); step.append(n); last, j = t[found], found + 1
        i = max(keep[-1], i + 1)
    return np.array(keep, int), np.array(step, int)


class Whale:
    def __init__(self, t, bearing, places):
        self.raw, self.at, self.age, self.bearing = t, {}, {}, {}; minute = (t // 60).astype(int)
        for m in np.unique(minute):
            k = minute == m
            if k.sum() < HEARD: continue
            a = np.angle(np.exp(1j * np.radians(bearing[k])).mean()); self.bearing[m] = a; near = min(places, key=lambda p: (abs(p[0] - m), p[0]), default=None)
            if near is not None and abs(near[0] - m) <= OLD: self.at[m] = np.array([near[1] * np.cos(a), near[1] * np.sin(a), near[2]]); self.age[m] = abs(near[0] - m)
        k, n = follow(t); self.set(t[k], n)

    def set(self, t, n):
        """t: clicks on the beat; n: beats since the one before, 0 for the first of a run."""
        self.t, self.n, self.minutes = t, n, {}
        if len(t) < 3: self.beats, self.beat, self.all = np.zeros(0), np.zeros(0), self.raw; return
        x, m = np.diff(t), n[1:]                                      # beats: every beat of a run, the missing ones filled in evenly; beat: its length, nan where a run ends
        parts = [t[i] + x[i] * np.arange(m[i]) / m[i] if m[i] else t[i:i + 1] for i in range(len(x))]; lengths = [np.full(max(q, 1), v / q if q else np.nan) for v, q in zip(x, m)]
        self.beats, self.beat = np.r_[np.concatenate(parts), t[-1]], np.r_[np.concatenate(lengths), np.nan]; self.all = np.union1d(self.raw, self.beats)
        place = np.cumsum(np.where(n == 0, 100, n)); k = np.flatnonzero((m[1:] == 1) & (m[:-1] == 1)) + 1; change = np.log(x[k] / x[k - 1]); ok = np.abs(change) < np.log(1 + JUMP); k, change = k[ok], change[ok]; minute = (t[k] // 60).astype(int)
        for q in self.at:
            j, c = k[minute == q], change[minute == q]
            if len(j) < FEW: continue
            c = c - np.median(c); v = 1.4826 * np.median(np.abs(c)); beat = 1000 * np.median(x[j])
            if v <= 0: continue
            v = max(v, CALM / beat); whole = (np.abs(c / v) < CLIP).mean(); c = np.clip(c / v, -CLIP, CLIP); c -= c.mean()
            self.minutes[q] = j, place[j], c, max((c ** 2).mean(), LEAST), v * beat / whole   # clicks, their number on the beat, changes in units of v, their variance, the push in ms that moves them by 1


def way(a, b):
    """Metres between A and B, and how much later than at the recorder A's click counts for B, in recorder time."""
    r = np.array([0, 0, FLOOR]); d = np.linalg.norm(a - b); return d, (d + np.linalg.norm(b - r) - np.linalg.norm(a - r)) / SOUND


# ---------------------------------------------------------------- two whales
def near(x, a):
    """Distance from each x to the nearest of the sorted times a."""
    i = np.searchsorted(a, x); return np.minimum(np.abs(x - a[np.clip(i - 1, 0, len(a) - 1)]), np.abs(a[np.clip(i, 0, len(a) - 1)] - x))


def echo(a, b):
    """Does one of the two trains follow the other at one lag, or at one that drifts evenly?"""
    for p, q in ((a, b), (b, a)):
        i = np.searchsorted(p, q, "right") - 1; q = q[i >= 0]; lag = q - p[i[i >= 0]]
        if len(q) < FEW: continue
        for d in np.arange(-ECHO[2], ECHO[2] + .1, .5) / 1000:
            s = np.sort(lag - d * (q - q[0]))
            if (np.searchsorted(s, s + ECHO[1], "right") - np.arange(len(s))).max() >= ECHO[0] * len(s): return True
    return False


def together(A, B): return [m for m in B.minutes if m in A.at and abs(np.angle(np.exp(1j * (A.bearing[m] - B.bearing[m])))) >= np.radians(APART)]


def pair(A, B, rho):
    """For every minute of B with A: distance, for every slide the score and its weight (nan where it cannot be told), and how far apart the two beats are (log of the ratio)."""
    def beat(W, m): x = W.beat[W.beats // 60 == m]; x = x[np.isfinite(x)]; return np.median(x) if len(x) else np.nan
    out = []
    for m in together(A, B):
        k, place, c, var, unit = B.minutes[m]; d, late = way(A.at[m], B.at[m]); late += EXTRA; a = A.beats; cut = lambda t: t[np.searchsorted(t, 60 * m):np.searchsorted(t, 60 * m + 60)]
        if not len(a) or echo(cut(a), cut(B.t)): continue
        three = np.stack([B.t[k - 1], B.t[k], B.t[k + 1]]); free = (near(three, A.all) > CLOSE).all(0); c, place, three = c[free], place[free], three[:, free]
        if len(c) < FEW: continue
        clear = (near(three[:, :, None] - SLIDES, A.all) > CLOSE).all(0)
        def phase(click):
            t = click[:, None] - late - SLIDES; j = np.searchsorted(a, t, "right") - 1; ok = j >= 0; j = np.maximum(j, 0); ok &= np.isfinite(A.beat[j]) & (t - a[j] < A.beat[j]); return np.where(ok, 2 * np.pi * (t - a[j]) / A.beat[j], 0), ok
        (f, ok), (g, too) = phase(three[1]), phase(three[0]); ok &= too & clear; n = ok.sum(0).astype(float)      # a push at a click makes this interval longer and the last one not: the change follows the difference of the two
        with np.errstate(all="ignore"):
            y, C, S = (np.where(ok, v - np.where(ok, v, 0).sum(0) / n, 0) for v in (np.broadcast_to(c[:, None], ok.shape), np.cos(f) - np.cos(g), np.sin(f) - np.sin(g)))
            cc, ss, cs, yc, ys = (C * C).sum(0), (S * S).sum(0), (C * S).sum(0), (y * C).sum(0), (y * S).sum(0); expected = cc + ss
            for g in range(1, LAGS + 1):
                q = np.searchsorted(place, place + g); i = np.flatnonzero((q < len(place)) & (place[np.minimum(q, len(place) - 1)] == place + g)); expected = expected + 2 * rho[g] * (C[i] * C[q[i]] + S[i] * S[q[i]]).sum(0)
            low = (cc + ss) / 2 - np.sqrt(((cc - ss) / 2) ** 2 + cs ** 2); good = (n >= FEW) & (low >= TURNS * n)
            s = np.where(good, ((yc ** 2 + ys ** 2) / var - expected) / var / unit ** 2, np.nan); w = np.where(good, (cc ** 2 + ss ** 2 + 2 * cs ** 2) / 2 / var ** 2 / unit ** 4, np.nan)
        if np.isfinite(s[0]): out.append((m, d, s, w, abs(np.log(beat(A, m) / beat(B, m)))))
    return out


# ---------------------------------------------------------------- recordings
def checked_input(folder, key, pins, url=None):
    """Use the scored revision. A changing checkout must not change the inputs."""
    digest = pins[key]
    if url is None:
        local = TABLES / key
        if local.is_file() and hashlib.sha256(local.read_bytes()).hexdigest() == digest:
            return local
        url = SNAPSHOT + key
    path = folder / key
    if path.exists():
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=300) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit(f"{key}: not the file in inputs.csv")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as f:
            f.write(data)
    return path


def fetch(folder, name, pins, keep):
    import duckdb
    def get(key, url=None):
        return checked_input(folder, key, pins, url)
    rows = lambda path: csv.DictReader(io.StringIO((gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()).decode()))
    fit = {r["recording"] for r in rows(get(f"recordings/{name}.csv.gz")) if r["fit"] and float(r["fit"]) >= FIT}
    kind = {r["day"]: r["kind"] for r in rows(get("days.csv")) if r["recorder"] == name}; places = {}
    for r in rows(get(f"minutes/{name}.csv.gz")):
        if r["range"] and r["depth"]: places.setdefault(r["recording"], []).append((int(r["whale"]), int(r["minute"]), float(r["range"]), float(r["depth"])))
    table = get(f"{name}.parquet", CLICKS + f"{name}.parquet")
    d = duckdb.sql(f"select recording, second::double as t, bearing::double as b, whale::int as w from '{table}' where not echo and whale is not null order by recording, t").fetchnumpy()
    r = d["recording"]; cut = np.r_[0, np.flatnonzero(r[1:] != r[:-1]) + 1, len(r)]; out, names = {}, []
    for a, z in zip(cut[:-1], cut[1:]):
        rec = str(r[a])
        if rec not in fit or kind.get(rec[:8]) == "other" or rec not in places: continue
        i = len(names); names.append(rec); out[f"p{i}"] = np.array(places[rec], float); out[f"w{i}"] = np.asarray(d["w"][a:z]).astype("i2"); out[f"t{i}"] = np.asarray(d["t"][a:z]); out[f"b{i}"] = np.asarray(d["b"][a:z]).astype("f4")
    np.savez_compressed(folder / f"heard-{name}.npz", names=np.array(names), **out); print(f"{name}: {len(names)} recordings with a whale whose place is known", flush=True)
    if not keep: table.unlink()


def load(folder, recorders=RECORDERS):
    out, held = [], {tuple(r["path"].split("/")[-1].split(".")[:2]) for r in csv.DictReader(open(HERE.parent / "adeon-coupling-files.csv")) if r["split"] == "held"}
    codas = {(r["recorder"], r["recording"]) for r in csv.DictReader(open(HERE / "left-out.csv"))}
    for name in recorders:
        z = np.load(pathlib.Path(folder) / f"heard-{name}.npz")
        for i, rec in enumerate(z["names"]):
            if ("AMAR" + name.split("-")[1], str(rec)) in held or (name, str(rec)) in codas or (name == TWICE[0] and rec >= TWICE[1]): continue
            t, b, w, p, W = z[f"t{i}"], z[f"b{i}"], z[f"w{i}"], z[f"p{i}"], {}
            for n in np.unique(p[:, 0]).astype(int):
                k = w == n
                if k.sum() >= HEARD: W[n] = Whale(t[k], b[k], [tuple(q[1:]) for q in p if q[0] == n])
            W = {n: v for n, v in W.items() if v.at}
            if W: out.append((name, str(rec), W))
    return out


def hang(R):
    """For each recorder: mean product of two changes of one whale 0 to 6 clicks apart, over the mean square. Steady minutes count more, as they do in the score."""
    out = {}
    for name in {r[0] for r in R}:
        s, n = np.zeros(LAGS + 1), np.zeros(LAGS + 1)
        for x, _, W in R:
            for B in W.values() if x == name else ():
                for k, place, c, var, unit in B.minutes.values():
                    for g in range(LAGS + 1): q = np.searchsorted(place, place + g); i = np.flatnonzero((q < len(place)) & (place[np.minimum(q, len(place) - 1)] == place + g)); s[g] += (c[i] * c[q[i]]).sum() / var / (var * unit ** 2) ** 2; n[g] += len(i) / (var * unit ** 2) ** 2
        out[name] = s / n / (s[0] / n[0])
    return out


# ---------------------------------------------------------------- checks: whales of different days, planted pushes
def strangers(R, rng):
    """For each recording whales of other days at the same recorder, drawn until they give as many pair-minutes as its own whales do."""
    same = {x: [i for i, r in enumerate(R) if r[0] == x] for x in {r[0] for r in R}}; out = []
    for name, rec, W in R:
        need, have, those = sum(len(together(A, B)) for o, A in W.items() for n, B in W.items() if n != o), 0, {}
        for _ in range(400):
            if have >= need: break
            j = int(rng.choice(same[name]))
            if R[j][1][:8] == rec[:8]: continue
            o = list(R[j][2])[int(rng.integers(len(R[j][2])))]; A = R[j][2][o]; g = sum(len(together(A, B)) for B in W.values())
            if g and (j, o) not in those: those[j, o] = A; have += g
        out.append(those)
    return out


def pushed(B, others, size, who, lasting, rng):
    """B's clicks if every click of A that reaches it had moved its next one: by size x cos(phase of A at B - an angle of that pair). The true places are not the ones we know.
    lasting: the longer or shorter interval stays, instead of one click only."""
    def true(W, m, e, course, s): return W.at[m] * np.array([1 + WRONG * e, 1 + WRONG * e, 1]) + DRIFT * (60 * W.age[m] + s) * np.array([np.cos(course), np.sin(course), 0])      # s seconds after the middle of the minute
    eb, wb = rng.normal(), rng.uniform(0, 2 * np.pi); those = []
    for A in others:
        ea, wa, q = rng.normal(), rng.uniform(0, 2 * np.pi), rng.uniform(0, 2 * np.pi); w = {}
        for m in A.at:
            if m in B.at: (d, first), (_, last) = (way(true(A, m, ea, wa, s), true(B, m, eb, wb, s)) for s in (-30, 30)); w[m] = d, first, (last - first) / 60
        those.append((A.beats, A.beat, w, q))
    t, new, move, stay = B.t, B.t.copy(), 0.0, 0.0
    for k in range(len(t)):
        s = t[k] + move; m = int(t[k] // 60); new[k] = s; g = []
        for a, beat, w, q in those:
            if m not in w: continue
            u = s - w[m][1] - w[m][2] * (t[k] - 60 * m); j = int(np.searchsorted(a, u, "right")) - 1
            if j >= 0 and u - a[j] < beat[j]: g.append((w[m][0], np.cos(2 * np.pi * (u - a[j]) / beat[j] - q)))
        g = size / 1000 * (0 if not g else min(g)[1] if who == "nearest" else sum(v for _, v in g)); stay = stay + g if lasting else g; move += stay
    return new


def table(R, partner=None, push=0.0, who="all", lasting=False, rng=None):
    """All pair-minutes: recording, whale B, whale A, minute, distance, scores, weights, how far apart the beats are. partner: for each recording the whales put beside its own (none: its own whales)."""
    rho, rows = hang(R), []
    for i, (name, rec, W) in enumerate(R):
        for n, B in W.items():
            As = list(partner[i].items()) if partner is not None else [(o, A) for o, A in W.items() if o != n]
            if not As or not B.minutes: continue
            if push: old = B.t; B.set(pushed(B, [A for _, A in As], push, who, lasting, rng), B.n)
            rows += [(i, n, o, *r) for o, A in As for r in pair(A, B, rho[name])]
            if push: B.set(old, B.n)
    return rows


# ---------------------------------------------------------------- the score
def total(rows, rng, draws=4000):
    """Squared push in ms2 at the real moment less the mean of sets in which every recording has one random slide; their SD; share of sets at least as high."""
    if not rows: return np.nan, np.nan, np.nan, 0, np.nan
    rec = np.unique([r[0] for r in rows], return_inverse=True)[1]; s, w = (np.zeros((rec.max() + 1, len(SLIDES))) for _ in range(2))
    np.add.at(s, rec, np.nan_to_num(np.stack([r[5] for r in rows]))); np.add.at(w, rec, np.nan_to_num(np.stack([r[6] for r in rows])))
    top, bottom = np.zeros(draws), np.zeros(draws)
    for a, b in zip(s, w): d = rng.integers(0, len(SLIDES), draws); top += a[d]; bottom += b[d]
    luck, real = top / bottom, s[:, 0].sum() / w[:, 0].sum(); return real - luck.mean(), luck.std(), (1 + (luck >= real - 1e-9).sum()) / (1 + draws), len(rows), luck.mean()


def encounter(R, rows):
    """For every row the first day of its encounter: days with pairs that lie two days apart or less belong together."""
    day = np.array([f"{d[:4]}-{d[4:6]}-{d[6:8]}" for d in (R[r[0]][1] for r in rows)], "datetime64[D]"); days = np.unique(day)
    first = days[np.r_[0, np.flatnonzero(np.diff(days) > np.timedelta64(2, "D")) + 1]]; return first[np.searchsorted(first, day, "right") - 1].astype(str)


def views(R, rows):
    """The sets of pair-minutes that are scored."""
    met, w = encounter(R, rows), np.array([r[6][0] for r in rows]); names, k = np.unique(met, return_inverse=True); top = str(names[np.bincount(k, w).argmax()])
    return {"all": rows, "nearest": nearest(rows), "all, without the heaviest encounter": [r for r, d in zip(rows, met) if d != top], "all, without like beats": [r for r in rows if not r[7] < np.log(ALIKE)], "all, on 501 and 508": [r for r in rows if R[r[0]][0] in UNSEEN], "all, on 384 and 705": [r for r in rows if R[r[0]][0] not in UNSEEN]}, top


def nearest(rows):
    best = {}
    for r in rows:
        k = r[:2] + (r[3],)
        if k not in best or r[4] < best[k][4]: best[k] = r
    return list(best.values())


def line(name, rows, rng):
    e, sd, p, n, base = total(rows, rng, SETS); print(f"{name}: {n:,} pair-minutes, {e:+.3f} ms2, SD by chance {sd:.3f}, p {p:.4f}, at the slides {base:+.3f}", flush=True); return e, sd, p


def score(R, rng):
    rows = table(R); sets, top = views(R, rows); out = {k: line(k, v, rng) for k, v in sets.items()}; print("heaviest encounter from", top, "| whale-minutes", sum(len(B.minutes) for r in R for B in r[2].values()), "| recordings with a pair", len({r[0] for r in rows}), "| days", len({(R[r[0]][0], R[r[0]][1][:8]) for r in rows}))
    p = sorted((out[k][2], k) for k in GAIN); holm = {p[0][1]: min(1, 2 * p[0][0]), p[1][1]: min(1, max(2 * p[0][0], p[1][0]))}; print("corrected p", {k: round(float(v), 4) for k, v in holm.items()})
    for k, g in GAIN.items(): e, sd, _ = out[k]; print(f"limit, {k}: {np.sqrt(max(0, e + 1.645 * sd) / g):.2f} ms" + (" (the estimate is below -2 SD: the comparison is at fault, no limit)" if e < -2 * sd else ""))
    if min(holm.values()) <= .05: ok = max(out[k][2] for k in ("all", "all, without the heaviest encounter", "all, without like beats")) <= .05 and min(out[k][0] for k in ("all, on 501 and 508", "all, on 384 and 705")) > 0; print("reading:", "a push" if ok else "a lead, not shown")
    else: e, sd, _ = out["all"]; print("reading:", "not found, and a push of 2.2 ms is excluded" if e >= -2 * sd and max(0, e + 1.645 * sd) / GAIN["all"] < 2.2 ** 2 else "cannot tell")
    folder = HERE / "results"; folder.mkdir(exist_ok=True); met = by_encounter(R, rows); print(f"{len(met)} encounters; without one of them the estimate goes from {min(d[-1] for d in met):+.3f} to {max(d[-1] for d in met):+.3f} ms2")
    for x in RECORDERS: line(x, [r for r in rows if R[r[0]][0] == x], rng)
    with open(folder / "encounters.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(("first_day", "last_day", "recorders", "recordings", "pair_minutes", "share_of_weight", "estimate_ms2", "all_others_ms2")); w.writerows((*d[:5], f"{d[5]:.4f}", f"{d[6]:.3f}", f"{d[7]:.3f}") for d in met)
    with gzip.open(folder / "pairs.csv.gz", "wt", newline="") as f: w = csv.writer(f); w.writerow(("recorder", "recording", "whale_b", "whale_a", "minute", "metres", "score", "weight", "ratio_of_beats")); w.writerows((*R[i][:2], n, o, m, round(d), f"{x[0]:.6g}", f"{y[0]:.6g}", f"{np.exp(q):.3f}") for i, n, o, m, d, x, y, q in rows)
    with gzip.open(folder / "recordings.csv.gz", "wt", newline="") as f:
        w = csv.writer(f); w.writerow(("recorder", "recording", "pairs", "slide", "score", "weight"))
        for which, part in (("all", rows), ("nearest", sets["nearest"])):
            for i in sorted({r[0] for r in part}):
                x, y = (np.nan_to_num(np.stack([r[q] for r in part if r[0] == i])).sum(0) for q in (5, 6)); w.writerows((*R[i][:2], which, g, f"{a:.6g}", f"{b:.6g}") for g, a, b in zip(SLIDES, x, y))


def by_encounter(R, rows):
    """Each encounter alone and everything without it: the squared push at the real moment less the one of all slides together (no sets by chance)."""
    met = {}
    for r, d in zip(rows, encounter(R, rows)): met.setdefault(d, []).append(r)
    sums = {d: [np.nan_to_num(np.stack([r[q] for r in v])).sum(0) for q in (5, 6)] for d, v in met.items()}; whole = [sum(v[q] for v in sums.values()) for q in (0, 1)]; push = lambda x, w: x[0] / w[0] - x[1:].sum() / w[1:].sum(); last = lambda v: max(R[r[0]][1] for r in v)
    return [(d, f"{last(met[d])[:4]}-{last(met[d])[4:6]}-{last(met[d])[6:8]}", " ".join(sorted({R[r[0]][0] for r in met[d]})), len({r[0] for r in met[d]}), len(met[d]), w[0] / whole[1][0], push(x, w), push(whole[0] - x, whole[1] - w)) for d, (x, w) in sorted(sums.items())]


def after(R, rng):
    global EXTRA, CLOSE, APART
    for EXTRA in np.arange(-3, 3.01, .5): line(f"delay {EXTRA:+.1f} s", table(R), rng)
    EXTRA = 0.0; rows = table(R)
    for lo, hi in ((0, 1000), (1000, 2000), (2000, 3000), (3000, 4000), (4000, 1e9)): line(f"{lo} m or more apart, less than {hi:.0f}", [r for r in rows if lo <= r[4] < hi], rng)
    CLOSE = 0.030; line("30 ms in place of 15 ms", table(R), rng); CLOSE, APART = 0.015, 30.0; line("30 degrees in place of 15", table(R), rng); APART = 15.0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("what", choices=("fetch", "count", "gate", "score", "after")); p.add_argument("folder", type=pathlib.Path); p.add_argument("--keep", action="store_true")
    p.add_argument("--worlds", type=int, default=20); p.add_argument("--seed", type=int, default=1); p.add_argument("--push", type=float, default=0.0); p.add_argument("--who", default="all", choices=("all", "nearest")); p.add_argument("--lasting", action="store_true"); p.add_argument("--recorders", nargs="+", default=RECORDERS); a = p.parse_args()
    if a.what == "fetch":
        a.folder.mkdir(parents=True, exist_ok=True); pins = {r["file"]: r["sha256"] for r in csv.DictReader(open(HERE / "inputs.csv"))}
        for name in a.recorders: fetch(a.folder, name, pins, a.keep)
        return
    R = load(a.folder, a.recorders); rng = np.random.default_rng(a.seed)
    if a.what == "count":
        for x in a.recorders:
            days = {}                                                 # of one recorder
            for name, rec, W in R:
                if name == x: q = days.setdefault(rec[:8], [0, 0, 0, 0]); q[0] += 1; q[1] += len(W); q[2] += sum(len(B.minutes) for B in W.values()); q[3] += sum(len(together(A, B)) for o, A in W.items() for n, B in W.items() if n != o)
            print(x, "recordings, whales, whale-minutes, ordered pair-minutes:", np.sum(list(days.values()), 0).tolist(), "days with pairs", sum(v[3] > 0 for v in days.values()), {d: v[3] for d, v in sorted(days.items(), key=lambda v: -v[1][3])[:5]})
    if a.what == "gate":
        for _ in range(a.worlds):
            sets, top = views(R, table(R, strangers(R, rng), a.push, a.who, a.lasting, rng))
            for k, v in sets.items(): print(a.push, a.who + " lasting" * a.lasting, k, *(f"{x:.4f}" for x in total(v, rng)), top, sep="\t", flush=True)
    if a.what == "score": score(R, rng)
    if a.what == "after": after(R, rng)


if __name__ == "__main__": main()
