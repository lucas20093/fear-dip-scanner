"""
Smoke test — verifies all three external API connections.
Run from the project root: python smoke_test.py
Each check prints what it got back and a PASS or FAIL line.
"""

import sys
import os

# Make sure Python can find our src/ modules when running from the project root
sys.path.insert(0, os.path.dirname(__file__))

from config import cfg


def check_alpaca() -> bool:
    print("\n── Alpaca (price data) ──────────────────────────")
    if not cfg.ALPACA_API_KEY or not cfg.ALPACA_SECRET_KEY:
        print("  ERROR: ALPACA_API_KEY or ALPACA_SECRET_KEY is missing in .env")
        print("  FAIL: Alpaca")
        return False
    try:
        from src.data.alpaca import get_latest_bar
        bar = get_latest_bar("AAPL")
        print(f"  AAPL latest close : ${bar['close']:.2f}")
        print(f"  Timestamp         : {bar['timestamp']}")
        print("  PASS: Alpaca")
        return True
    except Exception as e:
        print(f"  ERROR: {e}")
        print("  FAIL: Alpaca  ← check ALPACA_API_KEY / ALPACA_SECRET_KEY")
        return False


def check_fmp() -> bool:
    print("\n── FMP (fundamentals) ───────────────────────────")
    if not cfg.FMP_API_KEY:
        print("  ERROR: FMP_API_KEY is missing in .env")
        print("  FAIL: FMP")
        return False
    try:
        from src.data.fmp import get_profile
        profile = get_profile("AAPL")
        if not profile:
            raise ValueError("Empty response — key may be invalid or rate-limited")
        print(f"  Company    : {profile.get('companyName')}")
        print(f"  Market cap : ${profile.get('mktCap', 0) / 1e12:.2f}T")
        print(f"  Sector     : {profile.get('sector')}")
        print("  PASS: FMP")
        return True
    except Exception as e:
        print(f"  ERROR: {e}")
        print("  FAIL: FMP  ← check FMP_API_KEY")
        return False


def check_claude() -> bool:
    print("\n── Claude (AI analysis) ─────────────────────────")
    if not cfg.ANTHROPIC_API_KEY:
        print("  ERROR: ANTHROPIC_API_KEY is missing in .env")
        print("  FAIL: Claude")
        return False
    try:
        from src.analysis.claude import test_connection
        reply = test_connection()
        print(f"  Reply: {reply}")
        print("  PASS: Claude")
        return True
    except Exception as e:
        print(f"  ERROR: {e}")
        print("  FAIL: Claude  ← check ANTHROPIC_API_KEY")
        return False


if __name__ == "__main__":
    print("=" * 52)
    print("  Fear-Dip Scanner — Phase 0 Smoke Test")
    print("=" * 52)

    results = {
        "Alpaca": check_alpaca(),
        "FMP":    check_fmp(),
        "Claude": check_claude(),
    }

    print("\n── Summary ──────────────────────────────────────")
    all_passed = True
    for name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {status}  {name}")
        if not passed:
            all_passed = False

    print()
    if all_passed:
        print("All connections OK. Phase 0 complete!")
    else:
        print("Some checks failed. See errors above, fix .env, and re-run.")
    print("=" * 52)
    sys.exit(0 if all_passed else 1)
