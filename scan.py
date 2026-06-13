"""
Fear-Dip Scanner — main script.
Run with: venv/bin/python scan.py

Flags large-cap tech stocks with unusual drops, then asks Claude
to analyze each flagged ticker using recent news context.

Optional: venv/bin/python scan.py --analyze AAPL
  Forces a Claude analysis on any ticker regardless of whether it was flagged.
  Useful for testing Phase 2 on calm market days.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime
from src.signals.engine import compute_signal
from src.strategy.buy_the_dip import evaluate
from src.storage.database import init_db, create_scan, save_signal, save_analysis
from src.data.fmp import get_news
from src.analysis.claude import analyze_ticker

WATCHLIST = [
    "AAPL",  # Apple
    "MSFT",  # Microsoft
    "GOOGL", # Alphabet (Google)
    "AMZN",  # Amazon
    "NVDA",  # Nvidia
    "META",  # Meta
    "TSLA",  # Tesla
    "NFLX",  # Netflix
    "AMD",   # AMD
    "ORCL",  # Oracle
]


def run_analysis(scan_id: int, symbol: str, signal: dict) -> None:
    """Fetch news, call Claude, print and save the analysis."""
    print(f"\n  Fetching news for {symbol}...")
    headlines = get_news(symbol, limit=5)

    print(f"  Asking Claude to analyze {symbol}...\n")
    analysis = analyze_ticker(symbol, signal, headlines)

    save_analysis(scan_id, symbol, analysis)

    print("  ┌─ Claude's Analysis " + "─" * 32)
    for line in analysis.split("\n"):
        print(f"  │ {line}")
    print("  └" + "─" * 52)


def run_scan(force_analyze: str = None):
    print("=" * 54)
    print("  Fear-Dip Scanner")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 54)

    init_db()
    scan_id = create_scan()
    flagged = []

    print(f"\nScanning {len(WATCHLIST)} tickers...\n")

    for symbol in WATCHLIST:
        try:
            signal = compute_signal(symbol)
            if signal is None:
                print(f"  {symbol:<6}  not enough data — skipping")
                continue

            save_signal(scan_id, signal)
            rec = evaluate(signal)

            ret_str = f"{signal['daily_return'] * 100:+.2f}%"
            z_str   = f"z={signal['z_score']:+.2f}"

            if signal["flagged"]:
                flagged.append((symbol, signal, rec))
                tag = "*** FLAGGED ***" if rec["strength"] == "strong" else "* flagged *"
                print(f"  {symbol:<6}  {ret_str:>8}  {z_str}  {tag}")
            else:
                print(f"  {symbol:<6}  {ret_str:>8}  {z_str}")

        except Exception as e:
            print(f"  {symbol:<6}  ERROR: {e}")

    print(f"\n{'─' * 54}")

    # ── AI Analysis for flagged tickers ───────────────────
    if flagged:
        print(f"\n{len(flagged)} ticker(s) flagged — running Claude analysis:\n")
        for symbol, signal, rec in flagged:
            print(f"  {symbol}  ({rec['strength'].upper()})  "
                  f"{rec['daily_return_pct']:+.2f}%  —  {rec['reason']}")
            run_analysis(scan_id, symbol, signal)
    else:
        print("\nNo unusual drops detected today.")

    # ── Force-analyze mode (for testing on calm days) ─────
    if force_analyze:
        symbol = force_analyze.upper()
        if symbol not in [s for s, _, _ in flagged]:
            print(f"\n--analyze flag: running Claude analysis on {symbol} (not flagged today)\n")
            try:
                signal = compute_signal(symbol)
                if signal is None:
                    print(f"  Not enough price data for {symbol}.")
                else:
                    run_analysis(scan_id, symbol, signal)
            except Exception as e:
                print(f"  ERROR analyzing {symbol}: {e}")

    print("\n" + "=" * 54)


if __name__ == "__main__":
    force = None
    if "--analyze" in sys.argv:
        idx = sys.argv.index("--analyze")
        if idx + 1 < len(sys.argv):
            force = sys.argv[idx + 1]
        else:
            print("Usage: venv/bin/python scan.py --analyze TICKER")
            sys.exit(1)

    run_scan(force_analyze=force)
