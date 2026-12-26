"""Reconstruct #3137 near input windows and stratify fixed #3144 predictions."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys
import numpy as np


DIGEST = {
    "id-bandcopy-out3137-predictions": "3dc3edd999aafbb7eaf8e95e33aeea72dae5bf1a6f11ccfbb9bced0c29e1dc44",
    "id-bandcopy-sound-hold-queries": "75a68567fc9f6728aad5f6593906a09e34d1377a5a69eeee4977c96d28519d01",
    "hawaii-codas": "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0",
    "hawaii-codas-encounters": "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66",
    "hawaii-codas-minutes": "f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8",
    "recordings": "9b12d8fa7bd8d8cd094ae4f3cc8543f165268ffd33a12b58908ed565c8df2e47",
    "near": "971554627355299e2fff600de86c58c3d72a89d99e16e1f24dff6f9a26889143",
}


def read(root, name):
    b = (root/(name+".csv")).read_bytes()
    if sha256(b).hexdigest() != DIGEST[name]:
        raise ValueError(name)
    return list(csv.DictReader(b.decode().splitlines()))


def footprint(key, calls, minutes, enc):
    e, timestamp = key
    if len(calls[key]) != 1 or len(enc[e]) != 1:
        return None
    r = calls[key][0]
    start = float(timestamp)
    eligible = [v for v in minutes[e] if v[0] <= start]
    if not eligible:
        return None
    origin, file, seconds = max(eligible)
    if sum(v[0] == origin for v in eligible) != 1 or not file or start >= origin+seconds:
        return None
    pair = enc[e][0]["pair"].split()
    if not pair or not pair[0].isdigit():
        return None
    gaps = [float(g) for g in r["gaps_ms"].split()]
    if len(gaps)+1 != int(r["clicks"]) or any(g <= 0 or not np.isfinite(g) for g in gaps):
        return None
    at = start-origin+np.r_[0., np.cumsum(gaps)]/1000
    left = [round((t-.03)*500000) for t in at]
    if min(left) < 0 or max(left)+25000 > seconds*500000:
        return None
    return file, int(pair[0]), left


def classify(parts):
    if any(v is None for v in parts):
        return "unclear"
    file, ear, cuts = parts[0]
    common = False
    for other, channel, windows in parts[1:]:
        if file == other:
            common = True
            if ear == channel and any(abs(a-b) < 25000 for a in cuts for b in windows):
                return "intersect"
    return "file_only" if common else "disjoint"


def data(root, published):
    calls, minutes, enc = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in read(root, "hawaii-codas"):
        calls[r["encounter"], r["start"]].append(r)
    for r in read(root, "hawaii-codas-minutes"):
        minutes[r["encounter"]].append((float(r["start"]), r["file"], float(r["seconds"])))
    for r in read(root, "hawaii-codas-encounters"):
        enc[r["encounter"]].append(r)
    panel = {(r["encounter"], r["query"]): r for r in read(root, "id-bandcopy-sound-hold-queries")
             if r["window"] == "120" and r["method"] == "best"}
    preds = read(root, "id-bandcopy-out3137-predictions")
    assert len(panel) == len(preds) == len({(r["encounter"], r["query"]) for r in preds}) == 235
    cache = {}
    for r in preds:
        e = r["encounter"]
        q = panel[e, r["query"]]
        assert q["label"] == r["label"] and r["date"] == q["date"]
        keys = [(e, q[k]) for k in ("query", "recent", "older")]
        for k in keys:
            if k not in cache:
                cache[k] = footprint(k, calls, minutes, enc)
        parts = [cache[k] for k in keys]
        r["group"] = classify(parts)
        r["parts"] = dict(zip(keys, parts))
        if r["group"] != "unclear":
            assert enc[e][0]["field_encounter"] == r["field"]
        if r["group"] == "intersect":
            (file, channel, cuts), *refs = parts
            print("Intersection", r["field"], r["query"], r["label"],
                  [(j, 25000-abs(a-b)) for j,(f,c,w) in enumerate(refs)
                   if (file, channel) == (f,c) for a in cuts for b in w if abs(a-b) < 25000])
    if published is not None:
        files = read(published, "recordings")
        assert len(files) == len({r["sha256"] for r in files}) == len({Path(r["file"]).stem for r in files})
        manifest = {Path(r["file"]).stem for r in files}
        near = defaultdict(list)
        for r in read(published, "near"):
            near[r["encounter"], r["start"]].append(int(r["clicks"]))
        for key, part in cache.items():
            if part is not None:
                assert part[0] in manifest and near[key] == [len(part[2])]
    return preds


def metrics(rows):
    known = [r for r in rows if r["label"] != "unresolved"]
    y = np.array([int(r["label"] == "outside") for r in known])
    out = dict(n=len(rows), unresolved=len(rows)-len(known), resolved=len(known),
               outside=int(y.sum()), represented=len(known)-int(y.sum()),
               fields=len({r["field"] for r in known}),
               outside_fields=len({r["field"] for r in known if r["label"] == "outside"}))
    calls = {k:v for r in rows for k, v in r["parts"].items() if v is not None}
    out.update(calls=len(calls), files=len({v[0] for v in calls.values()}), clicks=sum(len(v[2]) for v in calls.values()))
    out["shared_reference_file"] = sum(len({v[0] for v in list(r["parts"].values())[1:]}) == 1
                                       for r in rows if r["group"] != "unclear")
    if known:
        for method in ("context", "sound"):
            p = np.array([float(r[method]) for r in known])
            assert ((p > 0) & (p < 1)).all()
            loss = -np.where(y, np.log(p), np.log1p(-p))
            out[method+"_loss"] = loss.mean()
            out[method+"_brier"] = np.mean((y-p)**2)
            for cls, name in enumerate(("represented", "outside")):
                if np.any(y == cls):
                    out[method+"_"+name+"_loss"] = loss[y == cls].mean()
        for stat in ("loss", "brier"):
            out[stat+"_gain"] = out["context_"+stat]-out["sound_"+stat]
    return out


def audit(rows):
    fields = sorted({r["field"] for r in rows})
    for group in ("all", "disjoint", "file_only", "intersect", "unclear"):
        panel = [r for r in rows if group == "all" or r["group"] == group]
        yield dict(group=group, scope="pooled", **metrics(panel))
        scores = []
        for f in fields:
            part = metrics([r for r in panel if r["field"] == f])
            yield dict(group=group, scope=f, **part)
            if part["resolved"]:
                scores.append(part)
            yield dict(group=group, scope="omit_"+f, **metrics([r for r in panel if r["field"] != f]))
        if scores:
            means = {k:np.mean([s[k] for s in scores]) for k in
                     ("context_loss","sound_loss","context_brier","sound_brier","loss_gain","brier_gain")}
            yield dict(group=group, scope="equal_field", fields=len(scores), **means)


if __name__ == "__main__":
    here = Path(__file__)
    root = Path(sys.argv[1]) if len(sys.argv)>1 else here.parent
    check = Path(sys.argv[2]) if len(sys.argv)>2 else None
    records = list(audit(data(root, check)))
    with here.with_suffix(".csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, list(dict.fromkeys(k for r in records for k in r)), lineterminator="\n")
        writer.writeheader()
        for row in records:
            writer.writerow({k:round(float(v), 9) if isinstance(v, np.floating) else v for k,v in row.items()})
