import importlib.util
import unittest
from pathlib import Path
import datetime as dt

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "build_epg.py"
SPEC = importlib.util.spec_from_file_location("build_epg", MODULE_PATH)
build_epg = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_epg)

class XmltvTimezoneTests(unittest.TestCase):
    def test_timezone_offsets(self):
        cases = {
            "20270101120000 +0100": (11, 0),
            "20270101120000 +0200": (10, 0),
            "20270101120000 +0000": (12, 0),
            "20270101120000 -0200": (14, 0),
            "20270101120000": (12, 0),
        }
        for source, (hour, minute) in cases.items():
            with self.subTest(source=source):
                self.assertEqual(build_epg.parse_xmltv_datetime(source),
                    dt.datetime(2027, 1, 1, hour, minute, tzinfo=dt.timezone.utc))

    def test_invalid_timestamp(self):
        with self.assertRaises(ValueError):
            build_epg.parse_xmltv_datetime("invalid")

if __name__ == "__main__":
    unittest.main()
