"""
Fear-Dip Scanner — command-line entry point.
Run with: venv/bin/python scan.py
          venv/bin/python scan.py --analyze AAPL
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime
from src.scanner import run_scan, WATCHLIST


def main():
    force = None
    if "--analyze" in sys.argv:
        idx = sys.argv.index("--analyze")
        if idx + 1 < len(sys.argv):
            force = sys.argv[idx + 1]
        else:
            print("Usage: venv/bin/python scan.py --analyze TICKER")
            sys.exit(1)

    print("=" * 54)
    print("  Fear-Dip Scanner")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 54 + "\n")

    result = run_scan(force_analyze=force)

    print(f"\n{'─' * 54}")

    if result["flagged"]:
        print(f"\n{len(result['flagged'])} ticker(s) flagged:\n")
        for symbol, signal, rec in result["flagged"]:
            print(f"  {symbol}  ({rec['strength'].upper()})  "
                  f"{signal['daily_return']*100:+.2f}%  z={signal['z_score']:+.2f}")
            if symbol in result["analyses"]:
                print()
                for line in result["analyses"][symbol].split("\n"):
                    print(f"    {line}")
            print()
    else:
        print("\nNo unusual drops detected today.")

    if force and force.upper() in result["analyses"]:
        sym = force.upper()
        print(f"\n── Force analysis: {sym} ──")
        for line in result["analyses"][sym].split("\n"):
            print(f"  {line}")

    print("\n" + "=" * 54)


if __name__ == "__main__":
    main()
