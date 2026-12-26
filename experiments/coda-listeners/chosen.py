"""Does the search choose moments at which other whales are silent, and does a coda in the sound change what the detector hears of them? For T-3198. No true moment of a coda is looked at.

  python3 chosen.py ANSWER.py CLICKS CODAS.py LISTS OUT.csv JOBS [PASSES]     real codas are put into the sound at moved moments and everything is heard and searched again
  python3 chosen.py read ANSWER.py OUT.csv                                    what that does to the four questions, from the table alone

A row counts in T-3198 if a rule finds it (#3090 or T-1524) and its clicks show the pulses of a sperm whale. Clicks of other whales that fall into a coda can hide it or blur its pulses. So codas may
be found more easily when the whales around are quiet. The codas asked there, with the 11 ms before and 25 ms after each click, are added to the sound of recordings of the same recorder, 45 s and more
apart and 25 s and more from every row like a coda. What the hunting whales do at these moments comes from ANSWER.py, without the added codas. They cannot react to them. The same whales are then
measured again in the sound with the codas. An added coda counts as found if a row of the search from within 8 degrees lies over it. Every listener weighs the same, also for the pace, and for the course every row."""

import collections
import csv
import gzip
import importlib.util
import json
import multiprocessing
import pathlib
import sys

import longer
import numpy as np
import tables
from longer import lander, length, listen
from scipy import signal

BEFORE, AFTER, APART, AWAY, SEED = 176, 400, 45.0, 25.0, 20261226  # samples around each click, s between added codas, s from every row like a coda


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def cut(job):
    """The clicks of the asked codas of a recording, on four channels"""
    parts, rows = job
    x, _ = listen.sound(parts)
    taper, out = signal.windows.tukey(BEFORE + AFTER, 0.08).astype("f4"), []
    for r in rows:
        t = np.array(r["times"].split(), float)
        k = np.round(t * longer.RATE).astype(int)
        if k[0] > BEFORE and k[-1] + AFTER < x.shape[1]:
            out.append(
                (r["recorder"], t - t[0], float(r["bearing"]), float(r["height"]), np.stack([x[:, i - BEFORE : i + AFTER] * taper for i in k]).astype("f4"))
            )
    return out


def hear(y, recorder, recording):
    """All clicks of 11.8 dB and more, and those that count in T-3198: centred below 4.6 kHz and no echoes, as (time, direction, loudness)"""
    d, noise = lander.detect(y, thr=6.0)
    d, cal = lander.usable(d).astype("f4"), listen.array(recorder, recording)
    d = d[d[:, 1] >= longer.SNR]
    q = tables.every_click(recording, d, cal, [])
    k = (q["khz"] < 4.6) & ~q["echo"]
    v = np.stack([longer.unit({"bearing": b, "height": h}) for b, h in zip(q["bearing"][k], q["height"][k], strict=True)]) if k.any() else np.zeros((0, 3))
    return d, q, cal, float(len(noise)), (q["second"][k].astype(float), v, q["loud"][k].astype(float))


def search(heard, recorder, recording, hunters):
    """Rows of both rules, forwards: direction, times"""
    d, q, cal, seconds, _ = heard
    if not 0 < len(d) <= listen.MOST or not tables.fit(d, cal) >= hunters.FIT:
        return []
    t, out = q["second"].astype(float), []
    for r in hunters.one((recording, *(np.asarray(q[k]) for k in ("second", "bearing", "height", "loud", "echo")), q["whale"].astype(int), q["low"])):
        if r[1] == "forward":
            at = float(r[2]) + np.r_[0, np.cumsum(np.array(r[-1].split(), float) / 1000)]
            out.append((float(r[4]), float(r[5]), np.array([t[np.argmin(np.abs(t - v))] for v in at])))
    for r in longer.slowing(recorder, recording, d, cal, seconds):
        if r[2] == "forward":
            out.append((float(r[6]), float(r[7]), np.array(r[-1].split(), float)))
    return out


def measured(A, R, clicks, g, m, a, z):
    """Silence, change of loudness and of pace of the whale at g, as in T-3198"""
    loud = R.level(clicks, g, z + A.WAIT) - R.level(clicks, g, a - A.LOUD)
    pace = R.tempo(clicks, g, z + A.WAIT) - R.tempo(clicks, g, a - A.BEFORE)
    return int(R.silence(clicks, g, m, a, z) > 0), f"{abs(loud):.3f}", f"{pace if abs(pace) <= A.JUMP else np.nan:.4f}"


def one(job):
    answer, clicks, rule, recorder, recording, parts, true, codas, passes = job
    A, hunters = load("answer", answer), longer.rule(rule)
    z = np.load(pathlib.Path(clicks) / f"{recorder}.npz")
    x, _ = listen.sound(parts)
    end, rng, out = x.shape[1] / longer.RATE, np.random.default_rng((SEED, int(recording[:8]), int(recording[9:15]))), []
    closed = np.array([float(r["first"]) for r in true])
    alone = hear(x, recorder, recording)[-1]  # without any added coda
    for n in range(passes):
        y, rows, a = x.copy(), [], rng.uniform(32, 32 + APART)
        while a < end - 22:
            _, when, bearing, height, waves = codas[rng.integers(len(codas))]
            if a + when[-1] + 21 < end and np.abs(closed - a).min() >= AWAY:
                for s, w in zip(when, waves, strict=True):
                    k = int((a + s) * longer.RATE) - BEFORE
                    y[:, k : k + w.shape[1]] += w
                rows.append({"seconds": true[0]["seconds"], "first": a, "last": a + when[-1], "bearing": bearing, "height": height, "out": "", "seen": ""})
            a += rng.uniform(APART, 1.4 * APART)
        if not rows:
            continue
        heard = hear(y, recorder, recording)
        found, band = search(heard, recorder, recording, hunters), None
        R = A.Recording(recorder, recording, z, rows)
        R.sealed, R.clicks = False, alone  # the added moments are far from every true one already
        seen = collections.defaultdict(list)
        for i, a, g, m, *_ in R.look(0.0):
            seen[i].append([*measured(A, R, alone, g, m, a, R.last[i]), *measured(A, R, heard[-1], g, m, a, R.last[i])])
        turn = R.courses(R.last[None])[0]
        for i, r in enumerate(rows):
            way = longer.unit(r)
            hit = [
                f
                for f in found
                if f[2][0] < r["last"] and f[2][-1] > r["first"] and longer.unit({"bearing": f[0], "height": f[1]}) @ way > np.cos(np.radians(8))
            ]
            shown = 0
            if hit:
                band = np.stack([signal.sosfiltfilt(length.SOS, h).astype("f4") for h in y]) if band is None else band
                for f in hit:
                    c = length.cepstra(band, f[2])
                    shown |= int(length.spacing(np.stack([c[0::2].mean(0), c[1::2].mean(0)]).astype(float))[2])
            for v in seen[i]:
                out.append((recorder, recording, n, i, f"{r['first']:.2f}", int(bool(hit)), shown, "listener", *v, ""))
            for v in turn[i][np.isfinite(turn[i])]:
                out.append((recorder, recording, n, i, f"{r['first']:.2f}", int(bool(hit)), shown, "course", "", "", "", "", "", "", f"{v:.4f}"))
            if not seen[i] and not np.isfinite(turn[i]).any():
                out.append((recorder, recording, n, i, f"{r['first']:.2f}", int(bool(hit)), shown, "nobody", "", "", "", "", "", "", ""))
    return out


def main(answer, clicks, rule, lists, out, jobs, passes="12"):
    A, parts = load("answer", answer), {}
    for name in lists.split(","):
        some = json.loads(pathlib.Path(name).read_text())
        parts |= {(r, n.split(".")[1]): p for r, n, p in (some["take"] if isinstance(some, dict) else some)}
    with open(longer.HERE / "blake-codas.csv") as f:
        times = {(r["recorder"], r["recording"], f"{float(r['second']):.3f}"): r for r in csv.DictReader(f)}
    rows = {k: v for k, v in A.read_list().items() if k[0] not in A.CLOSED}
    asked = {k: [times[(*k, f"{float(r['first']):.3f}")] for r in v if not r["out"] and (*k, f"{float(r['first']):.3f}") in times] for k, v in rows.items()}
    with multiprocessing.Pool(int(jobs)) as pool:
        codas = collections.defaultdict(list)
        for some in pool.imap(cut, [(parts[k], v) for k, v in sorted(asked.items()) if v]):
            for c in some:
                codas[c[0]].append(c)
        print({k: len(v) for k, v in codas.items()}, "codas cut out", flush=True)
        work = [(answer, clicks, rule, *k, parts[k], v, codas[k[0]], int(passes)) for k, v in sorted(rows.items())]
        got = [r for some in pool.imap(one, work, chunksize=1) for r in some]
    longer.write(out, "recorder recording pass coda first found shown what silent loud pace silent_with loud_with pace_with course", got)
    print(len(work), "recordings,", len({r[:4] for r in got}), "codas added")


def read(answer, table):
    A = load("answer", answer)
    with (gzip.open if table.endswith(".gz") else open)(table, "rt") as f:
        rows = list(csv.DictReader(f))
    every = {(r["recorder"], r["recording"], r["pass"], r["coda"]): r for r in rows}
    say = lambda k: 100 * np.mean([int(r[k]) for r in every.values()])
    names = sorted({r["recording"] for r in rows})
    group = np.array(A.encounters([collections.namedtuple("R", "name")(n) for n in names]))
    print(
        f"{len(every)} codas added in {len(names)} recordings. A row of the search lies over {say('found'):.0f}% of them, one with clear pulses over {say('shown'):.0f}%"
    )
    print("What the whales do, less what they usually do in the same encounter at all added codas. 95% by drawing recordings, the usual value drawn too")
    rng = np.random.default_rng(SEED)
    pick = np.stack([np.ones(len(names), int), *(np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)) for _ in range(4000))])
    for q, unit, by in (("silent", "points", 100), ("loud", "dB", 1), ("pace", "%", 100), ("course", "of the score", 1)):
        number = lambda k: np.array([float(r[k]) if r.get(k) not in (None, "") else np.nan for r in rows])
        at, x = np.searchsorted(names, [r["recording"] for r in rows]), by * number(q)
        y = by * number(f"{q}_with") if q != "course" else np.full(len(x), np.nan)
        total = lambda v, k, at=at: np.bincount(at[k], v[k], len(names))
        n, s = total(np.ones(len(x)), np.isfinite(x)), total(x, np.isfinite(x))
        inside = np.equal.outer(group, np.unique(group))
        usual = (pick * s @ inside / np.maximum(pick * n @ inside, 1))[:, np.searchsorted(np.unique(group), group)]
        found, shown = (np.array([r[k] == "1" for r in rows]) for k in ("found", "shown"))
        both = np.isfinite(x) & np.isfinite(y)
        for words, v, k in (
            ("the choice, found by a rule", x, found & np.isfinite(x)),
            ("the choice, and with clear pulses", x, shown & np.isfinite(x)),
            ("the detector, the same whales with the coda in the sound, less without", y - x, both),
            ("both together, with the coda in the sound, clear pulses", y, shown & both),
        ):
            if k.any():
                a, m = total(v, k), total(np.ones(len(x)), k)
                some = (pick * a).sum(1) / (pick * m).sum(1) if "less without" in words else (pick * (a - m * usual)).sum(1) / (pick * m).sum(1)
                print(
                    f"  {q:7s}{words:72s}{int(m.sum()):6d} {some[0]:+.3f} {unit} ({np.quantile(some[1:], 0.025):+.3f} to {np.quantile(some[1:], 0.975):+.3f})"
                )
        if both.any():
            print(
                f"  {q:7s}told only without the coda {int((np.isfinite(x) & ~np.isfinite(y)).sum())}, only with it {int((np.isfinite(y) & ~np.isfinite(x)).sum())}"
                + (f"; silent only with it {int((y > x).sum())}, only without it {int((y < x).sum())}" if q == "silent" else "")
            )


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "read":
        read(*sys.argv[2:])
    elif len(sys.argv) in (7, 8):
        main(*sys.argv[1:])
    else:
        sys.exit(__doc__)
