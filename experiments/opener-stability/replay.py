"""One-command reproducibility check. No Git history, network or author labels needed."""
import argparse
import csv
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import platform
import sys

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import decisions
import enclose
import independent
import observed
import oracle
import proof
import sensitivity
from study import (Cases, EPS, FULL, HERE, HUGE, PINS, RATES, SOURCE, agree, calculate,
                   public, require)


def parents(d, panels):
    known = public("opener-bounds.json")
    # Absolute refit ranges printed in #3113, plus counts on replay of 94f2c24a.
    cases = [
        (FULL, "32", "primary", [-.045237, .411299], 52, 8097),
        (FULL, "40", "recorded_fixed", [.115713, .316216], 0, 32),
        (HUGE, "32", "without_largest", [-.059264, .438225], 112, 8013),
        (HUGE, "40", "without_largest_recorded_fixed", [.114050, .330911], 0, 32),
    ]
    results = {}
    for omit, fixed, title, limits, losses, passes in cases:
        old, new = (panels[p][omit].take(d.worlds[fixed]) for p in ("retained_eval", "refit_eval"))
        agree(decisions.span(old.gain), known[title]["gain_range"], "Published frozen bounds")
        agree(decisions.span(old.gain/old.b), known[title]["relative_range"], "Published relative")
        agree(decisions.span(new.gain), limits, "Published refit range", 5.1e-7)
        q = decisions.outcome(new.b, new.gain)
        require(q["negative"] == losses and q["above_2"] == passes and
                not q["ties"] and not q["ties_2"], "Refit counts")
        results[title] = {"fixed": decisions.span(old.gain), "refit": q,
                          "paired_change": decisions.span(new.gain-old.gain)}
    return results


def witnesses(d, panels):
    require(d.ids[d.free].tolist() == [454, 1211, 3102, 3147, 3391], "Locator order")
    u = d.worlds["40"]
    a, b, c, z, e = d.y[u][:, d.free].astype(bool).T
    require(int(d.ref[d.eight].sum()) == 4, "Excluded recorded positives")
    m2, m26 = ~z, b & ~e
    joint = m2 & m26
    require(joint.sum() == 4 and not joint[~b].any(), "Decision cube")
    out = {}
    for name in ("refit_both", "linked_both", "retained_eval"):
        p = panels[name]
        for r in RATES:
            pass_map = {o: s.margin(r)[u] > EPS for o, s in p.items()}
            result = np.logical_and.reduce(list(pass_map.values()))
            if name == "retained_eval":
                require(np.array_equal(result, a & c if r == 0 else np.zeros_like(a)), "Frozen verdict")
            else:
                require(np.array_equal(result, joint) and np.array_equal(pass_map[HUGE], m2)
                        and np.array_equal(pass_map[enclose.MARCH], m26), "Two-date reduction")
                # Minimality within the tested panels, not a prescription for new data.
                pairs = [(i, j) for i, j in combinations(pass_map, 2)
                         if np.array_equal(pass_map[i] & pass_map[j], joint)]
                require(min(v.sum() for v in pass_map.values()) == 8 and pairs == [(HUGE, enclose.MARCH)],
                        "Unexpected single or competing two-deletion certificate")
        if name != "retained_eval":
            worst = np.min([s.gain[u]/s.b[u] for s in p.values()], axis=0)
            out[name] = {"passing_minima": decisions.span(worst[joint]), "failures": int((~joint).sum())}
    # One illustrative hypothetical completion, all five absent endpoints set to zero.
    row = {}
    for date in (FULL, HUGE, enclose.MARCH):
        for policy in ("refit_eval", "refit_both"):
            s = panels[policy][date].take(u)
            row[policy+"_"+date] = [float(s.b[0]), float(s.b[0]-s.gain[0]), float(s.gain[0])]
    out["all_zero_unknowns"] = row
    return out


def control_tables(data):
    summary, rows, checks = {}, [], {}
    for name, fixed, linked in [("observed", "40", False), ("observed_linked", "40", True),
                                ("observed_union", "41", False)]:
        scores = observed.controls(data, fixed, linked)
        checks[name] = independent.direct_controls(data, scores, fixed, linked)
        curves = {o: t["curve"] for o, t in scores.items()}
        result = {"steps": [oracle.envelope(curves, r) for r in RATES]}
        summary[name] = result
        for a, b in [("history", "cue"), ("history", "half"), ("history", "rate"),
                     ("history", "half_rate"), ("rate", "cue"), ("rate", "half"),
                     ("half_rate", "half"), ("wrong", "cue"), ("half_wrong", "half"),
                     ("mean_wrong", "cue")]:
            base = np.stack([x[a] for x in scores.values()])
            added = np.stack([x[b] for x in scores.values()])
            gain = base-added
            ratio = gain/base
            for i, o in enumerate(scores):
                q = decisions.outcome(base[i], gain[i])
                rows.append([name, a, b, o, *decisions.span(base[i]), *decisions.span(added[i]),
                             *q["gain"], *q["relative"], q["negative"], q["above_2"]])
            j = ratio.max(1).argmin()
            result[a+"__"+b] = {
                "full_relative": decisions.span(ratio[0]), "worst_relative": float(ratio.min()),
                "pass": [int(((gain-r*base).min(0) > EPS).sum()) for r in RATES],
                "obstruction": list(scores)[j], "there": decisions.span(ratio[j]),
            }
        result["variance_at_26"] = decisions.span(scores[enclose.MARCH]["variance"])
        if name == "observed":
            donor = scores[enclose.MARCH]["donor_only"]
            review = {k: donor[k] for k in ("tied_dates", "weight", "dates", "rows")}
            for comparator in ("wrong", "mean_wrong"):
                base = donor[comparator]
                review[comparator] = decisions.outcome(base, base - donor["cue"])
            result["donor_only_at_26"] = review
    return summary, rows, checks


def oracle_tables(data):
    out = {}
    for key, linked in (("refit_both", False), ("linked_both", True)):
        table = oracle.triangle(data, "32", linked, True)
        for fixed, use in data.worlds.items():
            sub = {o: tuple(v[use] for v in r) for o, r in table.items()}
            out[key+"_"+fixed] = oracle.triangle_report(sub)
    for key, fix, linked in (("observed", "40", False), ("observed_linked", "40", True),
                             ("observed_union", "41", False)):
        out[key] = oracle.triangle_report(oracle.triangle(data, fix, linked, False))
    return out


def round_values(x):
    if isinstance(x, (float, np.floating)):
        require(np.isfinite(x), "Nonfinite number")
        return round(float(x), 9) or 0.
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, dict):
        return {k: round_values(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [round_values(v) for v in x]
    return x


def check_reference(actual, expected, key="results"):
    if isinstance(expected, dict):
        require(set(expected) == set(actual), f"Changed fields in {key}")
        for field in expected:
            check_reference(actual[field], expected[field], key+"."+field)
    elif isinstance(expected, list):
        require(len(actual) == len(expected), f"Changed count in {key}")
        for x, y in zip(actual, expected):
            check_reference(x, y, key)
    elif isinstance(expected, float):
        require(abs(actual-expected) <= 1.1e-9, f"Changed value in {key}")
    else:
        require(type(actual) is type(expected) and actual == expected, f"Changed value in {key}")


def extract(report):
    """Compact regression receipt. Full tables are rebuilt outside the repository."""
    out = {"parents": report["parents"], "historical": report["historical"],
           "refusals": report["refusals"], "witnesses": report["witnesses"]}
    out["pass_counts"] = {k: {s: list(v["joint"]["all_pass"][h] for h in ("positive", "floor"))
                              for s, v in r.items()} for k, r in report["panels"].items()}
    out["omissions_40"] = {}
    for name in ("refit_eval", "refit_both"):
        panel = report["panels"][name]["40"]
        by_date = panel["by_date"]
        for field in ("relative", "negative", "above_2"):
            require(panel["full"][field] == by_date[FULL][field],
                    f"Changed value in {name}.full.{field}")
        out["omissions_40"][name] = by_date
    refits = report["panels"]["refit_both"]["40"]
    slopes = [step["nonpositive_l_worlds"] for step in refits["steps"]]
    require(len(slopes) == len(RATES) and len(set(slopes)) == 1, "Changed value in slope counts")
    out["nonpositive_l_worlds"] = slopes[0]
    out["negative_deletion_worlds"] = refits["negative_deletion_worlds"]
    out["variance_at_26"] = report["controls"]["observed"]["variance_at_26"]
    out["donor_only_at_26"] = report["controls"]["observed"]["donor_only_at_26"]
    out["sensitivity"] = report["sensitivity"]
    out["margin_steps"] = {k: [[v["step"], v["lower"]] for v in r["40"]["steps"]]
                           for k, r in report["panels"].items() if "steps" in r["40"]}
    out["essential"] = {k: [v["five"]["required"] for v in (r["gain"], r["floor"])]
                        for k, r in report["plans"].items()}
    out["confirmed_minimum"] = {k: [[r[h]["eight"][e]["min"] for e in ("0", "1")]
                                     for h in ("gain", "floor")] for k, r in report["plans"].items()}
    out["observed_support"] = [
        [v["supported"]] + [v[h]["pass"] if h in v else 0 for h in
                            ("gain_agree", "floor_agree", "gain_one", "floor_one")]
        for v in report["subsets"]["by_size"].values()]
    out["controls"] = {k: {m: [v["worst_relative"], *v["pass"]] for m, v in q.items()
                           if "__" in m} for k, q in report["controls"].items()}
    out["oracle"] = {k: [r["all_positive"], r["all_floor"], r["worst_common_omission"],
                          r["common_upper"]] for k, r in report["oracle"].items()}
    out["integer_solves"] = report["integer"]["integer_operator_solves"]
    return round_values(out)


def check_panel_rows(compact, table):
    """Match the rows about to be written to panels.csv to the checked JSON."""
    header, rows = table
    columns = header.split()
    expected = {(policy, day): record for policy, items in compact["omissions_40"].items()
                for day, record in items.items()}
    for values in rows:
        row = dict(zip(columns, values, strict=True))
        if row["fixed"] != "40" or row["policy"] not in compact["omissions_40"]:
            continue
        key = row["policy"], row["omit"]
        require(key in expected, f"Unexpected or repeated panel {key}")
        record = expected.pop(key)
        fields = {"rows": row["rows"], "negative": row["negative"], "above_2": row["above_2"],
                  "relative": [row["rel_min"], row["rel_max"]]}
        check_reference(round_values(fields), {k: record[k] for k in fields}, str(key))
    require(not expected, f"Missing panels {list(expected)}")


def analyse(csv_path):
    data = Cases(csv_path)
    panels, refusals = calculate(data)
    report = {"parents": parents(data, panels), "refusals": refusals, "witnesses": witnesses(data, panels)}
    verify = {"independent": independent.check(csv_path, data, panels, refusals)}
    report["sensitivity"] = sensitivity.audit(csv_path, data, panels)
    report["panels"], dates, report["plans"] = decisions.summary(data, panels, refusals)
    changes, corners = decisions.paths(data, panels)
    report["historical"] = decisions.historical()
    report["controls"], controls, verify["controls"] = control_tables(data)
    report["oracle"] = oracle_tables(data)
    report["subsets"], verify["subsets"] = observed.subsets(data)
    steps = {k: [r["step"] for r in report["panels"][k]["40"]["steps"]]
             for k in ("refit_both", "linked_both")}
    steps.update({k: [r["step"] for r in v["steps"]] for k, v in report["controls"].items()})
    ints = enclose.build(data, panels, steps)
    generated = enclose.lean_table(ints)
    del ints["certificate"], ints["oracle"]
    for k, row in ints["tables"].items():
        if "oracle_nano_relative" in row:
            check = report["oracle"][k+"_40"]
            require(check["worst_common_omission"] == HUGE, "Oracle date")
            lo, hi = row["oracle_nano_relative"]
            require(lo <= check["common_upper"]*1e9 <= hi, "Oracle integer mismatch")
        else:
            require(report["oracle"][k]["common_upper"] < 1e-12, "Rate contradiction")
    report["integer"] = ints
    data_tables = {
        "panels": ("policy fixed omit rows worlds distinct_evaluated distinct_used "
                   "b_min b_max a_min a_max gain_min gain_max rel_min rel_max negative ties "
                   "above_2 ties_2 l_min l_max", dates),
        "paths": ("fixed policy omit mix_min mix_max fit_min fit_max net_min net_max "
                  "positive_to_negative negative_to_positive", changes),
        "corners": ("fixed drop_policy omit refit_full_min refit_full_max drop_refit_min "
                    "drop_refit_max drop_retained_min drop_retained_max refit_after_drop_min "
                    "refit_after_drop_max interaction_min interaction_max", corners),
        "controls": ("training comparator candidate omit b_min b_max a_min a_max "
                     "gain_min gain_max rel_min rel_max negative above_2", controls),
    }
    return report, data_tables, verify, generated


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)+"\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("s19a", type=Path)
    p.add_argument("out", type=Path, help="new directory for aggregate results only")
    p.add_argument("--lean-bin", type=Path, required=True)
    p.add_argument("--s01", type=Path, help="optional source check of the 1211 alternate view")
    p.add_argument("--fresh", action="store_true", help="also replay all imported Lean declarations")
    args = p.parse_args()
    require(not args.out.exists(), "Choose a new output directory")
    report, tables, checks, generated = analyse(args.s19a)
    compact = extract(report)
    check_reference(compact, json.loads((HERE/"expected.json").read_text()))
    check_panel_rows(compact, tables["panels"])
    checks["proof"] = proof.build(args.lean_bin, generated, args.fresh)
    checks["environment"] = {"python": platform.python_version(), "numpy": np.__version__}
    checks["inputs"] = {**PINS, "S19A": SOURCE}
    if args.s01:
        checks["alternate"] = independent.extra_link(args.s19a, args.s01)
        checks["inputs"]["S01"] = independent.S01
    args.out.mkdir(parents=True)
    for name, (header, rows) in tables.items():
        cols = header.split()
        with (args.out/(name+".csv")).open("x", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(cols)
            for row in rows:
                require(len(row) == len(cols), "Column mismatch")
                writer.writerow(round_values(row))
    dump(args.out/"results.json", round_values(report))
    dump(args.out/"verified.json", checks)
    dump(args.out/"summary.json", compact)
    files = sorted(args.out.iterdir())
    (args.out/"SHA256SUMS").write_text("".join(
        hashlib.sha256(f.read_bytes()).hexdigest()+"  "+f.name+"\n" for f in files))
    print("OK", len(checks["proof"]["axioms"]), "proofs,",
          checks["independent"]["loss_checks"], "loss comparisons,", report["integer"]["integer_operator_solves"],
          "integer-checked solves. Passing counts (positive, 2%):", compact["pass_counts"]["refit_both"])


if __name__ == "__main__":
    main()
