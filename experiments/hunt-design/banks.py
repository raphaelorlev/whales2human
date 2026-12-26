"""Materialize local, deterministic simulated scores (never source rows)."""
import csv
import hashlib
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import PINS, require
from schedule import SIZE, identity, opportunities, scheduled, score
from verify import verify


def arrangements(t):
    """Numbers of legal permutations and of unrestricted permutations."""
    allowed = total = 1
    for tag, r in t.tags.items():
        free = t.movable[tag]
        room = np.diff(r.start)[free] - 480 + 1e-6
        total *= math.factorial(len(free))
        for k, length in enumerate(sorted(r.length[free], reverse=True)):
            available = int((room >= length).sum()) - k
            require(available > 0, "no arrangement")
            allowed *= available
    return allowed, total


def write(path, out):
    templates = verify(path, show=False)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "orders.tsv").open("x", newline="") as f, (out / "support.tsv").open("x", newline="") as g:
        orders = csv.writer(f, delimiter="\t", lineterminator="\n")
        support = csv.writer(g, delimiter="\t", lineterminator="\n")
        orders.writerow(["date", "allowed", "unrestricted", "fraction"])
        support.writerow(["file", "sha256", "bank", "day", "variant", "kept_M", "kept_both",
                          "mean_M", "sd_M", "mean_C_when_both", "mean_D_when_both", "sd_D_when_both",
                          "actual_M_stops", "actual_C_stops", "actual_M", "actual_C"])
        for t in templates:
            a, u = arrangements(t)
            orders.writerow([PINS[t.day]["datekey"], a, u, a / u])
            orders_for_day = [scheduled(t, bank) for bank in (0, 1)]
            for variant in range(4):
                events = opportunities(t, variant)
                obs = score(t, events, identity(t))
                for bank, fixed in enumerate(orders_for_day):
                    s = score(t, events, fixed)
                    table = np.column_stack((s.stops, s.means)).astype("<f8")
                    require(table.shape == (SIZE, 4), "bank shape")
                    require(np.array_equal(np.isfinite(s.means), s.stops > 0), "score availability")
                    name = f"v{variant}-b{bank}-d{t.day}.bin"
                    content = table.tobytes(order="C")
                    digest = hashlib.sha256(content).hexdigest()
                    with (out / name).open("xb") as h:
                        h.write(content)
                    valid = s.stops[:, 0] > 0
                    both = valid & (s.stops[:, 1] > 0)
                    m = s.means[valid, 0]
                    c = s.means[both, 1]
                    contrast = s.means[both, 0] - c
                    stats = [v() if len(r) else np.nan for r, v in
                             [(m, m.mean), (m, m.std), (c, c.mean),
                              (contrast, contrast.mean), (contrast, contrast.std)]]
                    support.writerow([name, digest, bank, t.day, variant, len(m), len(c),
                                      *stats, *obs.stops[0], *obs.means[0]])
            f.flush()
            g.flush()
            print(PINS[t.day]["datekey"], "done", flush=True)


if __name__ == "__main__":
    write(*sys.argv[1:])
