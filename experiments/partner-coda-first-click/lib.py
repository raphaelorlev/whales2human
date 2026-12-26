"""Loaders for the partner-coda first-click study. See plan.md for every rule.

All times are seconds on the listener tag's own sensor clock (S06 sample index / fs),
which is also the clock of the S19A coda times (TsTo)."""
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import s06  # noqa: E402  repository reader, default repair: faults, end, compass

SHA = {
    "retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
}
# (first, second): listed offset in seconds, first clock = second clock + offset (SOURCES.md S566C, #429; 091 from next-click.md)
PAIRS = {("119a", "119b"): 1870.17, ("061b", "061c"): 3833.84, ("078a", "078c"): 2466.84,
         ("090a", "090b"): 1449.72, ("091a", "091b"): 2000.24}
YEAR = {"119": "14"}
GROUP = {"119": "A", "091": "A", "078": "B", "090": "B", "061": "C"}  # encounter components, dive-risk.md table
CUT = {"078c": 16346.0}                  # record skips at 16,346 s: use only the part before
SKIP091A = (6432.0, 6443.23, 11.23)      # 091a sensor skip; click clock runs 11.23 s ahead after it


def full(tag):
    return "sw%s_%s" % (YEAR.get(tag[:3], "15"), tag)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check(path, name):
    got = sha(path)
    if got != SHA[name]:
        raise SystemExit(f"{name}: sha256 {got} differs from the pinned {SHA[name]}")


def prh_name(tag):
    return "%sprh%s.mat" % (full(tag), "13" if tag in ("133b", "134a") else "10")


def check_prh(folder, tag):
    """Compare a prh file with its pin in experiments/inputs.sha256."""
    pins = {}
    for line in open(HERE.parent / "inputs.sha256"):
        parts = line.split()
        if len(parts) == 2:
            pins[Path(parts[1]).name] = parts[0]
    name = prh_name(tag)
    got = sha(Path(folder) / name)
    if got != pins[name]:
        raise SystemExit(f"{name}: sha256 {got} differs from the pin {pins[name]}")


def codas(retag):
    """tag -> list of dicts: start, end, focal (1 own, 0 heard), n, icis, rec, tagon (h)."""
    check(retag, "retag.csv")
    out = defaultdict(list)
    for r in csv.DictReader(open(retag, encoding="utf-8")):
        tag = r["Tag"].removeprefix("sw")
        if r["Focal"] == "":
            continue
        n = int(float(r["nClicks"]))
        icis = [float(r["ICI%d" % i]) for i in range(1, min(n, 41))]
        try:
            h, m, s = (int(x) for x in r["TagOnTime"].split(":"))
        except ValueError:
            h = m = s = np.nan
        out[tag].append(dict(start=float(r["TsTo"]), end=float(r["TsTo"]) + float(r["Duration"]),
                             focal=int(float(r["Focal"])), n=n, icis=np.array(icis), rec=r["REC"],
                             tagon=h + m / 60 + s / 3600))
    for v in out.values():
        v.sort(key=lambda c: c["start"])
    return dict(out)


def coverage(cs):
    """Annotated spans: for each REC file of a tag, first coda start to last coda end."""
    span = defaultdict(lambda: [np.inf, -np.inf])
    for c in cs:
        s = span[c["rec"]]
        s[0], s[1] = min(s[0], c["start"]), max(s[1], c["end"])
    return sorted(tuple(v) for v in span.values())


def inside(spans, a, b):
    return any(s <= a and b <= e for s, e in spans)


def clicks(clall, tags):
    """tag -> sorted click times on the tag's sensor clock (S429C, wearer clicks)."""
    check(clall, "clall.txt")
    want = {full(t): t for t in tags}
    out = defaultdict(list)
    with open(clall) as f:
        next(f)
        for line in f:
            _, t, name, _ = line.split()[:4]
            name = name.strip('"')
            if name in want:
                t = float(t)
                if want[name] == "091a" and t > SKIP091A[1]:
                    t -= SKIP091A[2]
                out[want[name]].append(t)
    return {t: np.array(sorted(out[t])) for t in tags}


def depth(folder, tag):
    """Depth once a second (repaired by tools/s06.py), NaN where unusable."""
    m = s06.loadmat(str(Path(folder) / prh_name(tag)), variable_names=["p", "fs"])
    fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
    z = p[np.round(np.arange(int((len(p) - 1) / fs)) * fs).astype(int)]
    if tag in CUT:
        z = z[:int(CUT[tag])]
    if tag == "091a":
        z = z.copy()
        z[int(SKIP091A[0]) - 60:int(SKIP091A[1]) + 60] = np.nan  # guard around the skip
    return z


def match_offset(ca, cb, listed, window=60.0):
    """Offset (first - second) from codas logged on both tags: same click count, every ICI within 5 ms,
    start difference within `window` s of the listed offset. Returns median, n, spread."""
    d = []
    for x in ca:
        for y in cb:
            if x["n"] == y["n"] and x["n"] >= 3 and abs(x["start"] - y["start"] - listed) <= window:
                if np.max(np.abs(x["icis"] - y["icis"])) <= 0.005:
                    d.append(x["start"] - y["start"])
    d = np.array(d)
    if not len(d):
        return None, 0, None
    med = np.median(d)
    d = d[np.abs(d - med) <= 2.0]
    return float(np.median(d)), len(d), (float(d.min()), float(d.max()))
