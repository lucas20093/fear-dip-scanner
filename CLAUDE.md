# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Activate the virtual environment first (required for all commands)
source venv/bin/activate

# Verify all three API connections are working
python smoke_test.py

# Run the scanner from the terminal
python scan.py

# Force a Claude analysis on a specific ticker (useful on calm market days)
python scan.py --analyze NVDA

# Launch the Streamlit dashboard
streamlit run src/dashboard/app.py
```

## Architecture

The app runs a single pipeline on demand: fetch prices → detect unusual drops → optionally analyze with Claude → save to SQLite → display in dashboard.

**Entry points:**
- `scan.py` — CLI runner; calls `src/scanner.py` and prints results
- `src/dashboard/app.py` — Streamlit dashboard; also calls `src/scanner.py` via the "Scan Now" button
- `src/scanner.py` — the shared core: imports from all other modules and orchestrates one full scan

**Data flow through `run_scan()`:**
1. `src/signals/engine.compute_signal(symbol)` — fetches 60 calendar days of daily bars from Alpaca, computes daily returns, calculates a z-score against the trailing 33-day baseline, flags if z-score < -2.0
2. `src/strategy/buy_the_dip.evaluate(signal)` — classifies flagged signals as "moderate" or "strong" based on z-score threshold (-3.0)
3. `src/data/fmp.get_news(symbol)` — fetches up to 5 recent headlines from FMP's stable API (`/stable/news/stock`) for flagged tickers only
4. `src/analysis/claude.analyze_ticker(symbol, signal, headlines)` — builds a prompt and calls Claude Haiku; returns plain-English analysis
5. `src/storage/database` — writes scan, signals, and analyses to `fear_dip.db` (SQLite)

**Key config constants:**
- `LOOKBACK_DAYS = 33` and `FLAG_THRESHOLD = -2.0` in `src/signals/engine.py`
- `WATCHLIST` in `src/scanner.py`
- Claude model: `claude-haiku-4-5-20251001` in `src/analysis/claude.py`

**API notes:**
- FMP: must use `/stable/` namespace — the old `/api/v3/` endpoints return 403 for new free-tier accounts
- Alpaca bars response has a MultiIndex `(symbol, timestamp)`; use `.xs(symbol, level="symbol")` to flatten it
- All keys loaded via `config.py` → `cfg` singleton; never read `os.getenv` directly in modules

**sys.path:** Both `scan.py` and `src/dashboard/app.py` insert the project root into `sys.path` so that `from config import cfg` and `from src.*` resolve correctly regardless of working directory.
