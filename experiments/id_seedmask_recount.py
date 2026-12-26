"""Post-result diagnostic only. Group by hidden truth, never for prediction."""
import csv
import sys

with open(sys.argv[1]) as source:
    rows = list(csv.DictReader(source))
print("sample needs_older blocks masked_exact full_exact")
for panel in ("original", "repeat"):
    larger = [r for r in rows if int(r["k"]) > 2 and
              (r["site"] == "repeat") == (panel == "repeat")]
    for needed in (True, False):
        group = [r for r in larger if bool(set(r["truth"]) & set("2345")) == needed]
        counts = [sum(r[arm] == r["truth"] for r in group) for arm in ("masked", "full")]
        print(panel, needed, len(group), *counts)
