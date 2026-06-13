"""
Core scanner — importable by scan.py and the Streamlit dashboard.
Fetches all symbols in one Alpaca call, scores each with quant indicators,
runs Claude analysis on flagged tickers, saves everything to SQLite.
"""

from src.signals.engine import compute_signals_batch, compute_signal
from src.strategy.buy_the_dip import evaluate
from src.storage.database import init_db, create_scan, save_signal, save_analysis
from src.data.fmp import get_news
from src.analysis.claude import analyze_ticker
from src.notifier import send_alert
from src.universe import WATCHLIST


def run_scan(force_analyze: str = None, progress_callback=None) -> dict:
    """
    Run a full scan of WATCHLIST.

    force_analyze     : ticker to analyze even if not flagged (for testing)
    progress_callback : optional fn(str) for live status updates (used by Streamlit)

    Returns dict: scan_id, signals, flagged, analyses
    """
    def log(msg):
        if progress_callback:
            progress_callback(msg)
        else:
            print(msg)

    init_db()
    scan_id  = create_scan()
    signals  = []
    flagged  = []
    analyses = {}

    log(f"Fetching bars for {len(WATCHLIST)} tickers in one call...")
    all_signals = compute_signals_batch(WATCHLIST)
    log(f"Done. Computing signals...")

    for symbol in WATCHLIST:
        signal = all_signals.get(symbol)
        if signal is None:
            log(f"  {symbol}: insufficient data — skipped")
            continue

        save_signal(scan_id, signal)
        signals.append(signal)
        rec = evaluate(signal)

        if signal["flagged"]:
            flagged.append((symbol, signal, rec))
            log(f"  {symbol}: {signal['daily_return']*100:+.2f}%  "
                f"z={signal['z_score']:+.2f}  RSI={signal['rsi']}  "
                f"fear={signal['fear_score']}  FLAGGED")
        else:
            log(f"  {symbol}: {signal['daily_return']*100:+.2f}%  "
                f"z={signal['z_score']:+.2f}  RSI={signal['rsi']}  fear={signal['fear_score']}")

    # Claude analysis for flagged tickers
    for symbol, signal, rec in flagged:
        log(f"  Analyzing {symbol} with Claude...")
        try:
            headlines = get_news(symbol, limit=5)
            analysis  = analyze_ticker(symbol, signal, headlines)
            save_analysis(scan_id, symbol, analysis)
            analyses[symbol] = analysis
        except Exception as e:
            log(f"  {symbol}: analysis failed — {e}")

    # Force-analyze mode
    if force_analyze:
        sym = force_analyze.upper()
        if sym not in [s for s, _, _ in flagged]:
            log(f"  Force-analyzing {sym}...")
            try:
                signal = compute_signal(sym)
                if signal:
                    headlines = get_news(sym, limit=5)
                    analysis  = analyze_ticker(sym, signal, headlines)
                    save_analysis(scan_id, sym, analysis)
                    analyses[sym] = analysis
            except Exception as e:
                log(f"  {sym}: analysis failed — {e}")

    if flagged:
        log(f"  Sending email alert for {len(flagged)} ticker(s)...")
        send_alert(flagged, analyses)

    return {
        "scan_id":  scan_id,
        "signals":  signals,
        "flagged":  flagged,
        "analyses": analyses,
    }
