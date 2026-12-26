"""Do the directions of the tables point to where a ship really is? And where is north? See tools/whale-north.md

  python3 ships.py days WORK DAY ...      ships within 25 km of the recorders on these days (YYYYMMDD), from the AIS positions of MarineCadastre. About 300 MB pass through for a day
  python3 ships.py passes WORK            the recordings of these days in which one ship passes and no other is near
  python3 ships.py hear WORK MOST         listens to the MOST nearest ships of each recorder: from where does the sound come, every five seconds? No sound is kept
  python3 ships.py keep WORK              what the rest needs, to ships-passed.csv.gz and ships-heard.csv.gz
  python3 ships.py floor                  how far down one can look from each recorder before the sea floor is in the way, to ships-floor.csv. From the depths of GEBCO
  python3 ships.py fit                    north, clock and height for each recorder, to ships.csv and recorders.csv. Needs only this folder
  python3 ships.py break [JOBS]           the same with mistakes put in on purpose: which of them would we notice?
  python3 ships.py chance JOBS TIMES      each recording gets the way of some other ship: how often would our rule still give a north?
  python3 ships.py questions              did a recorder turn when it fell over, and are two hydrophones of HAT2019-378 swapped?
  python3 ships.py jumps                  north without the half minutes in which the direction jumps against the ship, so that something else was heard
  python3 ships.py picture                ships.png, needs matplotlib

A ship tells its place by radio (AIS) every minute or so. Its noise comes from the propeller, which is some way behind the antenna."""

import collections
import csv
import datetime
import gzip
import io
import itertools
import json
import math
import multiprocessing
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile
import zlib

import listen
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import least_squares

HERE = pathlib.Path(__file__).resolve().parent
AIS = "https://coast.noaa.gov/htdata/CMSP/AISDataHandler/{0}/AIS_{0}_{1}_{2}.zip"
BUCKET = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
PLACES = {}  # two recorders of one place lie less than 200 m apart, but for Virginia Canyons
for _r in listen.recorders().values():
    if _r["latitude"]:
        PLACES.setdefault((_r["place"], _r["latitude"][:5]), (float(_r["latitude"]), float(_r["longitude"])))
KM = 111.2  # a degree of latitude
BOX = [
    f(v[k] for v in PLACES.values()) + s for k in (0, 1) for f, s in ((min, -0.4), (max, 0.4))
]  # south, north, west, east: a quick look before the distances
NEAR, FAR_PLACES = 6, {"Blake Escarpment": 10, "Savannah Deep": 10, "Charleston Bump": 10, "Northeast Channel": 10, "Gulf of Maine, second site": 10}  # km
SOUND, EVERY = 1500.0, 5.0  # m/s, s
PAIRS = [(i, j) for i in range(4) for j in range(i + 1, 4)]
SURE = 0.65  # of 1: how well the hydrophones must agree. Below it wind and waves are louder than the ship
OTHER = 15  # degrees: a recording that misses the ship by more in the middle heard something else


def seconds(stamp):
    return datetime.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.UTC).timestamp()


def turn(a):
    return (a + 180) % 360 - 180


# ---------------------------------------------------------------- ships and recordings


def spot(recorder):
    """Where the recorder lies. For those of 2017 and for WIL2020-371 no position is published, so that of a later one at the same place"""
    r = listen.recorders()[recorder]
    if r["latitude"]:
        return float(r["latitude"]), float(r["longitude"])
    return next(v for (place, _), v in PLACES.items() if place == r["place"])


def fetch(day, folder):
    """The archive of a day, or None. Only a transfer that curl calls complete counts. No --retry: with it curl 8.14.1 says 0 after a 404 and after half a file"""
    whole = folder / f"{day}.zip"
    for wait in (3, 15, 0):
        failed = subprocess.run(["curl", "-sSL", "--fail", "-o", str(whole), AIS.format(day[:4], day[4:6], day[6:])], check=False).returncode
        if not failed:
            break
        time.sleep(wait)
    if failed or not zipfile.is_zipfile(whole):
        print(day, f"could not be fetched, curl {failed}" if failed else "is no archive", flush=True)
        return None
    return whole


def reduced(whole):
    """The rows of an archive that lie near a recorder"""
    kept = []
    with zipfile.ZipFile(whole) as z, z.open(z.namelist()[0]) as f:
        rows = csv.reader(io.TextIOWrapper(f, "utf-8", errors="replace"))
        head = [x.strip().lower() for x in next(rows)]
        mmsi, when, lat, lon, knots, length = (head.index(k) for k in ("mmsi", "basedatetime", "lat", "lon", "sog", "length"))
        last = ""
        try:
            for r in rows:
                a, b = float(r[lat]), float(r[lon])
                if (
                    BOX[0] < a < BOX[1]
                    and BOX[2] < b < BOX[3]
                    and any(abs(a - p) * KM < 25 and abs(b - q) * KM * math.cos(math.radians(p)) < 25 for p, q in PLACES.values())
                ):
                    kept.append((r[mmsi], r[when], f"{a:.5f}", f"{b:.5f}", r[knots], r[length]))
                last = r[when]
        except (
            ValueError,
            IndexError,
            zlib.error,
        ):  # the file of 18 October 2024 is damaged on the server from 13:54 UTC on. The rows are in the order of their times
            print(whole.stem, "is damaged after", last, flush=True)
    return sorted(kept)


def days(work, wanted):
    (work / "ais").mkdir(parents=True, exist_ok=True)
    for day in wanted:
        out = work / "ais" / f"{day}.csv.gz"
        if out.exists():
            continue
        with tempfile.TemporaryDirectory(
            prefix=f"{day}-", dir=work
        ) as private:  # nothing that lies in WORK already is touched, by this run or another one beside it
            whole = fetch(day, pathlib.Path(private))
            if not whole:
                continue
            kept, new = reduced(whole), pathlib.Path(private) / out.name
            with gzip.open(new, "wt", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows([("ship", "time", "lat", "lon", "knots", "length"), *kept])
            try:
                os.link(new, out)  # the whole day at once, and never over a result that is there
            except FileExistsError:
                print(day, "was finished by another run", flush=True)
                continue
        print(day, len(kept), "positions", flush=True)


def ask(**question):
    for wait in (2, 10, 30, 0):
        try:
            return json.loads(urllib.request.urlopen(BUCKET + urllib.parse.urlencode(question), timeout=60).read())
        except OSError:  # the archive hangs up now and then
            if not wait:
                raise
            time.sleep(wait)


def recordings(work, recorder, folders, day):
    """The recordings of a day with all four hydrophones, and their files: name, MD5, bytes"""
    kept = work / "lists" / f"{recorder}-{day}.json"
    if kept.exists():
        return json.loads(kept.read_text())
    found = collections.defaultdict(dict)
    for folder in folders:
        first = ask(prefix=folder, maxResults=1, fields="items(name)").get("items", [])
        head = re.match(r"(.*?)\d{8}T\d{6}Z", first[0]["name"])[1]
        for f in ask(prefix=head + day, maxResults=1000, fields="items(name,md5Hash,size)").get("items", []):
            stamp = re.search(r"\d{8}T\d{6}Z", f["name"])[0]
            if folder not in found[stamp] or f["name"].endswith(".flac"):  # some are there twice, as FLAC and as WAV
                found[stamp][folder] = f["name"], f["md5Hash"], int(f["size"])
    whole = {s: sorted(v.values()) for s, v in found.items() if len(v) == len(folders)}
    kept.parent.mkdir(exist_ok=True)
    kept.write_text(json.dumps(whole))
    return whole


def asked():
    """For each recorder its folders in the archive, and a test: was it down on this day?"""
    span = {}
    for x in gzip.open(listen.SOURCE / "inputs-recordings.txt.gz", "rt"):
        recorder, name = x.split()
        span.setdefault(recorder, []).append(name.split(".")[1][:8])
    down = lambda days: lambda day: min(days) <= day <= max(days)
    return {
        r["recorder"]: ([f for f in r["folder"].split("|") if not f.endswith("audio/audio/")], down(span[r["recorder"]]))
        for r in csv.DictReader((listen.SOURCE / "inputs.csv").open())
        if r["recorder"] in span
    }


def passes(work, wanted=None):
    every, wanted = [], wanted or asked()
    for path in sorted((work / "ais").glob("*.csv.gz")):
        day, ships = path.name[:8], collections.defaultdict(list)
        for r in csv.DictReader(gzip.open(path, "rt")):
            t = datetime.datetime.fromisoformat(r["time"]).replace(tzinfo=datetime.UTC).timestamp()
            ships[r["ship"]].append((t, float(r["lat"]), float(r["lon"]), float(r["knots"] or 0), float(r["length"] or 0)))
        for recorder, r in listen.recorders().items():
            folders, down = wanted[recorder]
            if not down(day):
                continue
            (lat, lon), tracks = spot(recorder), {}
            for ship, rows in ships.items():
                v = np.array(sorted(rows))
                v = np.column_stack([v[:, 0], (v[:, 2] - lon) * KM * math.cos(math.radians(lat)), (v[:, 1] - lat) * KM, v[:, 3:]])
                if len(v) > 4 and np.hypot(v[:, 1], v[:, 2]).min() < 25:
                    tracks[ship] = v
            for stamp, files in recordings(work, recorder, folders, day).items() if tracks else ():
                q, near = seconds(stamp) + np.arange(0, 541, 20.0), []
                for ship, v in tracks.items():
                    i = np.searchsorted(v[:, 0], q).clip(1, len(v) - 1)
                    known = (q >= v[0, 0]) & (q <= v[-1, 0]) & (v[i, 0] - v[i - 1, 0] < 420)
                    if known.sum() >= 10:
                        km = np.hypot(np.interp(q, v[:, 0], v[:, 1]), np.interp(q, v[:, 0], v[:, 2]))[known].min()
                        near.append((km, ship, np.interp(q, v[:, 0], v[:, 3]).mean()))
                near.sort()
                if near and near[0][0] < FAR_PLACES.get(r["place"], NEAR) and near[0][2] > 3 and (len(near) < 2 or near[1][0] > 2.5 * near[0][0]):
                    km, ship, knots = near[0]
                    v = tracks[ship]
                    v = v[(v[:, 0] > seconds(stamp) - 900) & (v[:, 0] < seconds(stamp) + 1500)]
                    every.append(
                        {
                            "recorder": recorder,
                            "recording": stamp,
                            "files": files,
                            "ship": ship,
                            "km": round(km, 2),
                            "knots": round(knots, 1),
                            "length": v[0, 4],
                            "track": v[:, :3].round(4).tolist(),
                        }
                    )
    (work / "passes.json").write_text(json.dumps(every))
    print(len(every), "recordings with one ship near", len({p["recorder"] for p in every}), "recorders")


# ---------------------------------------------------------------- sound


def sphere(step):
    a, e = np.meshgrid(np.radians(np.arange(-180, 180, step)), np.radians(np.arange(-88, 90, step)), indexing="ij")
    return np.stack([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)], -1).reshape(-1, 3)


def around(u, wide=5.0, step=0.5):
    a = np.cross(u, [0, 0, 1.0] if abs(u[2]) < 0.9 else [1.0, 0, 0])
    a /= np.linalg.norm(a)
    k = np.radians(np.arange(-wide, wide + step / 2, step))
    p, q = (x.reshape(-1, 1) for x in np.meshgrid(k, k))
    v = u + p * a + q * np.cross(u, a)
    return v / np.linalg.norm(v, axis=1)[:, None]


def whence(x, rate, recorder):
    """For every five seconds the direction (parts along the arms of hydrophone 2, of the other level arm and of the upright one) in which the four hydrophones agree best"""
    r = listen.recorders()[recorder]
    ends, arms, n = listen.ends(r), np.array([float(r[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")]), 1024 * rate // 16000
    f = np.fft.rfftfreq(n, 1 / rate)
    band = (f >= 400) & (f <= min(3500, 0.46 * rate))
    f, window, step, out = f[band].astype("f4"), np.hanning(n).astype("f4"), int(EVERY * rate), []

    def waves(u):
        late = np.zeros((len(u), 4))
        late[:, ends] = -u * arms / SOUND
        return [np.exp(2j * np.pi * (late[:, j] - late[:, i])[:, None] * f).astype("c8") for i, j in PAIRS]

    def agree(w, c):
        return sum((a @ b).real for a, b in zip(w, c)) / (len(PAIRS) * len(f))

    coarse = sphere(4.0)
    first = waves(coarse)
    for s in range(0, x.shape[1] - step + 1, step):
        y = x[:, s : s + step]
        spectra = np.fft.rfft(y[:, np.arange((step - n) // (n // 2))[:, None] * (n // 2) + np.arange(n)] * window, axis=2)[:, :, band]
        c = [(spectra[j] * np.conj(spectra[i])).mean(0) for i, j in PAIRS]
        c = [(v / (abs(v) + 1e-20)).astype("c8") for v in c]
        fine = around(coarse[agree(first, c).argmax()])
        p = agree(waves(fine), c)
        out.append((s / rate + EVERY / 2, *fine[p.argmax()], p.max()))
    return out


def hear(work, most, only=None):
    (work / "rows").mkdir(exist_ok=True)
    ships = collections.defaultdict(list)
    for p in json.loads((work / "passes.json").read_text()):
        if only in (None, p["recorder"]):
            ships[p["recorder"], p["ship"], p["recording"][:8]].append(p)
    order = sorted(ships.values(), key=lambda v: (v[0]["recorder"], min(p["km"] for p in v)))
    count = collections.Counter()
    for some in order:
        count[some[0]["recorder"]] += 1
        for p in sorted(some, key=lambda p: p["km"])[:2] if count[some[0]["recorder"]] <= most else ():
            out = work / "rows" / f"{p['recorder']}.{p['recording']}.csv"
            if not out.exists():
                x, rate = listen.sound(p["files"])
                np.savetxt(
                    out,
                    whence(x.astype("f4"), rate, p["recorder"]),
                    fmt=["%.1f", "%.4f", "%.4f", "%.4f", "%.3f"],
                    delimiter=",",
                    header="second,x,y,up,agree",
                    comments="",
                )
                print(p["recorder"], p["recording"], p["km"], "km", flush=True)


def keep(work):
    """Ships get a number, their names do not matter here"""
    heard, passed, number = [], [], {}
    for p in sorted(json.loads((work / "passes.json").read_text()), key=lambda p: (p["recorder"], p["recording"])):
        path = work / "rows" / f"{p['recorder']}.{p['recording']}.csv"
        if path.exists():
            ship = number.setdefault(p["ship"], len(number) + 1)
            heard += [(p["recorder"], p["recording"], *r.values()) for r in csv.DictReader(path.open())]
            passed += [
                (p["recorder"], p["recording"], ship, f"{p['length']:.0f}", p["knots"], round(t - seconds(p["recording"])), round(1000 * e), round(1000 * n))
                for t, e, n in p["track"]
            ]
    for name, head, rows in (
        ("heard", "recorder,recording,second,x,y,up,agree", heard),
        ("passed", "recorder,recording,ship,length,knots,second,east,north", passed),
    ):
        with (HERE / f"ships-{name}.csv.gz").open("wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z:
            z.write("\n".join([head, *(",".join(map(str, r)) for r in rows)]).encode() + b"\n")
    print(len(number), "ships,", len({r[:2] for r in heard}), "recordings,", len(heard), "directions")


# ---------------------------------------------------------------- the sea floor

DEPTHS = "https://coastwatch.pfeg.noaa.gov/erddap/griddap/GEBCO_2020.csv?elevation%5B({}):1:({})%5D%5B({}):1:({})%5D"
ROUND = np.arange(0, 360, 5)  # degrees from true north
BELOW = 5  # degrees below the horizon. Sound from far away can come in a little from below, off the floor


def floor():
    rows, boxes = [], {}
    for recorder in listen.recorders():
        lat, lon = spot(recorder)
        key = round(lat, 1), round(lon, 1)
        if key not in boxes:
            text = urllib.request.urlopen(DEPTHS.format(lat - 0.2, lat + 0.2, lon - 0.25, lon + 0.25), timeout=120).read().decode()
            v = np.array([[float(x) for x in line.split(",")] for line in text.splitlines()[2:]])
            north, east = np.unique(v[:, 0]), np.unique(v[:, 1])
            boxes[key] = RegularGridInterpolator((north, east), -v[:, 2].reshape(len(north), len(east)))
        depth, away = boxes[key], np.arange(400, 12001, 100.0)
        for c in ROUND:
            y, x = lat + away * math.cos(math.radians(c)) / KM / 1000, lon + away * math.sin(math.radians(c)) / KM / 1000 / math.cos(math.radians(lat))
            falls = depth(np.column_stack([y, x])) - depth((lat, lon))
            rows.append({"recorder": recorder, "direction": c, "lowest": round(float(np.degrees(-np.arctan(falls / away)).min()), 1)})
    write(HERE / "ships-floor.csv", rows)


def from_below(recorder):
    """Whale-minutes heard from below the horizon, and the share of them and of the others that comes from where the sea floor falls away, if north lies at each of 72 bearings"""
    falls = np.array([float(r["lowest"]) for r in csv.DictReader((HERE / "ships-floor.csv").open()) if r["recorder"] == recorder]) < -BELOW
    other = {r["day"] for r in csv.DictReader((HERE / "days.csv").open()) if r["recorder"] == recorder and r["kind"] == "other"}
    rows = [
        r
        for r in csv.DictReader(gzip.open(HERE / "minutes" / f"{recorder}.csv.gz", "rt"))
        if r["height"] and int(r["clicks"]) >= 5 and r["recording"][:8] not in other
    ]
    low, high = (np.array([float(r["bearing"]) for r in rows if (float(r["height"]) < -BELOW) == is_low]) for is_low in (True, False))
    if len(low) < 30 or not falls.any():
        return len(rows), len(low), None
    return len(rows), len(low), [np.array([falls[np.round((b - north) % 360 / 5).astype(int) % len(ROUND)].mean() for north in ROUND]) for b in (low, high)]


# ---------------------------------------------------------------- north, clock and height


def angles(u, up):
    """Bearing as in the tables, and height above the horizon"""
    x = np.array([1.0, 0, 0]) - up[0] * up
    x /= np.linalg.norm(x)
    return np.degrees(np.arctan2(u @ np.cross(up, x), u @ x)), np.degrees(np.arcsin(np.clip(u @ up, -1, 1)))


def load(change=None):
    """The recordings of each recorder. change(recorder, seconds, directions, up) puts a mistake in"""
    heard, passed, out = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    for name, some in (("heard", heard), ("passed", passed)):
        for r in csv.DictReader(gzip.open(HERE / f"ships-{name}.csv.gz", "rt")):
            some[r["recorder"], r["recording"]].append(r)
    for (recorder, recording), rows in heard.items():
        d = np.array([[float(r[k]) for k in ("second", "x", "y", "up", "agree")] for r in rows])
        ship = passed[recorder, recording]
        track = np.array([[float(r[k]) for k in ("second", "east", "north")] for r in ship])
        d = d[(d[:, 4] > SURE) & (d[:, 0] > track[0, 0]) & (d[:, 0] < track[-1, 0])]
        if len(d) < 8:
            continue
        t, u, up = d[:, 0], d[:, 1:4], listen.array(recorder, recording)["up"]
        if change:
            t, u, up = change(recorder, t, u, up)
        bearing, height = angles(u, up)
        speed = max(float(ship[0]["knots"]) * 0.514, 1)
        out[recorder].append(
            {
                "recording": recording,
                "ship": ship[0]["ship"],
                "length": max(float(ship[0]["length"]), 30),
                "speed": speed,
                "track": track,
                "t": t,
                "bearing": bearing,
                "height": height,
                "mast": angles(u, np.array([0, 0, 1.0]))[1],  # if the upright arm stood upright
            }
        )
    return dict(sorted(out.items()))


def seen(p, clock, behind, place=(0, 0)):
    """Distance on the map (m) and direction (degrees from true north, clockwise) of the propeller at the moments of a recording"""
    q = p["t"] - clock - behind / p["speed"]
    e, n = (np.interp(q, p["track"][:, 0], p["track"][:, k]) - place[k - 1] for k in (1, 2))
    return np.hypot(e, n), np.degrees(np.arctan2(e, n))


def missed(v, some, ships, sense=1):
    """Degrees between heard and true. v: north, metres east and north of the published place, clock (s), then for each ship how far the propeller is behind the antenna (m)"""
    return [turn(sense * p["bearing"] - v[0] - seen(p, v[3], v[4 + ships.index(p["ship"])], v[1:3])[1]) for p in some]


def solve(some, sense=1):
    ships = sorted({p["ship"] for p in some})
    length = np.array([next(p["length"] for p in some if p["ship"] == s) for s in ships])

    def cost(v):  # a recording counts like 12 directions of 3 degrees each, however long it is. The place is known to some 300 m, the clock to a minute
        misses = [r / 3 * math.sqrt(12 / len(r)) for r in missed(v, some, ships, sense)]
        return np.concatenate([*misses, v[1:3] / 300, v[3:4] / 60, (v[4:] - 0.4 * length) / (0.35 * length)])

    raw = np.concatenate([turn(sense * p["bearing"] - seen(p, 0, 0)[1]) for p in some])
    begin = sorted(range(-180, 180, 5), key=lambda g: -(np.abs(turn(raw - g)) < 12).sum())[:3]
    scale = [3, 100, 100, 10] + [50] * len(ships)
    return min((least_squares(cost, [g, 0, 0, 0, *0.4 * length], loss="cauchy", x_scale=scale) for g in begin), key=lambda s: s.cost), ships


def settle(some):
    """Fit, leave out the recordings that heard something else, fit again"""
    best, ships = solve(some)
    good = [p for p, r in zip(some, missed(best.x, some, ships)) if np.median(np.abs(r)) < OTHER]
    if 0 < len(good) < len(some):
        best, ships = solve(good)
    return best, ships, good


def spread(values):
    """Standard error when one ship after the other is left out"""
    n = len(values)
    middle = np.degrees(np.angle(np.exp(1j * np.radians(values)).mean()))
    return math.sqrt((n - 1) / n * (turn(np.array(values) - middle) ** 2).sum())


def middle(v):
    return round(float(np.median(v)), 1)


def score(recorder, some, errors=True):
    best, ships, good = settle(some)
    out = dict.fromkeys(("north", "north_error", "clock", "clock_error", "miss", "height_off", "height_miss", "mast_miss"), "")
    out = {"recorder": recorder, "ships": len(ships), "recordings": len(good), "left_out": len(some) - len(good)} | out | {"near_ships": 0}
    if not good:
        return out
    out |= {"north": round(turn(best.x[0]), 1), "clock": round(best.x[3]), "miss": middle(np.abs(np.concatenate(missed(best.x, good, ships))))}
    if errors and len(ships) > 2:
        without = [settle([p for p in some if p["ship"] != s])[0].x for s in ships]  # what does not fit is chosen anew each time
        out |= {
            "north_error": round(spread([v[0] for v in without]), 1),
            "clock_error": round(math.sqrt((len(ships) - 1) ** 2 / len(ships)) * float(np.std([v[3] for v in without], ddof=1))),
        }
    deep, off, mast, close = float(listen.recorders()[recorder]["depth_m"]), [], [], set()
    for p in good:
        away = seen(p, best.x[3], best.x[4 + ships.index(p["ship"])], best.x[1:3])[0]
        near = away < 2 * deep  # farther away the paths of sound bend too much
        if near.sum() >= 3:
            straight = np.degrees(np.arctan2(deep - 5, away[near]))
            off, mast, close = [*off, *(p["height"][near] - straight)], [*mast, *(p["mast"][near] - straight)], close | {p["ship"]}
    if close:
        out |= {"near_ships": len(close), "height_off": middle(off), "height_miss": middle(np.abs(off)), "mast_miss": middle(np.abs(mast))}
    return out


def sure(row):
    """A north is given if more than half of the recordings fit, three ships or more agree on it within 3 degrees, and the clock has not to be off by more than a minute and a half.
    The numbers are taken as they stand in ships.csv, rounded to 0.1 degrees and whole seconds"""
    if int(row["ships"]) < 3 or row["north_error"] == "" or int(row["recordings"]) <= int(row["left_out"]):
        return False
    return float(row["north_error"]) <= 3 and float(row["miss"]) <= 3 and abs(float(row["clock"])) <= 90


def with_ship_of(p, q):
    """The sound of one recording with the ship of another one"""
    return p | {k: q[k] for k in ("ship", "length", "speed", "track")}


def until(recorder, good):
    """The first day on which a recorder fell over and after which no ship was heard: north may have turned then"""
    falls = [r["from"] for r in csv.DictReader((HERE / "moved.csv").open()) if r["recorder"] == recorder]
    return next((f for f in falls if not any(p["recording"] >= f for p in good)), "")


def fit():
    out = []
    for recorder, some in load().items():
        *_, good = settle(some)
        mirrored = solve(good, -1)
        others = []  # the ship of the next recording that has another one: does any ship fit?
        for i, p in enumerate(good):
            others += [with_ship_of(p, q) for q in good[i + 1 :] + good[:i] if q["ship"] != p["ship"]][:1]
        wrong, theirs = solve(others) if others else (None, [])
        row = score(recorder, some)
        row |= {
            "mirrored_miss": middle(np.abs(np.concatenate(missed(mirrored[0].x, good, mirrored[1], -1)))),
            "other_ship_miss": middle(np.abs(np.concatenate(missed(wrong.x, others, theirs)))) if others else "",
            "until": until(recorder, good),
        }
        minutes, low, deep = from_below(recorder)
        row |= (
            {"minutes": minutes, "from_below": low}
            | dict.fromkeys(("deep_side", "deep_side_others", "deep_side_any_north", "norths_as_good"), "")
            | {"given": "yes" if sure(row) else "no"}
        )
        if deep is not None and sure(row):
            k = round(row["north"] / 5) % len(ROUND)
            low, high = deep
            row |= {"deep_side": round(100 * low[k]), "deep_side_others": round(100 * high[k]), "deep_side_any_north": round(100 * low.mean())}
            row["norths_as_good"] = round(100 * (np.delete(low, k) >= low[k]).mean())
        out.append(row)
        print(" ".join(f"{k} {v}" for k, v in row.items() if v != ""), flush=True)
    write(HERE / "ships.csv", out)
    north = {r["recorder"]: r | {"north_until": r["until"]} for r in out if sure(r)}
    every = [r | {k: north.get(r["recorder"], {}).get(k, "") for k in ("north", "north_error", "north_until")} for r in listen.recorders().values()]
    write(HERE / "recorders.csv", every)


def write(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def picture():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    true, heard, straight, ours, mast = [], [], [], [], []
    leans = {r["recorder"] for r in listen.recorders().values() if float(r["lean"]) >= 10}
    given = {r["recorder"] for r in csv.DictReader((HERE / "ships.csv").open()) if r["given"] == "yes"}
    for recorder, some in load().items():
        if recorder not in given:
            continue
        best, ships, good = settle(some)
        deep = float(listen.recorders()[recorder]["depth_m"])
        for p in good:
            away, toward = seen(p, best.x[3], best.x[4 + ships.index(p["ship"])], best.x[1:3])
            off = turn(p["bearing"] - best.x[0] - toward)
            true, heard = [*true, *(toward % 360)], [*heard, *(toward % 360 + off)]
            near = away < 2 * deep
            if near.sum() >= 3 and recorder in leans:
                straight, ours, mast = [*straight, *np.degrees(np.arctan2(deep - 5, away[near]))], [*ours, *p["height"][near]], [*mast, *p["mast"][near]]
    figure, (a, b) = plt.subplots(1, 2, figsize=(9, 4.4), layout="constrained")
    a.plot([0, 360], [0, 360], color="0.6", lw=0.8)
    a.scatter(true, heard, s=1.5, color="#1f6f8b", alpha=0.25, linewidths=0)
    a.set(
        xlim=(0, 360),
        ylim=(-20, 380),
        xticks=range(0, 361, 90),
        yticks=range(0, 361, 90),
        xlabel="where the ship is, degrees from true north",
        ylabel="where the sound comes from",
        title=f"{len(true):,} directions of ships",
    )
    b.plot([15, 50], [15, 50], color="0.6", lw=0.8)
    b.scatter(straight, mast, s=9, color="#d1495b", alpha=0.6, linewidths=0, label="if the mast stood upright")
    b.scatter(straight, ours, s=9, color="#1f6f8b", alpha=0.8, linewidths=0, label="with the lean of our table")
    b.set(xlabel="height of the ship on a straight line, degrees", ylabel="height heard", title="Close ships at recorders that lean")
    b.legend(frameon=False)
    figure.savefig(HERE / "ships.png", dpi=130)


# ---------------------------------------------------------------- mistakes on purpose

LIMITS = {"miss": 3, "height_off": 5, "clock": 90}  # degrees, degrees, s: more than that, or half of the recordings left out, and we would look for a mistake


def leaned(degrees):
    def change(recorder, t, u, up):
        side = np.cross(up, [0, 1.0, 0])
        a = math.radians(degrees)
        return t, u, up * math.cos(a) + side / np.linalg.norm(side) * math.sin(a)

    return change


def rewired(rule):
    """Two hydrophones change places. With arms of one length the parts of a direction along them mix like this"""

    def change(recorder, t, u, up):
        v = np.stack(rule(*u.T), 1)
        return t, v / np.linalg.norm(v, axis=1)[:, None], up

    return change


MISTAKES = {
    "none": None,
    "the two level hydrophones swapped": rewired(lambda x, y, z: (y, x, z)),
    "a level hydrophone and the corner swapped": rewired(lambda x, y, z: (x - y, -y, z - y)),
    "a level hydrophone and the upper one swapped": rewired(lambda x, y, z: (z, y, x)),
    "up turned over": lambda recorder, t, u, up: (t, u, -up),
    "a lean of 20 degrees forgotten": leaned(20),
    "a lean of 10 degrees forgotten": leaned(10),
    "a lean of 5 degrees forgotten": leaned(5),
    "clock 10 minutes late": lambda recorder, t, u, up: (t + 600, u, up),
    "clock 2 minutes late": lambda recorder, t, u, up: (t + 120, u, up),
    "clock half a minute late": lambda recorder, t, u, up: (t + 30, u, up),
    "samples a second wrong by half": lambda recorder, t, u, up: (t / 2, u, up),
    "upright arm taken for 10% too long": lambda recorder, t, u, up: (t, (v := u * [1, 1, 1 / 1.1]) / np.linalg.norm(v, axis=1)[:, None], up),
}


def noticed(row):
    """The height tells only if two ships came close"""
    why = [k for k, most in LIMITS.items() if row[k] != "" and abs(row[k]) > most and (k != "height_off" or row["near_ships"] > 1)]
    return why + (["left out"] if row["left_out"] > row["recordings"] else [])


def spoiled(name):
    """One mistake at all recorders with a north from five ships or more: a line for the table"""
    enough = {r["recorder"] for r in csv.DictReader((HERE / "ships.csv").open()) if r["given"] == "yes" and int(r["ships"]) >= 5}
    rows = [score(r, some, errors=False) for r, some in load(MISTAKES[name]).items() if r in enough]
    why = collections.Counter(k for r in rows for k in noticed(r))
    middle = {k: np.median([abs(r[k]) for r in rows if r[k] != ""] or [np.nan]) for k in ("miss", "height_off")}
    n = sum(bool(noticed(r)) for r in rows)
    return len(rows), f"{name:45} noticed at {n:2d}   miss {middle['miss']:5.1f}   height {middle['height_off']:5.1f}   {dict(why.most_common())}"


def spoil(jobs):
    """How many of these recorders would show each mistake, and by what"""
    with multiprocessing.Pool(jobs) as pool:
        for k, (n, line) in enumerate(pool.imap(spoiled, MISTAKES)):
            if not k:
                print(
                    f"{n} recorders. Noticed: directions miss the ship by more than {LIMITS['miss']} degrees in the middle, or heights by more than {LIMITS['height_off']}"
                )
                print(f"at two close ships or more, or the clock by more than {LIMITS['clock']} s, or more than half of the recordings have to be left out")
            print(line, flush=True)


def chance_of(job):
    """Would the rule still give a north if every recording had the way of some other ship, from any recorder?"""
    recorder, seed = job
    every = load()
    rng, some = np.random.default_rng([seed, *recorder.encode()]), []
    pool = [q for r in every.values() for q in r]
    for p in every[recorder]:
        fits = [q for q in pool if q["ship"] != p["ship"] and q["track"][0, 0] <= p["t"][0] and q["track"][-1, 0] >= p["t"][-1]]
        some.append(with_ship_of(p, fits[rng.integers(len(fits))]))
    row = score(recorder, some, errors=False)
    if row["recordings"] > row["left_out"] and row["miss"] <= 3 and abs(row["clock"]) <= 90:
        row = score(recorder, some)
    return recorder, sure(row), row


def chance(jobs, times):
    given = [r["recorder"] for r in csv.DictReader((HERE / "ships.csv").open()) if r["given"] == "yes"]
    with multiprocessing.Pool(jobs) as pool:
        out = pool.map(chance_of, [(r, s) for r in given for s in range(times)], chunksize=4)
    for r in given:
        k = [row for name, ok, row in out if name == r and ok]
        print(
            f"{r} {len(k)} of {times}"
            + "".join(f"; north {x['north']}, {x['recordings']} of {x['recordings'] + x['left_out']} recordings, miss {x['miss']}" for x in k)
        )
    print(f"with the ships of other recordings the rule still gives a north in {sum(ok for _, ok, _ in out)} of {len(out)} trials")


def jumps():
    """@sergey-nechaev found moments in which something else than the ship was heard (T-3294): there the direction jumps against that of the ship by 3 degrees or more from one half minute to the next"""
    given = {r["recorder"]: r for r in csv.DictReader((HERE / "ships.csv").open()) if r["given"] == "yes"}
    most = 0
    for recorder, some in load().items():
        if recorder not in given:
            continue
        best, ships, good = settle(some)
        kept, gone, every = [], 0, 0
        for p, r in zip(good, missed(best.x, good, ships)):
            half = (p["t"] // 30).astype(int)
            k = np.unique(half)
            m = [np.median(r[half == i]) for i in k]
            bad = {i for a, b, x, y in zip(k, k[1:], m, m[1:]) if b == a + 1 and abs(turn(y - x)) >= 3 for i in (a, b)}
            stay = ~np.isin(half, list(bad))
            gone, every = gone + len(bad), every + len(k)
            if stay.sum() >= 8:
                kept.append(p | {c: p[c][stay] for c in ("t", "bearing", "height", "mast")})
        new = score(recorder, kept)
        by = turn(new["north"] - float(given[recorder]["north"]))
        most = max(most, abs(by))
        print(
            f"{recorder} north {new['north']} +- {new['north_error']} without {gone} of {every} half minutes, {by:+.1f} against {given[recorder]['north']} +- {given[recorder]['north_error']} with them",
            flush=True,
        )
    print(f"{len(given)} norths, none moves by more than {most:.1f} degrees")


def two_questions():
    """Did a recorder turn when it fell over? And would HAT2019-378 fit the ships with its hydrophones as the guide has them?"""
    some, days = load(), {}
    for r in csv.DictReader((HERE / "moved.csv").open()):
        days.setdefault(r["recorder"], []).append(r["from"])
    for r, falls in days.items():
        good = settle(some[r])[2]
        for a, b in itertools.pairwise(["0", *falls, "9"]):
            part = [p for p in good if a <= p["recording"] < b]
            if part:
                best, ships = solve(part)
                print(
                    f"{r} {'from ' + a if a > '1' else 'at first':13} {len(ships):2d} ships, north {turn(best.x[0]):6.1f}, misses {middle(np.abs(np.concatenate(missed(best.x, part, ships))))}"
                )
            else:
                print(f"{r} from {a} no ship")
    for name, change in (("as the guide has them", MISTAKES["a level hydrophone and the corner swapped"]), ("as we took them", None)):
        row = score("HAT2019-378", load(change)["HAT2019-378"], errors=False)
        print(
            f"HAT2019-378, hydrophones {name}: {row['left_out']} of {row['left_out'] + row['recordings']} recordings left out, the others miss by {row['miss']}"
        )


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    if what == "days":
        days(pathlib.Path(rest[0]), rest[1:])
    elif what == "passes":
        passes(pathlib.Path(rest[0]))
    elif what == "hear":
        hear(pathlib.Path(rest[0]), int(rest[1]))
    elif what == "keep":
        keep(pathlib.Path(rest[0]))
    elif what == "floor":
        floor()
    elif what == "fit":
        fit()
    elif what == "break":
        spoil(int(rest[0]) if rest else 1)
    elif what == "chance":
        chance(int(rest[0]), int(rest[1]))
    elif what == "questions":
        two_questions()
    elif what == "jumps":
        jumps()
    elif what == "picture":
        picture()
