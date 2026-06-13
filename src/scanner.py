"""
Core scanner logic — importable by both scan.py and the Streamlit dashboard.
Runs the full pipeline: signal engine → strategy → AI analysis → database.
"""

from datetime import datetime
from src.signals.engine import compute_signal
from src.strategy.buy_the_dip import evaluate
from src.storage.database import init_db, create_scan, save_signal, save_analysis
from src.data.fmp import get_news
from src.analysis.claude import analyze_ticker
from src.notifier import send_alert

WATCHLIST = [
    "AAPL",  "MSFT",  "GOOGL", "AMZN", "NVDA",
    "META",  "TSLA",  "NFLX",  "AMD",  "ORCL",
]


def run_scan(force_analyze: str = None, progress_callback=None) -> dict:
    """
    Run a full scan of WATCHLIST.

    force_analyze      : ticker symbol to analyze even if not flagged (for testing)
    progress_callback  : optional function(message: str) called with status updates
                         so callers (like Streamlit) can display progress live.

    Returns a dict with:
      scan_id  : int
      signals  : list of signal dicts
      flagged  : list of (symbol, signal, recommendation) tuples
      analyses : dict of symbol -> analysis text
    """
    def log(msg):
        if progress_callback:
            progress_callback(msg)
        else:
            print(msg)

    init_db()
    scan_id = create_scan()
    signals = []
    flagged = []
    analyses = {}

    log(f"Scanning {len(WATCHLIST)} tickers...")

    for symbol in WATCHLIST:
        try:
            signal = compute_signal(symbol)
            if signal is None:
                log(f"  {symbol}: not enough data — skipping")
                continue

            save_signal(scan_id, signal)
            signals.append(signal)
            rec = evaluate(signal)

            if signal["flagged"]:
                flagged.append((symbol, signal, rec))
                log(f"  {symbol}: {signal['daily_return']*100:+.2f}%  z={signal['z_score']:+.2f}  FLAGGED")
            else:
                log(f"  {symbol}: {signal['daily_return']*100:+.2f}%  z={signal['z_score']:+.2f}")

        except Exception as e:
            log(f"  {symbol}: ERROR — {e}")

    # Run Claude analysis on flagged tickers
    for symbol, signal, rec in flagged:
        log(f"  Analyzing {symbol} with Claude...")
        try:
            headlines = get_news(symbol, limit=5)
            analysis = analyze_ticker(symbol, signal, headlines)
            save_analysis(scan_id, symbol, analysis)
            analyses[symbol] = analysis
        except Exception as e:
            log(f"  {symbol}: analysis failed — {e}")

    # Handle force_analyze ticker
    if force_analyze:
        sym = force_analyze.upper()
        if sym not in [s for s, _, _ in flagged]:
            log(f"  Force-analyzing {sym}...")
            try:
                signal = compute_signal(sym)
                if signal:
                    headlines = get_news(sym, limit=5)
                    analysis = analyze_ticker(sym, signal, headlines)
                    save_analysis(scan_id, sym, analysis)
                    analyses[sym] = analysis
            except Exception as e:
                log(f"  {sym}: analysis failed — {e}")

    # Send email if anything was flagged
    if flagged:
        log(f"  Sending email alert for {len(flagged)} flagged ticker(s)...")
        send_alert(flagged, analyses)

    return {
        "scan_id": scan_id,
        "signals": signals,
        "flagged": flagged,
        "analyses": analyses,
    }
