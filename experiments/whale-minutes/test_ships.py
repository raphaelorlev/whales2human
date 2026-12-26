"""Does a download of ship positions leave alone what it should? python3 test_ships.py, a second. A small server on this computer stands for that of the ships. Needs curl, numpy and scipy, as
ships.py does"""

import gzip
import http.server
import io
import pathlib
import tempfile
import threading
import unittest
import zipfile
from unittest import mock

import ships

DAY = "20230601"
LAT, LON = next(iter(ships.PLACES.values()))
HEAD = "MMSI,BaseDateTime,LAT,LON,SOG,COG,Heading,VesselName,IMO,CallSign,VesselType,Status,Length"
ROWS = [
    f"2,2023-06-01T00:01:00,{LAT + 0.1:.5f},{LON:.5f},9.1,0,0,,,,,,40",
    f"1,2023-06-01T00:00:00,{LAT:.5f},{LON:.5f},8.0,0,0,,,,,,30",
    "3,2023-06-01T00:02:00,0.0,0.0,5.0,0,0,,,,,,20",
]


def archive(rows=ROWS):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("AIS.csv", "\n".join([HEAD, *rows]) + "\n")
    return b.getvalue()


class Days(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = pathlib.Path(folder.name)
        self.old, self.out = self.work / f"{DAY}.zip", self.work / "ais" / f"{DAY}.csv.gz"
        self.before = archive(ROWS[:1])  # lay here already, a good archive
        self.old.write_bytes(self.before)

    def run_days(self, body, status=200, promised=0, meanwhile=None):
        """The server sends this body, but says that it is so many bytes longer"""

        class Answer(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if meanwhile:
                    meanwhile()
                self.send_response(status)
                self.send_header("Content-Length", str(len(body) + promised))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_):
                pass

        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Answer) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            url = f"http://127.0.0.1:{server.server_port}/{{0}}/{{1}}/{{2}}.zip"
            with mock.patch.object(ships, "AIS", url), mock.patch.object(ships.time, "sleep"), mock.patch("builtins.print"):
                ships.days(self.work, [DAY])
            server.shutdown()
        self.assertEqual(self.old.read_bytes(), self.before)
        self.assertEqual({p.name for p in self.work.iterdir()}, {self.old.name, "ais"})  # nothing is left behind
        self.assertLessEqual({p.name for p in self.out.parent.iterdir()}, {self.out.name})

    def test_archive_that_was_there_survives_a_failed_download(self):
        self.run_days(b"not found", status=404)
        self.assertFalse(self.out.exists())

    def test_broken_transfer_is_not_read(self):
        self.run_days(archive(), promised=1000)  # what came can be opened all the same
        self.assertFalse(self.out.exists())

    def test_no_archive(self):
        self.run_days(b"<html>try again later</html>")
        self.assertFalse(self.out.exists())

    def test_day_is_reduced(self):
        self.run_days(archive())
        with gzip.open(self.out, "rt") as f:
            rows = [line.split(",") for line in f.read().splitlines()]
        self.assertEqual(rows[0], ["ship", "time", "lat", "lon", "knots", "length"])
        self.assertEqual([r[0] for r in rows[1:]], ["1", "2"])

    def test_result_of_another_run_stays(self):
        self.run_days(archive(), meanwhile=lambda: self.out.write_bytes(b"from another run"))
        self.assertEqual(self.out.read_bytes(), b"from another run")


if __name__ == "__main__":
    unittest.main()
