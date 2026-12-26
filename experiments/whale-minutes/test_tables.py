"""Do the tables fit together? python3 test_tables.py, some seconds, standard library only. Run it after every change of a table"""

import collections
import csv
import datetime
import gzip
import pathlib
import unittest

HERE = pathlib.Path(__file__).resolve().parent


def rows(path):
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as f:
        return list(csv.DictReader(f))


def when(recording):
    return datetime.datetime.strptime(recording, "%Y%m%dT%H%M%SZ")


class Tables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recorders = [r["recorder"] for r in rows(HERE / "recorders.csv")]
        cls.days = collections.defaultdict(dict)
        for r in rows(HERE / "days.csv"):
            cls.days[r["recorder"]][r["day"]] = r

    def each(self, *kinds):
        for recorder in self.recorders:
            with self.subTest(recorder=recorder):
                yield recorder, *(rows(HERE / k / f"{recorder}.csv.gz") for k in kinds)

    def test_one_file_for_each_recorder(self):
        for kind in ("hours", "recordings", "whales", "minutes", "slow"):
            self.assertEqual(sorted(p.name for p in (HERE / kind).iterdir()), sorted(f"{r}.csv.gz" for r in self.recorders), kind)

    def test_recordings_once_and_one_after_the_other(self):
        for _, recordings in self.each("recordings"):
            begin = [when(r["recording"]) for r in recordings]
            end = [b + datetime.timedelta(seconds=int(r["seconds"])) for b, r in zip(begin, recordings)]
            self.assertEqual([], [r["recording"] for r, a, b in zip(recordings[1:], end, begin[1:]) if b < a])

    def test_hours_count_the_recordings(self):
        for _, hours, recordings in self.each("hours", "recordings"):
            listened = collections.Counter(r["recording"][:11] for r in recordings)
            self.assertEqual({h["hour"]: int(h["listened"]) for h in hours if int(h["listened"])}, listened)
            self.assertEqual([], [h for h in hours if int(h["listened"]) > int(h["recordings"])])

    def test_whales_belong_to_their_recording(self):
        for recorder, recordings, whales in self.each("recordings", "whales"):
            count = collections.Counter(w["recording"] for w in whales)
            self.assertEqual({r["recording"]: int(r["whales"]) for r in recordings if int(r["whales"])}, count)
            self.assertEqual(len(whales), len({(w["recording"], w["whale"]) for w in whales}))
            self.assertEqual({d: int(r["whales"]) for d, r in self.days[recorder].items()}, collections.Counter(w["recording"][:8] for w in whales))
            seconds = {r["recording"]: int(r["seconds"]) for r in recordings}
            self.assertEqual([], [w for w in whales if not 0 <= float(w["first"]) <= float(w["last"]) <= seconds[w["recording"]]])

    def test_minutes_belong_to_their_whale(self):
        for _, whales, minutes in self.each("whales", "minutes"):
            clicks = {(w["recording"], w["whale"]): int(w["clicks"]) for w in whales}
            added = collections.Counter()
            for m in minutes:
                added[m["recording"], m["whale"]] += int(m["clicks"])
            self.assertEqual(clicks.keys(), added.keys())
            self.assertEqual([], [k for k in clicks if added[k] > clicks[k]])
            self.assertEqual(len(minutes), len({(m["recording"], m["whale"], m["minute"]) for m in minutes}))

    def test_nothing_out_of_reach(self):
        for _, whales, minutes in self.each("whales", "minutes"):
            for r in (*whales, *minutes):
                self.assertTrue(-180 <= float(r["bearing"]) <= 180, r)
                self.assertTrue(not r["height"] or -90 <= float(r["height"]) <= 90, r)
                self.assertEqual(bool(r["depth"]), bool(r["range"]), r)
                self.assertTrue(not r["depth"] or (0 < float(r["depth"]) <= 1500 and float(r["range"]) > 0), r)


if __name__ == "__main__":
    unittest.main()
