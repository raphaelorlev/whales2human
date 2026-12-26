"""Focused adversarial checks. Pass the external CSV and Lean bin directory."""
from datetime import date
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay
import numpy as np

import decisions
import enclose
import independent
import observed
import oracle
import proof
import sensitivity
from study import Cases, FULL, HERE, HUGE, Scores, agree, calculate, operators, predict


CSV = SDK = None


class TableTests(unittest.TestCase):
    def test_omission_table(self):
        page = HERE.parents[1] / "theories/failed/opener-stability.md"
        if not page.is_file():
            self.skipTest("Run in a repository checkout to check the article")
        receipt = json.loads((HERE / "expected.json").read_text())["omissions_40"]
        table = page.read_text().split("## Which comparison changes the answer?", 1)[1].split("For example,", 1)[0]
        rows = [s.replace("**", "").replace("−", "-") for s in table.splitlines() if s.startswith("| ")]
        self.assertEqual(len(rows), 13)
        self.assertIn("Windows removed", rows[0])
        for key, line in zip([FULL, *sorted(set(receipt["refit_both"]) - {FULL})], rows[1:], strict=True):
            label = "None"
            if key != FULL:
                day = date.fromisoformat(key)
                month = ("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())[day.month - 1]
                label = f"{day.day} {month} {day.year}"
            fields = [label, str(receipt["refit_both"][key]["removed"])]
            for policy in ("refit_eval", "refit_both"):
                row = receipt[policy][key]
                fields.append(" to ".join(f"{100*x:.2f}" for x in row["relative"]) + "%")
            fields.extend([str(row["negative"]), str(row["above_2"])])
            self.assertEqual([s.strip() for s in line.split("|")[1:-1]], fields)

    def test_singleton_must_tie(self):
        from types import SimpleNamespace
        data = SimpleNamespace(date=np.array(["x", "x", "y"]))
        active = np.ones(3, bool)
        data.weights = lambda mask: np.array([.25, .25, .5]) if mask.all() else np.array([.5, .5])
        losses = {k: np.zeros((1, 3)) for k in ("wrong", "mean_wrong", "cue", "variance")}
        check = observed.donor_check(data, losses, active)
        self.assertEqual((check["tied_dates"], check["weight"]), (["y"], .5))
        losses["wrong"][0, 2] = .01
        with self.assertRaisesRegex(ValueError, "Singleton fallback"):
            observed.donor_check(data, losses, active)


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if CSV is None:
            raise unittest.SkipTest("Pass S19A and the Lean bin directory as documented")
        cls.d = Cases(CSV)
        cls.panels, cls.fail = calculate(cls.d)

    def test_version(self):
        with TemporaryDirectory() as folder:
            p = Path(folder)/"wrong.csv"
            p.write_text("wrong version\n")
            with self.assertRaisesRegex(ValueError, "Wrong version"):
                Cases(p)

    def test_support(self):
        self.assertEqual(len(self.fail), 4)
        self.assertEqual(sum(map(len, self.fail.values())), 6)
        self.assertEqual(self.fail["2014-04-29"][HUGE], [17, 9])
        self.assertNotIn(HUGE, self.panels["retained_both"])
        self.assertIn(HUGE, self.panels["retained_eval"])

    def test_group_isolation(self):
        d = self.d
        held = d.date == "2015-03-31"
        forbidden = held | (d.date == "2015-04-01") | (d.date == HUGE)
        pool = np.ones(45, bool)
        op, _ = operators(d, pool, HUGE, True)
        self.assertFalse(op[:, held][:, :, forbidden].any())
        alternative = d.ref.copy()
        alternative[forbidden] = 1-alternative[forbidden]
        agree(predict(op, d.ref[None])[:, :, held], predict(op, alternative[None])[:, :, held],
              "Linked leakage", 0)
        # A removed feature cannot move training centering or standardization.
        altered = [np.where((d.date == HUGE)[:, None], 1e6, x) for x in d.x]
        with patch.object(d, "x", altered):
            after, _ = operators(d, pool, HUGE, True)
        agree(op, after, "Scaling leakage", 0)
        ordinary, _ = operators(d, pool, FULL, False)
        self.assertGreater(abs(ordinary[:, held][:, :, d.date == HUGE]).max(), .001)

    def test_paired_counterexample(self):
        w = self.d.worlds["40"]
        p = self.panels
        self.assertGreater(p["refit_eval"][enclose.MARCH].gain[w][0], .20)
        self.assertLess(p["refit_both"][enclose.MARCH].gain[w][0], -.039)
        self.assertEqual((p["refit_both"][HUGE].gain[w] < 0).sum(), 16)
        self.assertEqual((p["refit_both"][enclose.MARCH].gain[w] < 0).sum(), 24)

    def test_one_world(self):
        d = self.d
        for name in ("refit_both", "linked_both"):
            panel = self.panels[name]
            for r in (0., .02):
                passed = np.min([s.margin(r) for s in panel.values()], axis=0) > 1e-10
                good = passed[d.worlds["40"]]
                need = decisions.decisive(d, good)
                self.assertEqual(need, {"required": [1211, 3147, 3391], "sets": 4})
                self.assertEqual(np.flatnonzero(good).tolist(), [8, 12, 24, 28])
                self.assertFalse(passed[d.worlds["41"]].any())
                self.assertTrue(all(s.margin(r)[d.worlds["40"]].max() > 0 for s in panel.values()))
                self.assertFalse(all(s.margin(r)[d.worlds["40"]].min() > 0 for s in panel.values()))

    def test_reviews_and_errors(self):
        d = self.d
        bad = d.worlds["40"]
        self.assertEqual(decisions.protect(d, bad)["0"]["sets"], 0)
        first = np.flatnonzero(d.eight)[0]
        differs = d.y[:, first] != d.ref[first]
        answer = decisions.protect(d, differs)
        self.assertEqual(answer["0"]["example"], [d.ids[first]])
        self.assertEqual(answer["1"]["sets"], 0)

    def test_nonpositive_slope(self):
        s = Scores(np.array([1.]), np.array([-.1]), np.array([.2]))
        self.assertEqual(oracle.envelope({FULL: s}, 0.)["step"], 0.)
        self.assertLess(s.margin(0., 1e-6)[0], 0.)

    def test_tangent_switch(self):
        s = Scores(np.array([1., 1.]), np.array([.5, 1.]), np.array([.25, 1.25]))
        result = oracle.envelope({FULL: s}, 0.)
        self.assertAlmostEqual(result["step"], .5)
        self.assertAlmostEqual(result["upper"], .1875)

    def test_oracle_interior_and_flat(self):
        y = np.array([[1., 0., 0., 0., 1., 0.]])
        p = np.array([[1., 1., 1., 0., 0., 0.]])
        a = 1-p
        z = np.zeros_like(p)
        wt = np.ones(6)/6
        b, low, high, *_ = oracle.simplex(y, p, a, z, wt)
        self.assertAlmostEqual(low[0], 2/9)
        self.assertAlmostEqual(high[0], low[0])
        self.assertAlmostEqual(b[0], 2/3)
        self.assertEqual(oracle.simplex(y, z, z, z, wt)[2][0], 0)

    def test_residual_rejects_bad_solve(self):
        d = self.d
        _, mask, _ = next(d.folds(np.ones(45, bool), HUGE, False))
        inv = enclose.weights(d.date[mask].tolist())
        with patch.object(enclose, "corrected", lambda a, k: np.zeros_like(k)):
            with self.assertRaisesRegex(ValueError, "residual accuracy"):
                enclose.certify_operator(enclose.integers(d.x[0]), mask, inv)

    def test_1211_pairs_and_removal(self):
        audit = sensitivity.audit(CSV, self.d, self.panels)
        for name in ("refit_both", "linked_both"):
            result = audit[name]
            original = result["onset"]
            self.assertEqual([original[k]["completions"] for k in ("zero", "one")], [16, 16])
            self.assertEqual([original[k]["pass"] for k in ("zero", "one")], [0, 4])
            self.assertEqual((original["fail_to_pass"], original["pass_to_fail"]), (4, 0))
            drop = result["drop_1211"]
            self.assertEqual((drop["completions"], drop["pass"]), (16, 0))
            self.assertLess(drop["worst_relative"][1], 0)
            shifted = result["end"]
            self.assertEqual([shifted[k]["pass"] for k in ("zero", "one")],
                             [3, 8] if name == "refit_both" else [5, 8])

    def test_history_clock(self):
        original = independent.reconstruct(CSV)
        shifted = independent.reconstruct(CSV, history_from_end=True)
        base = np.array([r[5] for r in original])
        agree(base, self.d.x[0], "Clock at anchor onset", 1e-12)
        change = np.array([r[5] for r in shifted]) - base
        self.assertEqual((abs(change[:, 3:8]) > 1e-12).sum(0).tolist(), [45, 37, 29, 3, 3])
        self.assertTrue((change[:, 3:6] >= 0).all())
        self.assertTrue((change[:, 6:8] <= 0).all())
        self.assertFalse(change[:, :3].any() or change[:, 8:].any())

    def test_donor_fallback(self):
        scores = observed.controls(self.d, "40", False)
        independent.direct_controls(self.d, scores, "40", False)
        row = scores[enclose.MARCH]["donor_only"]
        self.assertEqual(row["tied_dates"], ["2015-04-01", "2015-04-10"])
        self.assertAlmostEqual(row["weight"], .2)
        self.assertEqual((row["dates"], row["rows"]), (8, 37))
        self.assertTrue((row["cue"] < row["wrong"]).all())
        self.assertTrue((row["cue"] > row["mean_wrong"]).all())

    def test_receipt_detects_changes(self):
        report, tables, _, _ = replay.analyse(CSV)
        golden = json.loads((HERE / "expected.json").read_text())
        replay.check_reference(replay.extract(report), golden)
        omitted = [s.l[self.d.worlds["40"]] for day, s in self.panels["refit_both"].items()
                   if day != FULL]
        negative = (np.min(omitted, axis=0) < 0).sum()
        self.assertEqual(negative, 6)
        self.assertEqual(negative, golden["negative_deletion_worlds"])
        self.assertEqual(negative, golden["nonpositive_l_worlds"])
        self.assertEqual([round(v, 6) for v in golden["variance_at_26"]], [.030344, .030344])
        targets = [
            (report["panels"]["refit_both"]["40"], "negative_deletion_worlds"),
            *[(step, "nonpositive_l_worlds") for step in report["panels"]["refit_both"]["40"]["steps"]],
            (report["controls"]["observed"]["variance_at_26"], 0),
            (report["controls"]["observed"]["variance_at_26"], 1),
            (report["sensitivity"]["refit_both"]["onset"]["zero"], "pass"),
        ]
        for name in ("refit_eval", "refit_both"):
            panel = report["panels"][name]["40"]
            targets.extend((panel["full"], k) for k in ("negative", "above_2"))
            targets.extend((panel["full"]["relative"], i) for i in (0, 1))
            by_date = panel["by_date"]
            self.assertEqual(set(by_date), {FULL, *self.d.days})
            self.assertEqual(sum(v["removed"] for v in by_date.values()), 45)
            for day, row in by_date.items():
                self.assertEqual(row["removed"], int((self.d.date == day).sum()))
                targets.extend((row, key) for key in ("negative", "above_2", "removed", "rows"))
                targets.extend((row["relative"], i) for i in (0, 1))
        for index, (obj, key) in enumerate(targets):
            with self.subTest(index=index, field=key):
                old = obj[key]
                try:
                    obj[key] += 1e-5 if isinstance(old, float) else 1
                    with self.assertRaisesRegex(ValueError, "Changed value"):
                        replay.check_reference(replay.extract(report), golden)
                finally:
                    obj[key] = old

        header, rows = tables["panels"]
        selected = [row for row in rows if row[:2] == ["refit_both", "40"]]
        self.assertEqual(len(selected), 12)
        replay.check_panel_rows(golden, (header, rows))
        for column in ("rel_min", "rel_max", "negative", "above_2", "rows"):
            with self.subTest(csv=column):
                altered = [list(row) for row in rows]
                row = next(r for r in altered if r[:3] == ["refit_both", "40", HUGE])
                row[header.split().index(column)] += 1
                with self.assertRaisesRegex(ValueError, "Changed value"):
                    replay.check_panel_rows(golden, (header, altered))
        with self.assertRaisesRegex(ValueError, "Missing panels"):
            replay.check_panel_rows(golden, (header, [r for r in rows if r is not selected[0]]))
        with self.assertRaisesRegex(ValueError, "repeated panel"):
            replay.check_panel_rows(golden, (header, rows + [selected[0]]))

    def test_expected_guard(self):
        with self.assertRaises(ValueError):
            replay.check_reference({"wins": 32}, {"wins": 4})
        with self.assertRaises(ValueError):
            replay.check_reference({}, {"count": 0})
        with self.assertRaisesRegex(ValueError, "Stale"):
            proof.build(SDK, "changed")

    def test_lean_negative_controls(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            env = {"PATH": str(SDK)+os.pathsep+os.defpath, "LEAN_PATH": folder,
                   "HOME": folder, "LEAN_NUM_THREADS": "1"}

            def compile_one(module, edit=None, error=None):
                src = (HERE/(module+".lean")).read_text()
                if edit:
                    was, now = edit
                    self.assertIn(was, src)
                    src = src.replace(was, now, 1)
                (root/(module+".lean")).write_text(src)
                proc = subprocess.run([str(SDK/"lean"), "-j1", "-o", module+".olean", module+".lean"],
                                      cwd=root, env=env, capture_output=True, text=True, timeout=90)
                log = proc.stdout+proc.stderr
                self.assertNotIn("PANIC", log)
                if error:
                    self.assertNotEqual(proc.returncode, 0)
                    self.assertIn(error.lower(), log.lower())
                else:
                    self.assertEqual(proc.returncode, 0, log[:500])
                return log

            compile_one("Opener")
            compile_one("OpenerData", ("⟨28367,", "⟨(-28367),"))
            compile_one("OpenerCases", error="decide")
            compile_one("OpenerData", ("66181045906", "96181045906"))
            compile_one("OpenerCases", error="grind")
            compile_one("OpenerData")
            compile_one("OpenerCases")
            compile_one("CheckOpener", ("r < (b-a)/b", "r > (b-a)/b"), "type mismatch")
            log = compile_one("CheckOpener")
            proof.check_axioms(log)
            for bad in (log.replace("Opener.relative", "Opener.count"), log.replace("propext", "sorryAx"),
                        log+"\nPANIC at", "\n".join(log.splitlines()[:-1])):
                with self.assertRaisesRegex(ValueError, "Lean report"):
                    proof.check_axioms(bad)


if __name__ == "__main__":
    CSV = Path(sys.argv[1]).resolve()
    SDK = Path(sys.argv[2]).resolve()
    unittest.main(argv=[sys.argv[0]], verbosity=2)
