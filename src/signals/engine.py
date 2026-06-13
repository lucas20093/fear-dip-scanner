"""
Signal engine — quant-grade fear detection.

For each ticker, computes:
  - Z-score          : today's return vs. 33-day baseline (how unusual is this drop)
  - RSI (14-day)     : momentum oscillator; below 30 = oversold territory
  - Bollinger %B     : position within Bollinger Bands; <0 = below lower band
  - Volume ratio     : today's volume vs. 20-day average; >2x = unusual activity
  - Fear score       : 0-100 composite of all four signals (higher = bigger opportunity)

Flags a ticker when fear_score >= 40 OR z_score < -2.0.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from config import cfg

LOOKBACK_DAYS   = 33
FLAG_Z_THRESHOLD    = -2.0
FLAG_SCORE_THRESHOLD = 40.0
RSI_PERIOD      = 14
BB_PERIOD       = 20
VOL_PERIOD      = 20


# ── Alpaca batch fetch ────────────────────────────────────

BATCH_SIZE = 100  # symbols per Alpaca request — keeps response sizes manageable


def fetch_bars_batch(symbols: list) -> dict:
    """
    Fetch ~90 days of daily bars for a large list of symbols.
    Splits into chunks of BATCH_SIZE to stay within API limits.
    Returns dict of symbol -> DataFrame (sorted by date, oldest first).
    Missing or invalid symbols are silently omitted.
    """
    client = StockHistoricalDataClient(
        api_key=cfg.ALPACA_API_KEY,
        secret_key=cfg.ALPACA_SECRET_KEY,
    )
    start  = datetime.now() - timedelta(days=90)
    result = {}

    chunks = [symbols[i:i + BATCH_SIZE] for i in range(0, len(symbols), BATCH_SIZE)]

    for chunk in chunks:
        try:
            request = StockBarsRequest(
                symbol_or_symbols=chunk,
                timeframe=TimeFrame.Day,
                start=start,
            )
            bars   = client.get_stock_bars(request)
            df_all = bars.df
            if df_all.empty:
                continue
            for symbol in chunk:
                try:
                    df = df_all.xs(symbol, level="symbol").sort_index().copy()
                    if not df.empty:
                        result[symbol] = df
                except KeyError:
                    pass
        except Exception:
            pass  # skip bad chunks; individual symbols will be missing from results

    return result


# ── Individual quant indicators ───────────────────────────

def _rsi(close: pd.Series, period: int = RSI_PERIOD) -> float:
    delta = close.diff()
    gain  = delta.clip(lower=0).rolling(period).mean()
    loss  = (-delta.clip(upper=0)).rolling(period).mean()
    rs    = gain / loss.replace(0, np.nan)
    rsi   = 100 - (100 / (1 + rs))
    val   = rsi.iloc[-1]
    return float(val) if not np.isnan(val) else 50.0


def _bollinger_pct_b(close: pd.Series, period: int = BB_PERIOD) -> float:
    """
    %B: 0 = at lower band, 1 = at upper band, <0 = below lower band.
    A negative value means the stock has broken below its normal range.
    """
    mid   = close.rolling(period).mean()
    std   = close.rolling(period).std()
    upper = mid + 2 * std
    lower = mid - 2 * std
    band_width = (upper - lower).iloc[-1]
    if band_width < 0.0001:
        return 0.5
    pct_b = (close.iloc[-1] - lower.iloc[-1]) / band_width
    return float(pct_b)


def _volume_ratio(volume: pd.Series, period: int = VOL_PERIOD) -> float:
    """Today's volume as a multiple of the recent average. >2 = elevated fear selling."""
    avg = volume.iloc[-(period + 1):-1].mean()
    if avg < 1:
        return 1.0
    return round(float(volume.iloc[-1] / avg), 2)


def _fear_score(z_score: float, rsi: float, pct_b: float, vol_ratio: float) -> float:
    """
    Composite 0-100 fear score. Higher = more fear = bigger potential opportunity.
    Weights: z-score 35%, RSI 35%, Bollinger %B 20%, volume 10%.
    """
    # Z-score: z=-4 -> 100, z=0 -> 0, capped
    z_comp   = min(100.0, max(0.0, (-z_score / 4.0) * 100))
    # RSI: 20 -> 100, 50 -> 0, capped
    rsi_comp = min(100.0, max(0.0, (50 - rsi) * 2))
    # Bollinger: pct_b=0 -> 50, pct_b=-0.5 -> 100, pct_b=1 -> 0
    bb_comp  = min(100.0, max(0.0, (0.5 - pct_b) * 100))
    # Volume: 1x -> 0, 3x -> 100
    vol_comp = min(100.0, max(0.0, (vol_ratio - 1) * 50))

    score = 0.35 * z_comp + 0.35 * rsi_comp + 0.20 * bb_comp + 0.10 * vol_comp
    return round(score, 1)


# ── Main signal computation ───────────────────────────────

def _compute_from_df(df: pd.DataFrame, symbol: str):
    if len(df) < LOOKBACK_DAYS + 2:
        return None

    df = df.copy()
    df["return"] = df["close"].pct_change()
    df = df.dropna(subset=["return"])

    if len(df) < LOOKBACK_DAYS + 1:
        return None

    today_return = float(df["return"].iloc[-1])

    # Sanity check: single-day moves beyond ±40% are almost always bad data
    # (splits, dividend adjustments, data feed errors) — not real market events
    if abs(today_return) > 0.40:
        return None

    baseline     = df["return"].iloc[-(LOOKBACK_DAYS + 1):-1]
    mean         = float(baseline.mean())
    std          = float(baseline.std())
    z_score      = (today_return - mean) / std if std > 0.0001 else 0.0

    rsi       = _rsi(df["close"])
    pct_b     = _bollinger_pct_b(df["close"])
    vol_ratio = _volume_ratio(df["volume"])
    fear      = _fear_score(z_score, rsi, pct_b, vol_ratio)

    flagged = (z_score < FLAG_Z_THRESHOLD) or (fear >= FLAG_SCORE_THRESHOLD)

    return {
        "symbol":       symbol,
        "date":         df.index[-1].date().isoformat(),
        "daily_return": round(today_return, 6),
        "z_score":      round(z_score, 4),
        "rsi":          round(rsi, 1),
        "pct_b":        round(pct_b, 3),
        "vol_ratio":    vol_ratio,
        "fear_score":   fear,
        "flagged":      flagged,
    }


def compute_signals_batch(symbols: list) -> dict:
    """
    Compute signals for a list of symbols using a single Alpaca API call.
    Returns dict of symbol -> signal dict (or None if insufficient data).
    """
    bars = fetch_bars_batch(symbols)
    return {
        symbol: _compute_from_df(df, symbol)
        for symbol, df in bars.items()
    }


def compute_signal(symbol: str):
    """Compute signal for a single ticker (used by force_analyze)."""
    result = compute_signals_batch([symbol])
    return result.get(symbol)
