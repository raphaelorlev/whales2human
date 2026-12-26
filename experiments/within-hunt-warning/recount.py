"""Audit the local forecast CSV by pair differences and explicit circular shifts."""

import csv
import math
import sys
from collections import defaultdict
from itertools import combinations

groups = defaultdict(list)
with open(sys.argv[1]) as source:
    for row in csv.DictReader(source):
        groups[row["B"], row["run"], row["A"], row["arun"]].append(row)


def residual(row, model):
    return int(row["y"]) - float(row[model])


def weight(row):
    return float(row["weight"])


def error_after_shift(row, substitute):
    p = float(row["recent"])
    shift = float(row["slope"]) * (float(substitute["speedup"]) - float(row["speedup"]))
    changed = p / (p + (1 - p) * math.exp(-shift))
    return (int(row["y"]) - changed) ** 2


def dispersion(rows, model):
    return sum(
        weight(a) * weight(b) * (residual(a, model) - residual(b, model)) ** 2
        for a, b in combinations(rows, 2)
    ) / sum(map(weight, rows))


total = within = mixed = mass = rotated = 0.0
for rows in groups.values():
    rows.sort(key=lambda r: int(r["minute"]))
    total += sum(weight(r) * (residual(r, "rival") ** 2 - residual(r, "recent") ** 2) for r in rows)
    change = dispersion(rows, "rival") - dispersion(rows, "recent")
    within += change
    if len({r["y"] for r in rows}) == 2:
        mass += sum(map(weight, rows))
        mixed += change
    for shift in range(len(rows)):
        rotated += sum(
            weight(r) * (error_after_shift(r, rows[i - shift]) - residual(r, "recent") ** 2)
            for i, r in enumerate(rows)
        ) / len(rows)

print("groups", len(groups), "total, within, mixed, rotation, within share")
print(f"{total / 7:.9f} {within / 7:.9f} {mixed / mass:.9f} {rotated / 7:.9f} {within / total:.3%}")
