"""Sensitivity analysis for #2986. Use a disposable checkout, never the main worktree.

python without.py compare /tmp/touched-run
python without.py filter /tmp/touched-run days directions both

Rows are omitted from input files in /tmp/touched-{days,directions,both}, not
from program output.
The checkout must include the history of c89d8fff0d. Use NumPy. Compare
extracts two small historic panels via local git show; it fetches nothing.
Mode "all" means the published inputs. Execute the commands in studies.csv
from each disposable root; D, OUT and out refer to a new scratch directory.
The scorer's seeds are unchanged. Where the source inputs were identical,
the labelled output is reused, not counted as another independent run.

The day flag is a sensitivity screen, not proof of species. Rows with an
unknown calibration stay. Compare the same whale-minute rays after fitting
both arrays; only bearing counts for bearing-only analyses. For scan products
and quartiles (bearing is absolute after the free turn and mirror); "wrong"
requires >=20 reciprocal minute matches on >=5 days for that quantity.
Unmatched products are days-only, not evidence that the array was right.
The ledger in each copy lists omitted deployment-dates, counts and hashes;
checks.json records adjusted pins. The rows are counted in the ledger.
"""

import collections, csv, gzip, hashlib, io, json, math, re, shutil, subprocess, sys
from functools import cache
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
WM = HERE.parent
OUT = HERE / "verticals.csv"


def rows(p):
    with (gzip.open if p.suffix == ".gz" else open)(p, "rt", newline="") as f:
        yield from csv.DictReader(f)


REC = {r["recorder"]: r for r in rows(WM / "recorders.csv")}
MOVES = list(rows(WM / "moved.csv"))
BAD = {(r["recorder"], r["day"] if "day" in r else r["date"]) for r in rows(WM / "days.csv") if r["kind"] == "other"}
assert len(BAD) == 18


def periods(rec):
    return [dict(REC[rec], **{"from": "00000000"})] + sorted([r for r in MOVES if r["recorder"] == rec], key=lambda r: r["from"])


@cache
def period(rec, day):
    return max(r["from"] for r in periods(rec) if r["from"] <= day)


def calrow(rec, day):
    if rec not in REC:
        return rec, ""
    return rec, period(rec, day)


def deployment(site, amar, day):
    site = site.lower()
    if site.startswith(("aeon", "nec", "ae2")) or day >= "20220101" and site not in ("wil", "hat", "ble", "vac", "chb", "jax", "sav"):
        if "aeon1" in site or site == "nec":
            return dict(zip(("511", "700", "370"), ("2022", "2023", "2024"))).get(amar, "outside")
        if site.startswith(("aeon2", "ae2")) and amar == "705":
            return "AE22023-705"
        return "outside"
    options = [k for k in REC if k.lower().startswith(site[:3]) and k.endswith("-" + amar)]
    if len(options) == 1:
        return options[0]
    if site == "vac" and amar == "510":
        return "VAC2018-510" if day < "20191001" else "VAC2019-510"
    if site == "chb" and amar == "507":
        return "CHB2017-507" if day < "20180701" else "CHB2018-507"
    return "outside"


# Reconstruct unit rays with lander.azel's basis, invert our array to get
# delays, and solve those delays with the historical calibration. Align the
# frames exactly as check.py:279–295 (polar factor, then shortest up rotation).
def measured(e):
    pos = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float) * 0.589 / (2 * math.sqrt(2))

    def shape(corner, arms):
        return np.stack([pos[h] - pos[corner] for h in (1, 2, 3, 0) if h != corner]) / np.array(arms)[:, None]

    arrays = []
    known = json.loads((e / "start-stop/others-array.json").read_text())
    for fname in ("start-stop/array.json", "start-stop/others-array.json", "adeon/calibration.json"):
        for name, c in json.loads((e / fname).read_text()).items():
            rec = name if name in REC else deployment(name[:3], name[-3:], "20200101")
            if fname == "adeon/calibration.json":
                # CHB507 and VAC510 were redeployed; match all nine entries of T.
                (rec,) = [k for k, t in known.items() if np.allclose(t["T"], c["T"], atol=1e-6, rtol=0)]
            if rec in REC:
                arrays.append((fname, rec, np.array(c["T"]), np.array(c["up"])))
    # Native mast up, corner channel 3, not any #2069 fit: adeon_listener.py:383–386,
    # adeon-onsets/acoustic.py:20–22. A common arm scale cancels in the direction.
    for rec in REC:
        if rec[:3] in ("BLE", "SAV", "VAC", "JAX", "HAT", "WIL", "CHB"):
            arrays.append(("native-mast", rec, shape(2, [1.0, 1.0, 1.0]), np.array([0.0, 0.0, 1.0])))
    reference = {}
    for line in (WM / "directions.txt").read_text().splitlines()[1:]:
        fields = line.split("|")
        reference[fields[0].split()[0]] = tuple(map(int, fields[1].split()))
    by_rec = collections.defaultdict(list)
    for source, rec, T, u in arrays:
        by_rec[rec].append((source, T, u))
    for rec, versions in by_rec.items():
        r = REC[rec]
        matrix = shape(int(r["corner"]) - 1, [float(r[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")])
        angles = collections.defaultdict(list)
        for x in rows(WM / "minutes" / (rec + ".csv.gz")):
            if x["bearing"] and x["height"] and int(x["clicks"]):
                # tables.py:42–44,125: the public compass adds a quarter turn.
                angles[period(rec, x["recording"][:8])].append((float(x["bearing"]) - 90, float(x["height"])))
        for m in periods(rec):
            lean, toward = np.radians([float(m["lean"]), float(m["toward"])])
            up = np.array([np.sin(lean) * np.cos(toward), np.sin(lean) * np.sin(toward), np.cos(lean)])
            key = m["from"]
            points = angles[key]
            if not points:
                for source, T, u in versions:
                    yield dict(table=source, recorder=rec, start=key, minutes=0, method="no active minutes", doubtful="unknown")
                continue
            az, h = np.radians(points).T
            x = np.cross(up, [1, 0, 0] if abs(up[0]) < 0.9 else [0, 1, 0])
            x /= np.linalg.norm(x)
            rays = (np.cos(h) * np.cos(az))[:, None] * x + (np.cos(h) * np.sin(az))[:, None] * np.cross(up, x) + np.sin(h)[:, None] * up
            delays = np.linalg.solve(matrix, rays.T).T
            for source, T, u in versions:
                b = delays @ T.T
                b /= np.linalg.norm(b, axis=1)[:, None]
                left, _, right = np.linalg.svd(T @ np.linalg.inv(matrix))
                turn = left @ right
                b = b @ turn
                old = u @ turn
                old /= np.linalg.norm(old)
                down = old @ up < 0
                if down:
                    old = -old
                i, j, k = np.cross(old, up)
                K = np.array([[0, -k, j], [k, 0, -i], [-j, i, 0]])
                b = b @ (np.eye(3) + K + K @ K / (1 + old @ up)).T
                h2 = np.arcsin(np.clip(b @ up, -1, 1))
                height = np.degrees(np.median(abs(h2 - h)))
                signed = np.degrees(np.median(abs((-h2 if down else h2) - h)))
                az2 = np.arctan2(b @ np.cross(up, x), b @ x)
                bearing = np.degrees(np.median(abs((az2 - az + np.pi) % (2 * np.pi) - np.pi)))
                label = rec + ("+" + key if key != "00000000" else "")
                ref = reference.get(label) if source.startswith("start-stop/") else None
                yield dict(
                    table=source,
                    recorder=rec,
                    start=key,
                    minutes=len(points),
                    height_deg=round(height, 4),
                    bearing_deg=round(bearing, 4),
                    signed_height_deg=round(signed, 4),
                    upside_down=int(down),
                    height_bad=int(height >= 10),
                    bearing_bad=int(bearing >= 5),
                    doubtful="yes" if height >= 10 or bearing >= 5 else "no",
                    reference_height=ref[0] if ref else "",
                    reference_bearing=ref[1] if ref else "",
                    method="unit rays from active minutes; physical turn and mirror, check.py:279–295",
                )


# In scan.py products both heading.py:68–70 and pace_after.py:167–182
# enumerate the sperm-filtered list, in order. Never borrow IDs from far.py.
def match_echo(e):
    base = e / "adeon"
    interval = {(r["recording"], r["whale"]): float(r["pace"]) for p in base.glob("pace-ranged-*.csv") for r in rows(p)}
    own = {}
    mins = collections.defaultdict(dict)
    for rec in ("BLE2017-501", "BLE2018-508", "BLE2018-384", "BLE2019-705"):
        for r in rows(WM / "whales" / (rec + ".csv.gz")):
            if r["interval"]:
                own[REC[rec]["amar"] + "." + r["recording"], r["whale"]] = float(r["interval"])
        for r in rows(WM / "minutes" / (rec + ".csv.gz")):
            if int(r["clicks"]):
                mins[REC[rec]["amar"] + "." + r["recording"], r["whale"]][int(r["minute"])] = r
    own_by = collections.defaultdict(list)
    for k in own:
        own_by[k[0]].append(k)
    # A window in heading is 30 s; season.py:14 switches it to 60 s.
    for d in (base, base / "corrected", e.parent / "rawpins"):
        forecast = d.name == "rawpins"
        tables = (
            ("2017-2018", "2018-2019", "2019-2020")
            if forecast
            else ("heading-windows", "season-windows", "season-minutes", "first-minutes", "vertical-minutes", "vertical-forecasts")
        )
        for name in tables:
            path = d / (name + (".csv.gz" if forecast else ".csv"))
            pub = collections.defaultdict(lambda: collections.defaultdict(list))
            groups = {}
            if not path.exists():
                continue
            for r in rows(path):
                file = r["recording"].removesuffix(".flac")
                k = (file, r["whale"])
                a = deployment((r.get("site") or r["station_day"])[:3], file[4:7], file[8:16])
                groups[file] = calrow(a, file[8:16])
                if name == "vertical-forecasts":
                    # depth-yield/plan.md:60–62: midpoint of [t-66,t-6).
                    m = (int(r["second"]) - 36) // 60
                    r["depth"] = r["depth_m"]
                else:
                    m = int(r["minute"]) if "minute" in r else int(r["window"]) // (2 if name == "heading-windows" else 1)
                pub[k][m].append(r)
            edges = [(k, w) for k in pub if k in interval for w in own_by[k[0]] if abs(interval[k] / own[w] - 1) <= 0.02 and pub[k].keys() & mins[w].keys()]
            left = collections.Counter(k for k, w in edges)
            right = collections.Counter(w for k, w in edges)
            data = {g: [] for g in groups.values()}
            for k, w in edges:
                if left[k] != 1 or right[w] != 1:
                    continue
                for m, r in sorted(pub[k].items()):
                    q = mins[w].get(m)
                    if not q:
                        continue
                    b = None
                    if r[0].get("bearing") and q["bearing"]:
                        ang = float(r[0]["bearing"]) if forecast else math.degrees(np.angle(np.mean([np.exp(1j * float(x["bearing"])) for x in r])))
                        b = (ang, float(q["bearing"]))
                    dep = np.median([float(x["depth"]) for x in r]) - float(q["depth"]) if q["depth"] and r[0]["depth"] else None
                    ratio = (
                        np.median([float(x["range"]) for x in r]) / float(q["range"]) if q["range"] and float(q["range"]) > 0 and r[0].get("range") else None
                    )
                    data[groups[k[0]]].append((k[0][8:16], dep, ratio, b))
            for g, vals in sorted(data.items()):
                result = dict(
                    table=str(path.relative_to(e.parent if forecast else e)),
                    recorder=g[0],
                    start=g[1],
                    method="unique reciprocal track interval within 2%, shared active minute"
                    if g[0].startswith("BLE")
                    else "unknown: no published scan-track intervals",
                    matched_minutes=len(vals),
                    matched_days=len({v[0] for v in vals}),
                )
                if name == "vertical-forecasts":
                    result["method"] += "; fitted midpoint t−36 s, not a minute mean"
                for i, typ, center, limit in [(1, "depth_m", 0, 50), (2, "range_ratio", 1, 0.15), (3, "bearing_deg", 0, 5)]:
                    z = [v for v in vals if v[i] is not None]
                    n = len(z)
                    days = len({v[0] for v in z})
                    x = np.array([v[i] for v in z])
                    result[typ + "_n"] = n
                    result[typ + "_days"] = days
                    if n and i == 3:
                        # As check.py:54–57, find the mirror and turn maximizing the
                        # number within four degrees; report absolute residuals.
                        a, b = x.T
                        u = np.arange(-180, 180, 2)
                        idx = np.arange(0, n, max(1, n // 400))
                        scores = []
                        for sign in [1, -1]:
                            delta = abs((sign * a[idx, None] + u - b[idx, None] + 180) % 360 - 180)
                            scores.append((delta < 4).sum(axis=0))
                        s, t = np.unravel_index(np.argmax(scores), (2, len(u)))
                        result.update(mirror=(1, -1)[s], turn=int(u[t]))
                        x = abs(((1, -1)[s] * a + u[t] - b + 180) % 360 - 180)
                    if n:
                        q = np.percentile(x, [25, 50, 75])
                        result.update({typ + "_" + key: round(v, 5) for key, v in zip(("q25", "median", "q75"), q)})
                    result[typ + "_status"] = "unknown" if n < 20 or days < 5 else "wrong" if abs(q[1] - center) > limit else "agrees"
                yield result


def compare(e):
    # #2576 uses three small files removed from later revisions of main.
    pinned = e.parent / "rawpins"
    pinned.mkdir(exist_ok=True)
    for season in ("2017-2018", "2018-2019", "2019-2020"):
        dst = pinned / (season + ".csv.gz")
        if not dst.exists():
            spec = "86cef5605ad8c6e630f469d9fe4bfed315eadfaa:experiments/forecast/" + dst.name
            dst.write_bytes(subprocess.check_output(["git", "show", spec], cwd=e))
    # #2370's post-review panel at #2325 is the corrected first season.
    third = e.parent / "third"
    third.mkdir(exist_ok=True)
    for kind in ("minutes", "pairs"):
        dst = third / f"third-{kind}.csv.gz"
        if not dst.exists():
            spec = "56dd0e1f92c344e6cb89f69f016a05bb2238bd0f:experiments/leaders/" + dst.name
            dst.write_bytes(subprocess.check_output(["git", "show", spec], cwd=e))
    assert gzip.decompress((third / "third-minutes.csv.gz").read_bytes()) == (e / "adeon/corrected/first-minutes.csv").read_bytes()
    result = [*measured(e), *match_echo(e)]
    result.extend([dict(r, table="third/third-minutes.csv.gz") for r in result if r["table"] == "adeon/corrected/first-minutes.csv"])
    files, dates = index_files()
    for name in (
        "adeon/neighbours-days.csv",
        "adeon/later-forecasts.csv",
        "adeon/season-dives.csv",
        "adeon/tide-depth-development.csv",
        "adeon/tide-depth-test.csv",
        "dive-starts/events.csv",
        "unseen-turns/fine-windows.csv",
        "depth-elsewhere/escarpment-halves.csv",
        "depth-elsewhere/elsewhere-halves.csv",
    ):
        units = {calrow(*identity(row, files, dates)) for row in rows(e / name)}
        for rec, start in sorted(units):
            result.append(
                dict(
                    table=name,
                    recorder=rec,
                    start=start,
                    matched_minutes=0,
                    matched_days=0,
                    depth_m_status="unknown",
                    range_ratio_status="unknown",
                    bearing_deg_status="unknown",
                    method="no common track identifier + interval + active minute; days only",
                )
            )
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in result for k in r)))
        w.writeheader()
        w.writerows(result)


# A day criterion is always attached to a deployment, never to the date alone.
# Match exact AMAR + UTC stamp first. Short station-day rows are resolved by
# the station, recording IDs and deployment boundaries of the associated panel.
def index_files():
    files = {}
    dates = collections.defaultdict(set)
    for rec, v in REC.items():
        for row in rows(WM / "recordings" / (rec + ".csv.gz")):
            stamp = row["recording"][:15]
            files[v["amar"][-3:], stamp] = rec
            dates[rec[:3].lower(), stamp[:8]].add(rec)
    return files, dates


STAMP = re.compile(r"20\d{6}T\d{6}")
UNIT = re.compile(r"amar(\d{3})", re.I)


def identity(row, files, dates):
    source = row.get("recording") or row.get("primary_recording") or row.get("file") or row.get("first") or ""
    label = row.get("recorder") or row.get("deployment") or row.get("station") or ""
    sd = row.get("station_day", "")
    site = (row.get("site") or sd or label or row.get("season") or source.split("/")[0])[:3].lower()
    stamp = STAMP.search(source)
    day = stamp[0][:8] if stamp else (sd[-8:] or row.get("date", "").replace("-", ""))
    if label in REC:
        return label, day
    unit = UNIT.search(source) or UNIT.search(label)
    amar = unit[1] if unit else label[-3:] if label[-3:].isdigit() else ""
    if stamp and (amar, stamp[0]) in files:
        return files[amar, stamp[0]], day
    # Reused serial numbers on unrelated AEON deployments are not ADEON.
    if day >= "20210101" and amar != "371":
        return "outside", day
    if amar:
        rec = deployment(site, amar, day)
        if rec != "outside":
            return rec, day
        opts = [k for k in REC if k.endswith("-" + amar)]
        if len(opts) == 1:
            return opts[0], day
    opts = dates.get((site, day), set())
    if len(opts) == 1:
        return next(iter(opts)), day
    return "outside", day


# Key = input path relative to experiments, value = calibration family.
# An unknown echo-fit is never replaced with an unrelated far.py fit.
def panels():
    p = {}
    for f in (
        "heading-windows heading-pairs heading-days season-windows season-pairs season-recordings formation-days vertical-recordings vertical-minutes season-minutes first-minutes first-pairs vertical-forecasts season-dives test-files season-files season-forecasts later-forecasts neighbours-days neighbours-bins tide-depth-development tide-depth-test"
    ).split():
        p["adeon/" + f + ".csv"] = "days"
    p["adeon/first-minutes.csv"] = "scan"
    for f in "heading-windows season-windows strict echo-strict vertical-forecasts".split():
        p["adeon/corrected/" + f + ".csv"] = "scan"
    for f in "pace-test-ble pace-test-other pace-test-third pace-development pace-late length-development length-test".split():
        p["adeon/" + f + ".csv"] = "far"
    for f in "dive-starts/events.csv dive-starts/onsets.csv unseen-turns/fine-windows.csv unseen-turns/fine-pairs.csv adeon-wideband-ipi-days.csv depth-elsewhere/escarpment-halves.csv depth-elsewhere/elsewhere-halves.csv".split():
        p[f] = "days"
    for f in "id-twoarrays.csv id-twoarrays-extra.csv id-twoarrays-main-marks.tsv id-twoarrays-extra-marks.tsv id-mutual-distances.jsonl adeon-onsets/results/decisions.csv".split():
        p[f] = "native"
    for f in "aeon/pace.csv aeon/tracks.csv.gz aeon/sides-tracks.csv.gz aeon/last-tracks.csv.gz aeon/inner-tracks.csv.gz aeon/again-tracks.csv.gz aeon/course-tracks.csv.gz aeon/third-tracks.csv.gz adeon/far-development.csv.gz adeon/far-test.csv.gz adeon/far-first-test.csv.gz instruments/pace-other.csv instruments/course-other.csv crowd-pace/atlantic.csv.gz crowd-pace/atlantic-even.csv.gz crowd-pace/known/coast.csv.gz".split():
        p[f] = "far"
    p["crowd-pace/known/loss-real.csv.gz"] = "far"
    p["adeon/first-pairs.csv"] = "scan"
    p["start-stop/others.csv.gz"] = "height"
    p["start-stop/react-test.csv.gz"] = "react"
    for year in ["2022", "2024"]:
        for part in ("events", "recordings"):
            p["start-stop/" + year + "-" + part + ".csv"] = "axis"
    for year in ["2017-2018", "2018-2019", "2019-2020"]:
        p["../rawpins/" + year + ".csv.gz"] = "scan"
    for kind in ("minutes", "pairs"):
        p["../third/third-" + kind + ".csv.gz"] = "scan"
    p["adeon-wideband-ipi-days.csv"] = "ipi"
    return p


def keep_rules():
    tab = {(r["table"], r["recorder"], r["start"]): r for r in rows(OUT)}

    @cache
    def reject(f, kind, rec, day):
        if not rec in REC:
            return False
        period_key = period(rec, day)
        if kind == "scan":
            table = f.removeprefix("../").replace("first-pairs", "first-minutes").replace("third-pairs", "third-minutes")
            r = tab.get((table, rec, period_key))
            return bool(r and "wrong" in (r["depth_m_status"], r["bearing_deg_status"], r["range_ratio_status"]))
        if kind == "days":
            return False
        if kind == "react":
            kind = "axis" if rec.isdigit() else "other-axis"
        source = {
            "axis": "start-stop/array.json",
            "height": "start-stop/others-array.json",
            "other-axis": "start-stop/others-array.json",
            "native": "native-mast",
            "far": "adeon/calibration.json",
        }[kind]
        r = tab.get((source, rec, period_key))
        # #1782 and the same tracks in #2613: no saved far.pkl fit at
        # JAX511 or HAT501. The #2069 fit is an explicit site-level
        # sensitivity screen on these two, not a reconstruction of far.pkl.
        if f == "adeon/far-test.csv.gz" and not r and rec in ("JAX2018-511", "HAT2018-501"):
            r = tab.get(("start-stop/others-array.json", rec, period_key))
        if not r or r["doubtful"] == "unknown":
            return False
        # Pure inversion does not change the angle between two bearings.
        return r["bearing_bad"] == "1" or (kind in ("height", "native") and r["height_bad"] == "1") or (kind == "height" and r["upside_down"] == "1")

    return reject


def lines_of(f, raw):
    stream = io.StringIO(raw.decode("utf-8"), newline="")
    if f.endswith(".jsonl"):
        for line in stream:
            yield line, json.loads(line)
    elif f.endswith(".md"):
        for line in stream:
            m = re.match(r"^\| `([0-9-]+)` \| `([A-Z]+)` \| `ADEON([34])`", line)
            if not m:
                yield line, None
                continue
            site = m[2]
            unit = {"BLE": "384 705", "SAV": "509 679", "WIL": "504 532", "CHB": "507 706", "VAC": "510 510", "JAX": "511 495", "HAT": "501 378"}[site].split()[
                int(m[3]) - 3
            ]
            yield line, dict(date=m[1], deployment=site + unit)
    else:
        keys = next(stream)
        yield keys, None
        delim = "\t" if f.endswith(".tsv") else ","
        header = next(csv.reader([keys], delimiter=delim))
        for line in stream:
            cells = next(csv.reader([line], delimiter=delim))
            if len(cells) != len(header):
                raise ValueError((f, line[:60]))
            yield line, dict(zip(header, cells))


def filter_inputs(src, targets, only=None):
    files, dates = index_files()
    reject = keep_rules()
    p = panels()
    p["../theories/current/adeon-click-attribution.md"] = "native"
    ledgers = {m: json.loads((dst / "ledger.json").read_text()) if only else {} for m, dst in targets.items()}
    for f, kind in p.items():
        if only and f not in only:
            continue
        original = src / "experiments" / f
        blob = original.read_bytes()
        raw = gzip.decompress(blob) if f.endswith(".gz") else blob
        base = hashlib.sha256(blob).hexdigest()
        stats = collections.Counter()
        removed = collections.defaultdict(collections.Counter)
        # Accumulate byte offsets, not copies of retained rows.
        cut = {m: [] for m in targets}
        off = 0
        last = None
        for line, r in lines_of(f, raw):
            end = off + len(line.encode())
            if r is not None:
                token = (
                    r.get("recording"),
                    r.get("primary_recording"),
                    r.get("file"),
                    r.get("recorder"),
                    r.get("first"),
                    r.get("station_day"),
                    r.get("date"),
                    r.get("deployment"),
                )
                if token != last:
                    rec, day = identity(r, files, dates)
                    source = f
                    if kind == "ipi":
                        # adeon_wideband_ipi_extract.py:129–149 derives the
                        # primary count and depth from these minute tables.
                        panel = {"2017-2018": "season", "2018-2019": "first", "2019-2020": "vertical"}[r["season"]]
                        source = "adeon/" + panel + "-minutes.csv"
                    dropday = (rec, day) in BAD
                    dropdir = reject(source, "scan" if kind == "ipi" else kind, rec, day)
                    if r.get("first", "").startswith("AMAR"):
                        other, d = identity({"file": r["second"]}, files, dates)
                        dropday |= (other, d) in BAD
                        dropdir |= reject(f, kind, other, d)
                    last = token
                stats["all"] += 1
                if rec == "outside":
                    stats["unresolved"] += 1
                for mode in targets:
                    if (mode != "directions" and dropday) or (mode != "days" and dropdir):
                        if cut[mode] and cut[mode][-1][1] == off:
                            cut[mode][-1][1] = end
                        else:
                            cut[mode].append([off, end])
                        removed[mode][rec + "@" + day] += 1
            off = end
        for mode, dst in targets.items():
            path = dst / "experiments" / f
            if cut[mode]:
                b = bytearray()
                off = 0
                for start, end in cut[mode]:
                    b.extend(raw[off:start])
                    off = end
                b.extend(raw[off:])
                data = gzip.compress(b, compresslevel=2, mtime=0) if f.endswith(".gz") else b
                path.write_bytes(data)
                new = hashlib.sha256(data).hexdigest()
            else:
                new = base
                if only:
                    path.write_bytes(blob)
            ledgers[mode][f] = dict(
                all=stats["all"],
                left=stats["all"] - sum(removed[mode].values()),
                unresolved=stats["unresolved"],
                removed=removed[mode],
                original=base,
                filtered=new,
            )
    for mode, dst in targets.items():
        ledger = ledgers[mode]
        (dst / "ledger.json").write_text(json.dumps(ledger, indent=2))
        if not only:
            adjust_checks(dst, ledger)


def adjust_checks(dst, ledger):
    changes = {}
    digests = {r["original"]: r["filtered"] for r in ledger.values() if r["original"] != r["filtered"]}

    def replace(name, pairs):
        path = dst / "experiments" / name
        raw = path.read_text()
        new = raw
        for a, b in pairs:
            if a not in raw:
                raise ValueError((name, a))
            new = new.replace(a, b)
        path.write_text(new)
        changes.setdefault(name, []).extend(a for a, b in pairs)

    # Only update a checksum if the pinned digest matches the exact source file.
    for path in (dst / "experiments").rglob("*"):
        if path.suffix not in (".py", ".sha256") and path != dst / "experiments/level-neighbours/plan.md":
            continue
        raw = path.read_text()
        new = re.sub("[0-9a-f]{64}", lambda m: digests.get(m[0], m[0]), raw)
        if raw != new:
            path.write_text(new)
            changes[str(path.relative_to(dst / "experiments"))] = ["SHA256"]
    if ledger["adeon/vertical-forecasts.csv"]["original"] in digests:
        replace("depth-refresh/score.py", [(" or len(rows) != 629", "")])
        replace("descent-asymmetry/score.py", [(" and len(known) == 90", "")])
    if ledger["adeon/heading-windows.csv"]["original"] in digests:
        replace(
            "adeon/heading_leverage.py",
            [
                (
                    'if (count(parts), len(keys)) != (target_n, target_days):\n            raise ValueError(f"{subset}: published totals differ")',
                    'print("published totals:", target_n, target_days)',
                ),
                ("close(subset, ratio(parts), target_score)", 'print("filtered; published target:", target_score)'),
                ("close(name, ratio(list(metrics[name].values())), target)", 'print("published target:", name, target)'),
                ('close(f"{label}, published two-day denominator share", share, 0.53, 0.005)', 'print("filtered share:", share)'),
            ],
        )
    if ledger["adeon/corrected/vertical-forecasts.csv"]["original"] in digests:
        replace(
            "level-neighbours/score.py",
            [
                ('subprocess.check_output(["git", "show", REV + ":" + path])', "Path(path).read_bytes()"),
                (" and len(rows) == 606", ""),
                (
                    "assert (main.sum(), moving.sum(), len(primary), len(control)) == (65, 88, 11, 11)",
                    'print("filtered counts", main.sum(), moving.sum(), len(primary), len(control))',
                ),
            ],
        )
    if ledger["../theories/current/adeon-click-attribution.md"]["original"] in digests:
        replace("adeon_opportunity_weighting.py", [("if len(rows) != 16 or excluded != 10 or sum(row[1] for row in rows) != 490590:", "if not rows:")])
    if ledger["adeon/later-forecasts.csv"]["original"] in digests:
        replace("pooled_course_power.py", [('raise SystemExit("the published rows do not come back")', 'print("published rows differ after exclusions")')])
    (dst / "checks.json").write_text(json.dumps(changes, indent=2))


def stage_auxiliary(dst, mode):
    # #2613 takes a single directory containing the ten input tables.
    parts = dst / "experiments"
    stage = dst.parent / ("touched-2613-" + mode)
    stage.mkdir(exist_ok=False)
    for line in (parts / "turns-elsewhere/inputs.sha256").read_text().splitlines():
        digest, source = line.split()
        table = parts / source.split("/experiments/")[1]
        assert hashlib.sha256(table.read_bytes()).hexdigest() == digest
        shutil.copyfile(table, stage / table.name)
    # Two company scores published both before and after the projection fix.
    # Keep both. In the corrected arm replace just the two input digests.
    other = dst / "corrected-replay"
    data = other / "experiments/adeon"
    data.mkdir(parents=True, exist_ok=False)
    for number, suffix in [(2443, "speed"), (2445, "straightness")]:
        program = (parts / ("adeon-company-" + suffix) / "score.py").read_text()
        for name in ("season-windows.csv", "heading-windows.csv"):
            old = parts / "adeon" / name
            new = old.parent / "corrected" / name
            if not (data / name).exists():
                shutil.copyfile(new, data / name)
            program = program.replace(hashlib.sha256(old.read_bytes()).hexdigest(), hashlib.sha256(new.read_bytes()).hexdigest())
        path = other / str(number)
        path.mkdir()
        (path / "score.py").write_text(program)


def prepare(src, modes):
    targets = {}
    for mode in modes:
        if mode not in ("days", "directions", "both"):
            raise ValueError(mode)
        dst = src.parent / ("touched-" + mode)
        dst.mkdir(exist_ok=False)
        for part in ("experiments", "theories", "rawpins", "third"):
            subprocess.run(["cp", "-cR" if sys.platform == "darwin" else "-R", src / part, dst / part], check=True)
        targets[mode] = dst
    filter_inputs(src, targets)
    stage_auxiliary(src, "all")
    for mode, dst in targets.items():
        stage_auxiliary(dst, mode)


if __name__ == "__main__":
    src = Path(sys.argv[2]).resolve()
    if sys.argv[1] == "compare":
        compare(src / "experiments")
    if sys.argv[1] == "filter":
        prepare(src, sys.argv[3:])
