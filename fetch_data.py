#!/usr/bin/env python3
"""
fetch_data.py — Data pipeline for the trend-comparing chart.

Downloads full price history (yfinance period="max", i.e. from IPO/listing
or as far back as Yahoo Finance has data) for each ticker in TICKERS and
writes a single prices.json keyed by ticker -> {dates: [...], prices: [...]}.

index.html loads prices.json at runtime (via fetch) — it does no fetching
of its own. This keeps the front-end fast (no yfinance round-trip in the
browser) and lets it be reviewed/committed as a plain data file.

To add or remove a ticker: edit TICKERS below and re-run this script.

Usage:
  .venv/bin/python3 fetch_data.py
Output: prices.json
"""
import json
import warnings
from pathlib import Path

import yfinance as yf

warnings.filterwarnings("ignore")

# ── Config ────────────────────────────────────────────────────────────────────
# Edit this list and re-run to add/remove tickers from the dataset available
# to the front-end. (The front-end's ticker chips can only pick among tickers
# already fetched here — see index.html's "not in prices.json" message.)
TICKERS = ["DUK", "KO", "WMT", "QQQ"]


def fetch_series(ticker: str):
    """Download full history and return (series_dict, None) or (None, error)."""
    try:
        hist = yf.download(ticker, period="max", auto_adjust=True, progress=False)
        if hist.empty:
            return None, "no data returned"
        close = hist["Close"]
        if hasattr(close, "columns"):  # yfinance sometimes returns a 1-col DataFrame
            close = close.iloc[:, 0]
        close = close.dropna()
        if len(close) < 30:
            return None, f"only {len(close)} data points"
        dates = [d.strftime("%Y-%m-%d") for d in close.index]
        prices = [round(float(v), 6) for v in close.values]
        return {"dates": dates, "prices": prices}, None
    except Exception as exc:
        return None, str(exc)


def main():
    data = {}
    order = []
    for ticker in TICKERS:
        print(f"Fetching {ticker} ...", end=" ")
        series, err = fetch_series(ticker)
        if series is None:
            print(f"SKIPPED ({err})")
            continue
        print(f"OK  {series['dates'][0]} → {series['dates'][-1]}  ({len(series['dates'])} days)")
        data[ticker] = series
        order.append(ticker)

    if not order:
        print("No tickers fetched successfully — aborting.")
        return

    payload = {"order": order, "series": data}
    out = Path(__file__).parent / "prices.json"
    out.write_text(json.dumps(payload), encoding="utf-8")
    print(f"\nWrote {out}  ({out.stat().st_size / 1024:.0f} KB, {len(order)} tickers)")


if __name__ == "__main__":
    main()
