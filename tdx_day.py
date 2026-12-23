"""Offline, dependency-free reader for common TDX 32-byte daily records."""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass, asdict
from datetime import date
from decimal import Decimal
import math
from pathlib import Path
import re
import struct
import sys
from typing import Iterator

RECORD = struct.Struct("<IIIIIfII")
FILENAME = re.compile(r"(?P<market>sh|sz|bj)(?P<code>[0-9]{6})\.day", re.I)
FIELDS = ("date", "market", "code", "open", "high", "low", "close", "amount", "volume")


@dataclass(frozen=True)
class DayRecord:
    date: str
    market: str
    code: str
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    amount: float
    volume: int


def parse_filename(path: str | Path) -> tuple[str, str]:
    name = str(path).replace("\\", "/").rsplit("/", 1)[-1]
    matched = FILENAME.fullmatch(name)
    if not matched:
        raise ValueError("expected sh, sz or bj + six digits + .day (case insensitive)")
    return matched["market"].lower(), matched["code"]


def iter_day_records(path: str | Path) -> Iterator[DayRecord]:
    """Read a stable local daily file, preserving unsigned volume and price cents.

    The raw amount/volume are kept in their stored units; no adjustment or
    market-data normalization is inferred. Malformed records raise ValueError.
    """
    market, code = parse_filename(path)
    with Path(path).open("rb") as stream:
        offset = 0
        while raw := stream.read(RECORD.size):
            if len(raw) != RECORD.size:
                raise ValueError(f"truncated 32-byte record at byte {offset}")
            d, o, h, l, c, amount, volume, _reserved = RECORD.unpack(raw)
            try:
                trading_date = date(d // 10000, d // 100 % 100, d % 100)
            except ValueError as exc:
                raise ValueError(f"invalid date {d} at byte {offset}") from exc
            if not math.isfinite(amount):
                raise ValueError(f"non-finite amount at byte {offset}")
            prices = tuple(Decimal(v).scaleb(-2) for v in (o, h, l, c))
            yield DayRecord(trading_date.isoformat(), market, code, *prices, amount, volume)
            offset += RECORD.size


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert a local TDX .day file to CSV on stdout.")
    parser.add_argument("file", type=Path, help="e.g. sh600000.day")
    args = parser.parse_args(argv)
    try:
        writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        for record in iter_day_records(args.file):
            writer.writerow(asdict(record))
    except (OSError, ValueError) as exc:
        print(f"tdx-day: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
