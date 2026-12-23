import csv
from decimal import Decimal
import io
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

from tdx_day import FIELDS, iter_day_records, parse_filename

REC = struct.Struct("<IIIIIfII")


class DayToolsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "bj000001.day"

    def write_record(self, **overrides):
        record = dict(d=20260105, o=1012, h=1040, l=1001, c=1033,
                      amount=123456.0, volume=2_491_496_220, reserved=0)
        record.update(overrides)
        self.path.write_bytes(REC.pack(*record.values()))

    def test_filenames(self):
        for market in ("sh", "sz", "bj"):
            self.assertEqual(parse_filename(f"{market.upper()}123456.DAY"), (market, "123456"))
        self.assertEqual(parse_filename(r"sh\lday\sh600000.day"), ("sh", "600000"))
        for bad in ("600000.day", "xx600000.day", "sh600000.day.bak"):
            with self.assertRaises(ValueError):
                parse_filename(bad)

    def test_prices_date_and_unsigned_volume(self):
        self.write_record()
        row, = iter_day_records(self.path)
        self.assertEqual(row.date, "2026-01-05")
        self.assertEqual((row.market, row.code), ("bj", "000001"))
        self.assertEqual((row.open, row.high, row.low, row.close),
                         (Decimal("10.12"), Decimal("10.40"), Decimal("10.01"), Decimal("10.33")))
        self.assertEqual(row.volume, 2_491_496_220)
        self.assertEqual(row.amount, 123456.0)

    def test_empty(self):
        self.path.write_bytes(b"")
        self.assertEqual(list(iter_day_records(self.path)), [])

    def test_truncated(self):
        self.write_record()
        self.path.write_bytes(self.path.read_bytes() + b"\0")
        with self.assertRaisesRegex(ValueError, "byte 32"):
            list(iter_day_records(self.path))

    def test_invalid_date(self):
        self.write_record(d=20260230)
        with self.assertRaisesRegex(ValueError, "invalid date"):
            list(iter_day_records(self.path))

    def test_invalid_amount(self):
        self.write_record(amount=float("nan"))
        with self.assertRaisesRegex(ValueError, "non-finite"):
            list(iter_day_records(self.path))

    def test_multiple_records(self):
        self.write_record()
        raw = self.path.read_bytes()
        self.path.write_bytes(raw + REC.pack(20260106, 1033, 1044, 1022, 1040, 100, 20, 0))
        self.assertEqual([r.date for r in iter_day_records(self.path)], ["2026-01-05", "2026-01-06"])

    def test_cli(self):
        self.write_record()
        result = subprocess.run([sys.executable, "-m", "tdx_day", str(self.path)],
                                capture_output=True, text=True, check=True)
        reader = csv.DictReader(io.StringIO(result.stdout))
        self.assertEqual(tuple(reader.fieldnames), FIELDS)
        row, = reader
        self.assertEqual(row["close"], "10.33")
        self.assertEqual(row["volume"], "2491496220")

    def test_cli_error(self):
        self.path.write_bytes(b"bad")
        result = subprocess.run([sys.executable, "-m", "tdx_day", str(self.path)],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("truncated", result.stderr)


if __name__ == "__main__":
    unittest.main()
