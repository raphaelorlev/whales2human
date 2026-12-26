"""Cross-fit #3137 same-age directional choices. No raw recordings."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def load(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Unrecognized file {path}")
    return list(csv.DictReader(data.decode().splitlines()))


def sound(rows):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    bank = {}
    for r in rows:
        key = r["encounter"], r["start"]
        assert key not in bank
        row = np.array(list(map(alphabet.index, r["row"])), float)-32
        tone = np.array(list(map(alphabet.index, r["tone"])), float).reshape(-1, 2) @ [64, 1]-2048
        bank[key] = row, tone / np.linalg.norm(tone)
    return bank


def margin(bank, query, recent, older):
    # Rebuild #3137's sound margin in chronological order as in #3144.
    row, tone = bank[query]
    x = row[2:-2]

    def match(key):
        y, u = bank[key]
        windows = np.stack([y[i:i+len(x)] for i in range(len(y)-len(x)+1)])
        denom = np.maximum(1e-9, np.linalg.norm(x)*np.linalg.norm(windows, axis=1))
        return np.max((windows @ x)/denom)/.28 + (tone @ u)/.08

    return round(float(match(recent)-match(older)), 3)


def panel(folder, catalogue):
    cases = load(folder/"same-age.csv", "cd4fe2e4a92c15a3ebfa1e7a2cf3920bc1c0566396547de73a2ffa9a96782736")
    bank = sound(load(folder/"near.csv", "971554627355299e2fff600de86c58c3d72a89d99e16e1f24dff6f9a26889143"))
    files = {Path(r["file"]).stem for r in load(folder/"recordings.csv",
             "9b12d8fa7bd8d8cd094ae4f3cc8543f165268ffd33a12b58908ed565c8df2e47")}
    enc = {r["encounter"]: r for r in load(catalogue/"hawaii-codas-encounters.csv",
           "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66")}
    minutes = defaultdict(list)
    for r in load(catalogue/"hawaii-codas-minutes.csv", "f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8"):
        minutes[r["encounter"]].append((float(r["start"]), r["file"], float(r["seconds"])))
    calls = defaultdict(list)
    for r in load(catalogue/"hawaii-codas.csv", "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0"):
        calls[r["encounter"], r["start"]].append(r)
    result = []
    for case in cases:
        e = case["encounter"]
        q, own, other = [(e, case[k]) for k in ("call", "own_call", "other_call")]
        assert all(len(calls[k]) == 1 for k in (q, own, other))
        at = float(q[1])
        age = {k: at-float(calls[k][0]["end"]) for k in (own, other)}
        a, b = sorted(age, key=age.get)
        assert 0 < age[a] < age[b] <= 300 and age[b] <= 1.5*age[a]
        keys = (q, a, b)
        names, dates, cross = {}, set(), set()
        for k in keys:
            start, end = float(k[1]), float(calls[k][0]["end"])
            t, name, seconds = max(m for m in minutes[e] if m[0] <= start)
            assert name in files and start < t+seconds
            names[k] = name
            dates.add(name.split("_")[1])
            if end > t+seconds:
                cross.add(k)
                dates.update(f.split("_")[1] for s, f, _ in minutes[e] if start < s < end)
        features = []
        for k in (a, b):
            level = abs(float(calls[q][0]["level_db"])-float(calls[k][0]["level_db"]))
            features.extend([np.log1p(age[k]), int(age[k] > 120), int(names[k] == names[q]), level])
        value = margin(bank, *keys)
        y = int(a == own)
        assert value == float(case["score"])*(2*y-1) and value != 0
        assert int(case["right"]) == int((value > 0) == y)
        assert all(round(age[k], 2) == float(case[h]) for k, h in ((own, "own_s"), (other, "other_s")))
        delta = [abs(float(calls[k][0]["delay_ms"])-float(calls[q][0]["delay_ms"])) for k in (own, other)]
        assert delta[0] <= .300001 and delta[1] >= .999999
        field = enc[e]["field_encounter"]
        assert field != "1706-58"
        result.append(dict(day=e[:10], field=field, dates=dates, keys=set(keys), query=q, cross=cross,
                           pair=frozenset((a, b)), oriented=(own, other), x=features+[value], y=y, raw=int(case["right"])))
    assert (len(result), sum(r["raw"] for r in result), sum(r["y"] for r in result)) == (116, 73, 58)
    return result


def predict(train, test, k):
    x, z = [np.array([r["x"][:k] for r in rows]) for rows in (train, test)]
    y = np.array([r["y"] for r in train])
    assert len(set(y)) == 2
    mean, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    x, z = [np.column_stack((np.ones(len(v)), (v-mean)/sd)) for v in (x, z)]

    def objective(b):
        v = x @ b
        return (np.logaddexp(0, (1-2*y)*v).sum()+.5*(b[1:] @ b[1:]),
                x.T @ (expit(v)-y)+np.r_[0, b[1:]])

    fit = minimize(objective, np.zeros(k+1), method="BFGS", jac=True, options={"gtol": 1e-8})
    assert np.max(abs(fit.jac)) < 1e-5
    return z @ fit.x


def summary(day, test, ntrain):
    groups = defaultdict(list)
    for i, r in enumerate(test):
        groups[r["pair"]].append(i)
    y = np.array([r["y"] for r in test])
    out = dict(day=day, test=len(test), train=ntrain, pairs=len(groups), oriented_pairs=len({r["oriented"] for r in test}),
               fields=len({r["field"] for r in test}), queries=len({r["query"] for r in test}),
               calls=len(set.union(*(r["keys"] for r in test))), crossing=len(set.union(*(r["cross"] for r in test))),
               recent=sum(y), sound=sum(r["raw"] for r in test),
               recent_file=sum(r["x"][2] for r in test), older_file=sum(r["x"][6] for r in test),
               both_file=sum(r["x"][2]*r["x"][6] for r in test), older_over120=sum(r["x"][5] for r in test))
    hits = []
    for method in ("base", "plus"):
        v = np.array([r[method] for r in test])*(2*y-1)
        loss = np.logaddexp(0, -v)
        hits.append((np.sign(v)+1)/2)
        out[method+"_correct"] = hits[-1].sum()
        out[method+"_loss"] = loss.mean()
        out[method+"_pair_loss"] = np.mean([loss[idx].mean() for idx in groups.values()])
    out["wins"] = np.maximum(0, hits[1]-hits[0]).sum()
    out["losses"] = np.maximum(0, hits[0]-hits[1]).sum()
    return out


def evaluate(rows):
    results = []
    for day in sorted({r["day"] for r in rows}):
        test = [r for r in rows if r["day"] == day]
        field = {r["field"] for r in test}
        dates = set.union(*(r["dates"] for r in test))
        calls = set.union(*(r["keys"] for r in test))
        train = [r for r in rows if r["day"] != day and r["field"] not in field
                 and not r["dates"] & dates and not r["keys"] & calls]
        for name, k in (("base", 8), ("plus", 9)):
            for r, v in zip(test, predict(train, test, k)):
                r[name] = v
        results.append(summary(day, test, len(train)))
    delta = [r["base_loss"]-r["plus_loss"] for r in results]
    for r, d in zip(results, delta):
        r["omit_day_gain"] = (sum(delta)-d)/(len(delta)-1)
    equal = dict(day="equal_date", **{m+"_loss": np.mean([r[m+"_loss"] for r in results])
                                      for m in ("base", "plus")})
    return results + [summary("pooled", rows, ""), equal]


if __name__ == "__main__":
    here = Path(__file__)
    data = evaluate(panel(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else here.parent))
    with here.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(data[0]), lineterminator="\n")
        writer.writeheader()
        for row in data:
            writer.writerow({k: round(float(v), 6) if isinstance(v, (float, np.floating)) else v
                             for k, v in row.items()})
