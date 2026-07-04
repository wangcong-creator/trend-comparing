# Trend Comparing

## What This Project Does

Compares the price trend of a chosen basket of stocks/ETFs on one interactive chart. The key fix over the first prototype: every series is **re-rebased to a common origin whenever the visible time window changes** (see "Rebasing" below) — that's what makes tickers with wildly different IPO dates (KO 1962 vs. QQQ 1999) actually comparable, instead of the long-listed names visually dominating and the recent ones looking flat.

This project is **deprecated from** (independent of) `stock-dashboard/` and `etf-decay-charts/` — it does not share config, cache, or deployment target with either.

## Files

| File | Role |
|---|---|
| `fetch_data.py` | Python/yfinance data pipeline. Run once (or whenever you change the ticker list) to produce `prices.json`. |
| `prices.json` | Generated data file: `{order: [...], series: {TICKER: {dates:[...], prices:[...]}}}`. Not hand-edited. |
| `index.html` | The chart. Loads `prices.json` at runtime via `fetch()` — all interactivity (range, rebasing, tickers) happens in the browser with no further Python involved. |

## Prerequisites

```
pip install yfinance pandas
```

(Shared `.venv/` at repo root — see root [CLAUDE.md](../CLAUDE.md).)

## How to Run

```
.venv/bin/python3 trend-comparing/fetch_data.py     # (re)generate prices.json
cd trend-comparing && python3 -m http.server 8000   # serve it — see note below
```

Then open `http://localhost:8000/`.

> **Why a local server and not just double-clicking index.html:** `index.html` loads `prices.json` via `fetch()`, and browsers block `fetch()` of local files opened via `file://`. If you skip the server, the page shows an in-page error with this same instruction.

## Choosing Stocks

Two levels:

- **In the browser (fast path):** type a ticker in the "Tickers" box and click Add, or remove one via the × on its chip. This only works for tickers already present in `prices.json` — if you add one that isn't there, the UI tells you to add it to the script and rerun.
- **Adding genuinely new data:** edit the `TICKERS` list at the top of `fetch_data.py`:
  ```python
  TICKERS = ["DUK", "KO", "WMT", "QQQ"]
  ```
  then rerun `fetch_data.py` and reload the page.

## Rebasing (the core mechanic)

`rebaseSeries()` in `index.html` re-normalizes every series to 100% (linear mode) or 1× (log mode) at the **first visible date of the current window**, then draws only from that date onward. Change the window — via a preset button, the date pickers, or dragging the dataZoom slider — and every line gets rebased again from the new starting point. This is what makes "pick 2015 as the start" put all tickers at the same origin and let you read their divergence directly.

**Edge case:** if a ticker's own history starts *after* the requested window start (e.g. QQQ in a window beginning 1990, since QQQ didn't list until 1999), that ticker is rebased to its own first available date instead, and flagged (`*` in the legend, a note above the footer, "(own start)" in the tooltip) rather than silently dropped or plotted with a fabricated origin.

## Time-range controls

Three controls, always in sync:
- Preset buttons: 1M, 3M, 6M, YTD, 1Y, 3Y, 5Y, 10Y, MAX.
- Custom `From` / `To` date pickers.
- An ECharts dataZoom slider under the chart — drag its handles to zoom into any period; the window recomputes (and rebases) to match, then the slider resets to show the new window at 100%.

## Y-axis modes

- **Log ("Growth × since window start")** — default. Better for long windows spanning huge compounding differences (e.g. WMT's ~9,700× since 1972 vs. QQQ's ~17× since 1999) since equal percentage moves get equal visual distance.
- **Linear ("% return since window start")** — easier to read for short windows where the relative moves are all a similar order of magnitude.

## Tooltip & legend

- Tooltip: vertical crosshair, axis-triggered, rows sorted best-to-worst by % return, color-matched markers.
- Legend: shows each ticker's total return over the current window next to its name (e.g. "QQQ +142%"); still click to toggle a line's visibility.

## Data

- Each ticker's full price history is pulled via `yfinance` with `period="max"` (auto-adjusted close for splits/dividends), which goes back to IPO/listing or as far as Yahoo Finance has data.
- Colors are fixed per ticker (dark-theme-validated categorical palette, see the `dataviz` skill) in the order tickers first appear in `prices.json` — a ticker keeps its color even as other tickers are toggled on/off.
- A commented-out `fetchFromStooq()` stub in `index.html` documents a fully-dynamic, backend-free alternative (Stooq's CORS-friendly CSV endpoint) if you ever want to drop the Python step entirely. Not wired up by default.

## Status

Working prototype. Not yet deployed anywhere — run the local server above and open in a browser.
