"""Network-free regression tests for the versioned fetch. Requires NumPy."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import heard


class InputVersions(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.local, self.cache = root/'current', root/'data'
        self.local.mkdir()
        self.pins = {'days.csv': sha256(b'original').hexdigest()}
        self.table = self.local/'days.csv'
        stub = patch.object(heard, 'TABLES', self.local)
        stub.start()
        self.addCleanup(stub.stop)

    def get(self):
        return heard.checked_input(self.cache, 'days.csv', self.pins)

    @patch('urllib.request.urlopen')
    def test_checkout_then_snapshot_then_cache(self, download):
        self.table.write_bytes(b'original')
        self.assertEqual(self.get(), self.table)
        download.assert_not_called()
        self.table.write_bytes(b'updated')
        download.return_value = BytesIO(b'original')
        self.assertEqual(self.get(), self.cache/'days.csv')
        self.assertEqual(self.get().read_bytes(), b'original')
        download.assert_called_once_with(heard.SNAPSHOT+'days.csv', timeout=300)
        self.assertEqual(self.table.read_bytes(), b'updated')

    @patch('urllib.request.urlopen')
    def test_reject_wrong_download_and_preserve_wrong_cache(self, download):
        download.return_value = BytesIO(b'wrong')
        with self.assertRaises(SystemExit):
            self.get()
        self.assertFalse((self.cache/'days.csv').exists())
        self.cache.mkdir()
        cached = self.cache/'days.csv'
        cached.write_bytes(b'local copy')
        with self.assertRaises(SystemExit):
            self.get()
        self.assertEqual(cached.read_bytes(), b'local copy')
        self.assertEqual(download.call_count, 1)


if __name__ == '__main__':
    unittest.main()
