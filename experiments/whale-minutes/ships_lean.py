"""How far does a recorder lean? From ships, where the echoes of whales are too few to tell.

  python3 ships_lean.py [FOLDER]     FOLDER holds ships-heard.csv.gz, ships-passed.csv.gz, recorders.csv and, if a recorder moved, moved.csv. Without it: the 32 recorders of this folder
  python3 ships_lean.py slope        how the sea floor slopes at each recorder, from GEBCO, to ships-slope.csv
  python3 ships_lean.py try RECORDER LEAN TOWARD [LEAN TOWARD ...]    how well do ships fit with this lean? The fit of ships.py, which looks at bearings only, and then the heights
  python3 ships_lean.py whales RECORDER LEAN TOWARD [...]             how far would the bearings and heights of whales in minutes/ move, if an upright recorder leaned like this?

How high the sound of a ship comes in depends on its distance. What goes round with its bearing is the lean: on one side ships seem too low, on the other too high. We fit both at
once: four heights for ships at 0.7, 2, 6 and 25 times the depth of the recorder, with straight lines between them, and the vertical. The error comes from leaving out one ship after
the other. The leans in recorders.csv come from clicks and their echoes (place.py) and are only printed beside it.

Rule, written before any ship was heard in the Gulf of Maine: the lean of the ships is used if its error is 4 degrees or less and it is at least twice its error. Otherwise the recorder
counts as upright, which means that we do not know. On a slope the sea floor does the same as a lean, because sound comes in steeper from the deep side. There it takes several years of
recorders at one place to tell the two apart."""

import collections
import csv
import gzip
import pathlib
import sys

import numpy as np
from scipy.optimize import least_squares

HERE = pathlib.Path(__file__).resolve().parent
AGREE, FEW, SHIPS = 0.65, 8, 5  # as in ships.py; directions in a recording; ships
FAR = np.log([0.7, 2, 6, 25])  # distance over depth
LARGEST, TIMES = 4.0, 2.0  # degrees; lean over error


def read(folder):
    """For each recorder its passages: ship, recording, directions in which it was heard, distance (m)"""
    heard, passed, out = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    for name, into, columns in (("heard", heard, ("second", "x", "y", "up", "agree")), ("passed", passed, ("second", "east", "north", "ship"))):
        with gzip.open(folder / f"ships-{name}.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                into[r["recorder"], r["recording"]].append([float(r[k]) for k in columns])
    for (recorder, recording), rows in heard.items():
        d, w = np.array(rows), np.array(passed[recorder, recording])
        d = d[(d[:, 4] > AGREE) & (d[:, 0] > w[0, 0]) & (d[:, 0] < w[-1, 0])]
        if len(d) >= FEW:
            away = np.hypot(*(np.interp(d[:, 0], w[:, 0], w[:, k]) for k in (1, 2)))
            out[recorder].append((int(w[0, 3]), recording, d[:, 1:4] / np.linalg.norm(d[:, 1:4], axis=1)[:, None], away))
    return out


def upright(a, b):
    return np.array([a, b, np.sqrt(max(1 - a * a - b * b, 1e-6))])


def vertical(lean, toward):
    lean, toward = np.radians([lean, toward])
    return upright(np.sin(lean) * np.cos(toward), np.sin(lean) * np.sin(toward))


def fit(some, deep):
    """Two parts of the vertical, and the heights at the four distances"""
    data = [(u, np.interp(np.log(away / deep), FAR, np.arange(4))) for *_, u, away in some]
    first = np.degrees(np.arctan2(1, np.exp(FAR))) + 2  # straight from the surface, and a little more. A weak vote where no ship was

    def cost(v):  # a recording counts like 12 directions of 4 degrees each, however long it is
        up = upright(*v[:2])
        misses = [(np.degrees(np.arcsin(np.clip(u @ up, -1, 1))) - np.interp(k, np.arange(4), v[2:])) / 4 * np.sqrt(12 / len(u)) for u, k in data]
        return np.concatenate([*misses, (v[2:] - first) / 10])

    begin = [(a, b, *first) for a, b in ((0, 0), (0.2, 0), (-0.2, 0), (0, 0.2), (0, -0.2))]
    return min((least_squares(cost, v, loss="cauchy", x_scale=[0.05, 0.05, 3, 3, 3, 3]) for v in begin), key=lambda s: s.cost).x


def lean(some, deep):
    """Lean, the bearing towards which the true vertical lies, error, heights at the four distances"""
    ships = sorted({p[0] for p in some})
    v, n = fit(some, deep), len(ships)
    without = np.array([fit([p for p in some if p[0] != s], deep)[:2] for s in ships])
    error = np.degrees(np.sqrt((n - 1) / n * ((without - without.mean(0)) ** 2).sum()))
    return np.degrees(np.arcsin(np.hypot(v[0], v[1]))), np.degrees(np.arctan2(v[1], v[0])), error, v[2:]


def times(folder, r):
    """The days from which a recorder leaned another way: from, until, lean, toward"""
    moved = folder / "moved.csv"
    late = [m for m in csv.DictReader(moved.read_text().splitlines()) if m["recorder"] == r["recorder"]] if moved.exists() else []
    begin = [("", r["lean"] or 0, r["toward"] or 0), *((m["from"], m["lean"], m["toward"]) for m in late)]
    return [(day, end, float(a), float(b)) for (day, a, b), end in zip(begin, [*(m["from"] for m in late), "9"], strict=True)]


def every(folder):
    passages = read(folder)
    slopes = {r["recorder"]: r for r in csv.DictReader((HERE / "ships-slope.csv").read_text().splitlines())}
    for r in csv.DictReader((folder / "recorders.csv").read_text().splitlines()):
        for day, end, known, toward in times(folder, r):
            some = [p for p in passages.get(r["recorder"], ()) if day <= p[1][:8] < end]
            name, ships, slope = r["recorder"] + (f"+{day}" if day else ""), len({p[0] for p in some}), slopes[r["recorder"]]
            if ships < SHIPS:
                print(f"{name:21s} {ships:2d} ships, too few", flush=True)
                continue
            a, b, error, _ = lean(some, float(r["depth_m"]))
            apart = np.degrees(np.arccos(min(vertical(a, b) @ vertical(known, toward), 1)))
            true = f", {(b - float(r['north'])) % 360:3.0f} from north" if r["north"] else ""
            print(
                f"{name:21s} {ships:2d} ships, {len(some):2d} recordings: {a:4.1f} toward {b:4.0f}{true}, error {error:4.1f}, {'use' if error <= LARGEST and a >= TIMES * error else '-  '}",
                f"| recorders.csv {known:4.1f} toward {toward:4.0f}, apart {apart:4.1f}",
                f"| sea floor slopes by {slope['degrees']}, up towards {slope['up_towards']} from north",
                flush=True,
            )


def slope():
    """A plane through the depths of GEBCO within 1.2 km. Four recorders of 2017 have no place in the archive and get that of the first one at their site"""
    import ships

    rows, done = {}, {}
    for name in ("recorders.csv", "gulf/recorders.csv"):
        every = list(csv.DictReader((HERE / name).read_text().splitlines()))
        for r in every:
            at = r if r["latitude"] else next(x for x in every if x["place"] == r["place"] and x["latitude"])
            lat, lon = round(float(at["latitude"]), 3), round(float(at["longitude"]), 3)
            if (lat, lon) not in done:
                area = ships.DEPTHS.format(lat - 0.03, lat + 0.03, lon - 0.04, lon + 0.04)
                text = ships.urllib.request.urlopen(area, timeout=120).read().decode()
                v = np.array([[float(x) for x in line.split(",")] for line in text.splitlines()[2:]])
                east, north = (v[:, 1] - lon) * ships.KM * np.cos(np.radians(lat)), (v[:, 0] - lat) * ships.KM
                k = np.hypot(east, north) < 1.2
                a, b, _ = np.linalg.lstsq(np.c_[east[k], north[k], np.ones(k.sum())], v[k, 2] / 1000, rcond=None)[0]
                done[lat, lon] = {
                    "degrees": round(float(np.degrees(np.arctan(np.hypot(a, b)))), 1),
                    "up_towards": round(float(np.degrees(np.arctan2(a, b)) % 360)),
                }
            rows.setdefault(r["recorder"], {"recorder": r["recorder"], "place": r["place"]} | done[lat, lon])
    ships.write(HERE / "ships-slope.csv", list(rows.values()))


def attempt(recorder, tries):
    """With each lean: where the bearings alone put the recorder, how well they fit, and what is left of the heights of close ships (nearer than two depths) and far ones (five and more)"""
    import listen
    import ships

    deep = float(listen.recorders()[recorder]["depth_m"])
    for a, b in tries:
        new = vertical(a, b)
        some = ships.load(lambda name, s, u, up, new=new: (s, u, new if name == recorder else up))[recorder]
        best, theirs, good = ships.settle(some)
        near, far = [], []
        for p in good:
            away = ships.seen(p, best.x[3], best.x[4 + theirs.index(p["ship"])], best.x[1:3])[0]
            off = p["height"] - np.degrees(np.arctan2(deep - 5, away))
            near += list(off[away < 2 * deep])
            far += [np.median(off[away > 5 * deep])] if (away > 5 * deep).sum() >= 3 else []
        miss = np.median(np.abs(np.concatenate(ships.missed(best.x, good, theirs))))
        print(
            f"{recorder} leaning by {a:g} toward {b:g}: recorder {best.x[1]:+.0f} m east and {best.x[2]:+.0f} m north of its place, half of the bearings miss by {miss:.2f} or more,",
            f"half of the heights of close ships by {np.median(np.abs(near)):.1f} ({len(near)} directions), heights of far ships scatter by {np.std(far):.1f} ({len(far)} recordings)",
            flush=True,
        )


def whales(recorder, tries):
    """Bearings against a new zero, because north is fitted anew too"""
    with gzip.open(HERE / "minutes" / f"{recorder}.csv.gz", "rt") as f:
        b, h = np.array([(float(r["bearing"]), float(r["height"])) for r in csv.DictReader(f) if r["bearing"] and r["height"]]).T
    ray = np.stack([np.cos(np.radians(h)) * np.cos(np.radians(b)), np.cos(np.radians(h)) * np.sin(np.radians(b)), np.sin(np.radians(h))], 1)
    for lean, toward in tries:
        up = vertical(lean, toward)
        x = np.array([1, 0, 0]) - up[0] * up
        x /= np.linalg.norm(x)
        turned = np.arctan2(ray @ np.cross(up, x), ray @ x) - np.radians(b)
        bearing, height = np.abs(np.degrees(np.angle(np.exp(1j * (turned - np.angle(np.exp(1j * turned).mean())))))), np.degrees(np.arcsin(ray @ up))
        print(
            f"{recorder} leaning by {lean:g} toward {toward:g}, {len(b)} minutes of whales: bearings move by {np.median(bearing):.1f} in the middle, 95% by less than",
            f"{np.percentile(bearing, 95):.1f}. Heights by {np.median(np.abs(height - h)):.1f}, 95% by less than {np.percentile(np.abs(height - h), 95):.1f}.",
            f"More than 5 degrees below the horizon are {(height < -5).mean():.0%}, not {(h < -5).mean():.0%}",
        )


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or [""]
    if what == "slope":
        slope()
    elif what in ("try", "whales"):
        numbers = list(map(float, rest[1:]))
        (attempt if what == "try" else whales)(rest[0], list(zip(numbers[::2], numbers[1::2], strict=True)))
    else:
        every(pathlib.Path(what) if what else HERE)
