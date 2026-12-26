"""Independent scalar count of the primary matches and the closer movement screen."""
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from math import isfinite, log
from pathlib import Path
from statistics import median
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / name) for name in ("shared-effort", "click-imprint")]
import run as parent
from intervals import audit_columns


def activity(spans, t, third):
    # Scan directly in tag seconds, counting overlapping intervals once.
    marked = False
    length, cursor = 0, t - 63
    for start, end in spans:
        if start > third:
            break
        marked |= start <= third < end
        if end > cursor and start < t - 3:
            length += min(end, t - 3) - max(cursor, start)
            cursor = min(end, t - 3)
    return length, marked


def observation(i, clicks, wait, own, other, spans):
    t = clicks[i] + 30765.4
    tb, z, f, base, rows, _ = own
    ta, za, _, a_base, *_ = other
    h, k = bisect_left(tb, t - 63) - 1, bisect_left(tb, t + wait)
    if h < 1 or k >= len(tb) or clicks[i+4] + 30765.4 >= tb[k]:
        return None
    j = bisect_right(ta, tb[h]) - 1
    if j < 0 or tb[h] - ta[j] >= 60:
        return None
    steps = [clicks[l+1] - clicks[l] for l in range(i, i+4)]
    if min(steps) <= .198:
        return None
    pace = median(steps[:3])
    g = log((clicks[i] - clicks[i-1]) / pace)
    if abs(g) <= .2:
        return None
    v = z[h] - z[h-1]
    group = (np.sign(v), g > 0, base[h] and base[h-1] and a_base[j])
    features = z[h], v, za[j], f[h], f[h]-f[h-1], log(pace), tb[k]-t, g
    prior, mid = activity(spans, clicks[i], clicks[i+2])
    return SimpleNamespace(group=group, values=features, elapsed=k-h, prior=prior,
                           mid=mid, key=(rows[h], rows[k]), change=f[k]-f[h])


def main(folder, output, reference=None):
    with open(output) as f:
        recorded = {(int(r["run"]), r["rule"]): r for r in csv.DictReader(f)}
    if reference:
        digest = hashlib.sha256(Path(reference).read_bytes()).hexdigest()
        assert digest == "a696edb73ef82a9347428b1a803ebf18502f14bce732eb65a6eccf92a5fde852"
        with open(reference) as f:
            for old in csv.DictReader(f):
                row = recorded[int(old["run"]), "original"]
                for field in ("ref", "row", "D", "P", "gain"):
                    for prefix in ("", "b_"):
                        assert float(row[prefix+field]) == float(old[prefix+field])
        print("Original matches and stroke differences agree with #2885")
    x, y, series = parent.read(folder / "clall.txt", folder / "Supplementary_data.Rdata")
    _, matches = parent.templates(x, y)
    runs = parent.groups(x, y, matches)
    selected, _ = parent.select(series, x, y, matches, runs)
    labels = list(zip(*audit_columns(folder / "experiment_clean.RData")))
    shared, controls = [], []
    for b in (0, 1):
        ticks = (x, y - 4230)[b].tolist()
        blocked = sorted({ticks[m[b]+j] for m in matches for j in range(5)})
        spans = sorted((s, s+d) for tag, s, _, d, code, _ in labels
                       if tag == 29+b and code == b"RC" and d > 0 and isfinite(s+d))
        for event in selected:
            if event["sender"] == b:
                continue
            run = event["run"]
            points = runs[run-1]
            i = points[0][b]
            wait = max(x[points[11][0]], y[points[11][1]]) + 10 - ticks[i] - 4230*b
            # For B=b, shift both grids to b's origin instead of moving the RC spans.
            own, other = series[b], series[1-b]
            args = (ticks, wait, (own[0]-4230*b, *own[1:]), (other[0]-4230*b, *other[1:]), spans)
            real = observation(i, *args)
            choices = []
            for j in range(max(1, bisect_left(ticks, ticks[i]-3600)),
                           min(len(ticks)-4, bisect_right(ticks, ticks[i]+3600))):
                if bisect_left(blocked, ticks[j]-120) != bisect_right(blocked, ticks[j]+120):
                    continue
                c = observation(j, *args)
                if c is None or c.group != real.group:
                    continue
                diff = [abs(a-bb) for a, bb in zip(real.values, c.values)]
                close = c.elapsed == real.elapsed and diff[0] <= 100 and diff[1] <= 20
                cost = sum(d/s for d, s in zip(diff, (100, 20, 200, 2, 2, .2, 30, 1)))
                choices.append((cost, abs(ticks[j]-ticks[i]), j, c, close))
            for rule in ("original", "primary"):
                row = recorded[run, rule]
                if rule == "primary":
                    choices = [v for v in choices if v[3].mid == real.mid
                               and abs(v[3].prior-real.prior) <= 15]
                assert len(choices) == int(row["candidates"])
                assert sum(v[4] for v in choices) == int(row["close_candidates"])
                if choices:
                    ctl = min(choices)[3]
                    for src, prefix in ((real, ""), (ctl, "b_")):
                        assert src.key == (int(row[prefix+"ref"]), int(row[prefix+"row"]))
                        assert src.change == int(row[prefix+"D"])
                        assert src.mid == int(row[prefix+"mid"])
                    if rule == "primary":
                        shared.append(real.change)
                        controls.append(ctl.change)
    assert len(selected) == 26 and len(shared) == 12
    print("Verified original and primary pools, close matches, choices and changes")
    print("Primary cases, total changes", len(shared), sum(shared), sum(controls))


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:])
