"""Conditional subset loss on fixed held-field forecasts, using the standard library."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from math import comb, exp, fsum, inf, isclose, log, log1p
from pathlib import Path
import csv
import sys

DIGESTS = {
    "id-bandcopy-out3137-predictions": "3dc3edd999aafbb7eaf8e95e33aeea72dae5bf1a6f11ccfbb9bced0c29e1dc44",
    "id-bandcopy-quality3137-predictions": "ef8fb7113804b67b3418a1bc8a89b5fb2fdf9a084e636a34efe91d153defef1e",
    "id-bandcopy-sound-hold-queries": "75a68567fc9f6728aad5f6593906a09e34d1377a5a69eeee4977c96d28519d01",
    "hawaii-codas-minutes": "f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8",
}
MODELS = ("context", "context_sound", "quality", "quality_sound")
SCORES = ("uniform",) + MODELS


def read(folder, stem):
    data = (folder/(stem+".csv")).read_bytes()
    if sha256(data).hexdigest() != DIGESTS[stem]:
        raise ValueError(stem)
    return list(csv.DictReader(data.decode().splitlines()))


def index(rows):
    out = {(r["encounter"], r["query"]): r for r in rows}
    assert len(out) == len(rows) == 235
    return out


def load(folder):
    raw = index(read(folder, "id-bandcopy-out3137-predictions"))
    adj = index(read(folder, "id-bandcopy-quality3137-predictions"))
    queries = index([r for r in read(folder, "id-bandcopy-sound-hold-queries")
                     if r["window"] == "120" and r["method"] == "best"])
    assert raw.keys() == adj.keys() == queries.keys()
    minutes = defaultdict(list)
    for r in read(folder, "hawaii-codas-minutes"):
        minutes[r["encounter"]].append((float(r["start"]), r["file"], float(r["seconds"])))
    rows = []
    for key, base in raw.items():
        quality, q = adj[key], queries[key]
        for k in ("field", "date", "label", "train_n", "train_outside"):
            assert base[k] == quality[k]
        assert q["label"] == base["label"] and q["date"] == base["date"]
        files = []
        for name in ("query", "recent", "older"):
            t = float(q[name])
            start, file, seconds = max(m for m in minutes[key[0]] if m[0] <= t)
            assert file and t < start+seconds
            files.append(file)
        row = dict(field=base["field"], disjoint=files[0] not in files[1:],
                   y={"turn": 0, "stay": 0, "outside": 1, "unresolved": None}[base["label"]])
        for model in ("context", "quality"):
            pred = base if model == "context" else quality
            for name, value in ((model, pred[model]), (model+"_sound", pred["sound"])):
                p = float(value)
                assert 0 < p < 1
                row[name] = log(p)-log1p(-p)
        rows.append(row)
    return rows


def loss(z, y):
    """Negative log probability per query conditional on exactly k outside."""
    k = sum(y)
    assert len(z) == len(y) and 0 < k < len(y)
    dp = [0.] + [-inf]*k
    for i, v in enumerate(z, 1):
        for j in range(min(i, k), 0, -1):
            a, b = dp[j], dp[j-1]+v
            dp[j] = max(a, b) + log1p(exp(-abs(a-b)))
    return (dp[k]-fsum(x for x, flag in zip(z, y) if flag))/len(y)


def checked(z, y):
    score = loss(z, y)
    assert isclose(score, loss([v+13. for v in z], y), abs_tol=1e-12, rel_tol=0.)
    assert isclose(score, loss([-v for v in z], [1-v for v in y]), abs_tol=1e-12, rel_tol=0.)
    if comb(len(y), sum(y)) <= 1000:
        total = fsum(exp(fsum(group)) for group in combinations(z, sum(y)))
        true = fsum(x for x, flag in zip(z, y) if flag)
        assert isclose(score, (log(total)-true)/len(y), abs_tol=1e-12, rel_tol=0.)
    return score


def field_score(rows):
    known = [r for r in rows if r["y"] is not None]
    y = [r["y"] for r in known]
    n, k = len(y), sum(y)
    keep = 0 < k < n
    out = dict(n=len(rows), unresolved=len(rows)-n, resolved=n, outside=k, represented=n-k,
               informative_fields=int(keep), scored=n if keep else 0)
    if keep:
        out["uniform"] = log(comb(n, k))/n
        assert isclose(out["uniform"], checked([0.]*n, y), abs_tol=1e-12, rel_tol=0.)
        for model in MODELS:
            out[model] = checked([r[model] for r in known], y)
    return out


def aggregate(parts, equal=False):
    out = {k:sum(r[k] for r in parts) for k in
           ("n", "unresolved", "resolved", "outside", "represented", "informative_fields", "scored")}
    weights = [(r, 1 if equal else r["scored"]) for r in parts if r["scored"]]
    for key in SCORES:
        out[key] = fsum(r[key]*w for r, w in weights)/sum(w for r, w in weights)
    return out


def report(rows):
    for group in ("all", "disjoint"):
        fields = {f:field_score([r for r in rows if r["field"] == f and (group == "all" or r["disjoint"])])
                  for f in sorted({r["field"] for r in rows})}
        results = dict(fields)
        results["query_weighted"] = aggregate(fields.values())
        results["equal_field"] = aggregate(fields.values(), True)
        for f, r in fields.items():
            if r["scored"]:
                results["omit_"+f] = aggregate([v for k, v in fields.items() if k != f])
        for scope, out in results.items():
            if out["scored"]:
                for key in ("context", "quality"):
                    out[key+"_gain"] = out[key]-out[key+"_sound"]
            yield dict(panel=group, scope=scope, **out)


if __name__ == "__main__":
    here = Path(__file__)
    rows = list(report(load(Path(sys.argv[1]) if len(sys.argv)>1 else here.parent)))
    with here.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k:format(v, ".6f") if isinstance(v, float) else v for k,v in row.items()})
