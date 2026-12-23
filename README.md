# TDX Day Tools

A small, offline Python reader for common TongDaXin (通达信 / TDX) 32-byte daily market-data files. It extracts a standalone parser from a maintained personal market-data workflow, without including any trading strategies, account information, credentials, or market datasets.

## What it does

- Read locally obtained `shXXXXXX.day`, `szXXXXXX.day`, or `bjXXXXXX.day` files.
- Export daily dates, exchange, code, OHLC prices, raw turnover amount and raw volume to CSV.
- Preserve unsigned 32-bit volume values (important for some large-volume index records).
- Reject malformed file lengths, invalid dates, and non-finite amounts.
- Stream records using the Python standard library; no API keys, requests, or third-party Python packages.

## Usage

Python 3.10+ is required. From a checkout:

```sh
python3 -m tdx_day /path/to/sh600000.day > daily.csv
```

Only use files you have permission to access. The CSV is written to standard output. On a parsing error the command exits nonzero; a redirected CSV may contain partial output, so check the exit status before using it.

Library:

```python
from tdx_day import iter_day_records

for row in iter_day_records("sh600000.day"):
    print(row.date, row.close, row.volume)
```

The common little-endian 32-byte layout is date (YYYYMMDD), open/high/low/close in integer cents, floating-point amount, unsigned volume, and a reserved word. Dates are exported as ISO dates, prices as exact decimal values, and raw amount/volume fields without inferred units or adjustments. The parser targets this specific format, not every vendor format, adjusted-price series, or intraday file. It does not download data or provide financial advice.

## Development

```sh
python3 -m unittest discover -s tests -v
```

Tests generate synthetic binary fixtures. No original data files are redistributed. Bug reports and contributions with synthetic, minimal test cases are welcome.

## License

MIT. This independent utility is not affiliated with the TDX software vendor. Data rights remain with their respective holders.
