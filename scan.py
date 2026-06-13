"""
Fear-Dip Scanner — Phase 1 main script.
Run with: venv/bin/python scan.py

Checks each ticker in WATCHLIST for an unusual price drop today,
saves results to the database, and prints any flagged stocks.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime
from src.signals.engine import compute_signal
from src.strategy.buy_the_dip import evaluate
from src.storage.database import init_db, create_scan, save_signal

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


def run_scan():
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
                flagged.append(rec)
                tag = "*** FLAGGED ***" if rec["strength"] == "strong" else "* flagged *"
                print(f"  {symbol:<6}  {ret_str:>8}  {z_str}  {tag}")
            else:
                print(f"  {symbol:<6}  {ret_str:>8}  {z_str}")

        except Exception as e:
            print(f"  {symbol:<6}  ERROR: {e}")

    print(f"\n{'─' * 54}")

    if flagged:
        print(f"\n{len(flagged)} ticker(s) flagged for review:\n")
        for rec in flagged:
            print(f"  {rec['symbol']}  ({rec['strength'].upper()})")
            print(f"    {rec['reason']}")
            print(f"    Return today: {rec['daily_return_pct']:+.2f}%")
            print()
    else:
        print("\nNo unusual drops detected today.")

    print("=" * 54)


if __name__ == "__main__":
    run_scan()
