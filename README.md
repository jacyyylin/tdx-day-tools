# TDX Day Tools

**Make historical market data trustworthy, portable, and reproducible.**

A lightweight, open-source ingestion layer for extracting historical Chinese-market daily records from the common TongDaXin (通达信 / TDX) binary format into transparent, interoperable data.

[![Tests](https://github.com/jacyyylin/tdx-day-tools/actions/workflows/test.yml/badge.svg)](https://github.com/jacyyylin/tdx-day-tools/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
[![License: MIT](https://img.shields.io/badge/License-MIT-2EA44F.svg)](LICENSE)
![Runtime dependencies](https://img.shields.io/badge/runtime_dependencies-0-1976D2)
[中文文档](README.zh-CN.md)

## Why this matters

Reliable research starts at the ingestion layer, not at the model. Historical market-data archives are often stored in vendor-specific binary formats. Small decoding errors can silently corrupt years of price history and downstream analytics: for example, interpreting a 32-bit unsigned volume as signed turns a large positive observation into a negative one.

TDX Day Tools offers an inspectable bridge between locally held binary files and open tabular workflows. Its goal is to make it easier for independent developers, researchers, students, and data engineers to reproduce their data preparation without depending on a proprietary service, API key, or heavyweight runtime.

The project was extracted from an actively maintained personal market-data workflow. This public repository contains the independent parser, documentation, and synthetic tests—not private strategies, market datasets, or credentials. It is an early-stage open-source project seeking real-world feedback.

## From binary archives to open data

```mermaid
flowchart LR
    A["Local .day files"] --> B["32-byte record decoder"]
    B --> C["Date and numeric checks"]
    C --> D["Typed Python records"]
    D --> E["CSV / downstream analysis"]
```

| Engineering principle | Implementation |
| --- | --- |
| Fidelity | Exact decimal OHLC prices; unsigned 32-bit volume preserved |
| Transparency | Explicit little-endian binary layout and documented field semantics |
| Reliability | Rejects truncated records, invalid dates and non-finite turnover amounts |
| Portability | Python standard library only; no network calls, credentials or vendor SDK |
| Scalability | Iterates through records without loading the whole input file |
| Reproducibility | Synthetic test fixtures and CI across Python 3.10, 3.12 and 3.13 |

## Quick start

Requires Python 3.10 or newer. Clone the repository and run:

```sh
git clone https://github.com/jacyyylin/tdx-day-tools.git
cd tdx-day-tools
python3 -m tdx_day /path/to/sh600000.day > daily.csv
```

The command supports files named `shXXXXXX.day`, `szXXXXXX.day`, and `bjXXXXXX.day` (case insensitive). It emits CSV to standard output. Check the command's exit status before using the CSV: a malformed input can produce partial output before the parser stops.

### Use as a Python module

```python
from tdx_day import iter_day_records

for row in iter_day_records("sh600000.day"):
    print(row.date, row.market, row.code, row.close, row.volume)
```

Sample CSV structure (illustrative synthetic values, not market data):

```csv
date,market,code,open,high,low,close,amount,volume
2026-01-05,bj,000001,10.12,10.40,10.01,10.33,123456.0,2491496220
```

## Data contract

Each supported record occupies 32 bytes. The byte order is little-endian.

| Byte offset | Field | Representation |
| ---: | --- | --- |
| 0 | Trading date | uint32, YYYYMMDD |
| 4 | Open | uint32, integer cents |
| 8 | High | uint32, integer cents |
| 12 | Low | uint32, integer cents |
| 16 | Close | uint32, integer cents |
| 20 | Turnover amount | float32, raw value |
| 24 | Volume | uint32, raw value |
| 28 | Reserved | uint32, ignored |

The parser returns ISO-formatted dates, exchange and code from the filename, and OHLC numbers as exact Python `Decimal` values. Amount and volume retain their stored values; the tool intentionally does not infer their units, corporate-action adjustments, trading calendar, or asset type.

**Scope:** the common TDX daily-file layout, not every variant of vendor data, minute-level records, or adjusted-price series. The tool is an ingestion component—not a downloader, stock selector, trading engine, or substitute for dataset validation.

## Applications

- Research and backtesting: convert local archives into readable inputs for a separately validated research pipeline.
- Data engineering: build repeatable importers, reconcile records, and inspect unusual volume values.
- Education: study binary encoding, numeric precision, and the relationship between input quality and analytical reliability.

These are intended use cases, not assertions of existing adoption.

## Quality and development

```sh
python3 -m unittest discover -s tests -v
```

The tests cover filename validation, date and price decoding, empty files, unsigned large volume, multiple records, malformed input, and CSV output. Fixtures are generated from synthetic data; no licensed data is redistributed.

See [contribution guide](CONTRIBUTING.md) for reproducing format issues and submitting changes. Practical improvements are welcome: more documented file variants, clearly specified validation behavior, and test coverage for edge cases.

## License and data rights

[MIT License](LICENSE). TDX Day Tools is an independent project, not affiliated with or endorsed by the software vendor. Use only local files you are authorized to access. Market data and trademarks remain the property of their respective rights holders.
