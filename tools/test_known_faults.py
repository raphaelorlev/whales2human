"""Offline tests of tools/known_faults.py and of its list: python3 -I tools/test_known_faults.py"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from known_faults import COLUMNS, by_name, by_text, load, names, problems, read, slug, tags_in  # noqa: E402

ROWS = load()


def ids(hits):
    return {row["id"] for row, _ in hits}


def row(**changes):
    return dict(zip(COLUMNS, ["x", "S1", "all", "p", "wrong", "leave out", "page.md", "@a #1"]), **changes)


class TheList(unittest.TestCase):
    def test_every_row_has_a_source_advice_and_a_page(self):
        self.assertEqual(problems(ROWS), [])

    def test_bad_rows_are_named(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "SOURCES.md").write_text("## S1 One source\n")
            (root / "page.md").write_text("# T-1 · A page\n\n## What is [wrong](x.md)?\n")
            self.assertEqual(problems([row(), row(id="y", evidence="page.md#what-is-wrong")], root), [])
            for bad, said in ((row(do=" "), "do is empty"), (row(sources="S1 S2"), "no entry S2"), (row(evidence="none.md"), "no page none.md"),
                              (row(evidence="page.md#gone"), "no heading #gone"),
                              (row(recordings="WIL2020-371 2023 CHB2018-507"), "no lookup finds 2023"),
                              (row(recordings="S2/2023"), "S2/2023 names no source")):
                self.assertEqual(len(problems([bad], root)), 1, bad)
                self.assertIn(said, problems([bad], root)[0])
            self.assertIn("two rows", problems([row(), row()], root)[0])

    def test_headings_as_github_links_them(self):
        self.assertEqual(slug("T-3145 · A neighbour's click [arrives](a.md)"), "t-3145--a-neighbours-click-arrives")


class Tags(unittest.TestCase):
    def test_all_spellings(self):
        for name in ("sw14_119a", "14_119a", "sw14_119aprh10.mat", "S06/sw14_119a"):
            self.assertEqual(tags_in(name), {("14", "119", "a")}, name)
        for name in ("sw119a", "119a", "(119a)"):
            self.assertEqual(tags_in(name), {(None, "119", "a")}, name)
        self.assertEqual(tags_in("119a/b and 090ab"), {(None, "119", "a"), (None, "119", "b"), (None, "090", "a"), (None, "090", "b")})

    def test_what_is_no_tag(self):
        for text in ("0.119a", "7119a", "119apple", "a119a", "300 ms", "sw14_119"):
            self.assertEqual(tags_in(text), set(), text)

    def test_the_male_and_the_whale_of_dominica(self):
        self.assertEqual(tags_in("sw16_134ad"), {("16", "134", "ad")})
        self.assertNotEqual(tags_in("sw16_134a"), tags_in("sw16_134ad"))


class Lookup(unittest.TestCase):
    def test_a_source_a_tag_and_a_recorder(self):
        self.assertIn("s06-tag-off", ids(by_name(ROWS, "S06")))
        self.assertIn("s06-mirrored-axis", ids(by_name(ROWS, "sw14_119b")))
        self.assertIn("s06-mirrored-axis", ids(by_name(ROWS, "119b")))
        self.assertNotIn("s06-mirrored-axis", ids(by_name(ROWS, "sw14_119a")))
        self.assertNotIn("s06-mirrored-axis", ids(by_name(ROWS, "sw15_119b")))
        self.assertIn("lander-upside-down", ids(by_name(ROWS, "HAT2018-501")))
        self.assertEqual(by_name(ROWS, "S0"), [])

    def test_a_recorder_with_two_faults(self):
        """One entry without a name, 2023, once hid the lean of the nine other recorders."""
        found = dict((r["id"], ours) for r, ours in by_name(ROWS, "WIL2020-371"))
        self.assertEqual(found, {"lander-leaning": ["WIL2020-371"], "lander-dead-stretches": ["WIL2020-371"]})
        ten = next(names(r) for r in ROWS if r["id"] == "lander-leaning")
        self.assertEqual(len(ten), 10)
        for recorder in ten:
            self.assertIn("lander-leaning", ids(by_name(ROWS, recorder)), recorder)

    def test_every_name_on_the_list_finds_its_row(self):
        for r in ROWS:
            for name in names(r):
                self.assertIn(r["id"], ids(by_name(ROWS, name)), name)
        for name in ("sw140a", "S04/sw140b", "CETI23-225", "90039001", "SOCAL-E", "GC", "S9"):
            self.assertTrue(by_name(ROWS, name), name)

    def test_a_name_that_says_nothing_without_its_source(self):
        for name in ("S-AEON/2023", "2023"):
            self.assertEqual([ours for r, ours in by_name(ROWS, name) if r["id"] == "lander-leaning"], [["S-AEON/2023"]], name)
        hits, _ = by_text(ROWS, "The recorder 2023 of S-AEON.")
        self.assertIn(("lander-leaning", ["S-AEON/2023"]), [(r["id"], ours) for r, ours in hits])
        hits, _ = by_text(ROWS, "In 2023 we listened to HAT2018-501.")
        self.assertNotIn("lander-leaning", ids(hits))
        hits, _ = by_text(ROWS, "S120 holds CETI23-225 too.")
        self.assertIn(("remote-225-clock", ["S62R/CETI23-225"]), [(r["id"], ours) for r, ours in hits])

    def test_a_text_that_names_source_and_tag(self):
        hits, rest = by_text(ROWS, "We read the heading of sw14_119b from S06.")
        self.assertEqual(dict((r["id"], ours) for r, ours in hits)["s06-mirrored-axis"], ["sw14_119b"])
        self.assertIn("s06-133b-compass", {r["id"] for r in rest})

    def test_a_tag_of_another_source_is_no_hit(self):
        hits, _ = by_text(ROWS, "S160W gives the minutes of sw14_119b.")
        self.assertNotIn("s06-mirrored-axis", ids(hits))

    def test_a_source_without_named_recordings_shows_what_holds_for_all(self):
        hits, rest = by_text(ROWS, "All codas of S19A.")
        self.assertIn("coda-shared-click", ids(hits))
        self.assertIn("s19a-133b-focal", {r["id"] for r in rest})

    def test_a_word_that_only_begins_like_a_source(self):
        self.assertEqual(by_text(ROWS, "S0612 and S06-like and XS06"), ([], []))

    def test_a_folder_is_read_with_its_pages_and_programs(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "plan.md").write_text("S06")
            (Path(folder) / "run.py").write_text("sw14_119b")
            (Path(folder) / "data.csv").write_text("S429C")
            self.assertEqual(sorted(read(Path(folder)).split()), ["S06", "sw14_119b"])


class Rows(unittest.TestCase):
    def test_recordings_that_can_be_looked_for(self):
        self.assertEqual(names(row(recordings="2005 to 2010")), [])
        self.assertEqual(names(row(recordings="sw14_119a HAT2018-501")), ["sw14_119a", "HAT2018-501"])
        self.assertEqual(names(row(recordings="WIL2020-371 2023")), ["WIL2020-371"])


if __name__ == "__main__":
    unittest.main()
