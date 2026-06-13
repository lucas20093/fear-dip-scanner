"""
Signal engine.
Fetches recent price history and flags tickers with unusually large drops.
A drop is "unusual" when its z-score falls below -2.0 (2 standard deviations
below the stock's own recent average — not compared to the market).
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from config import cfg

LOOKBACK_DAYS = 33   # days of returns used to build the baseline
FLAG_THRESHOLD = -2.0  # z-score below this triggers a flag


def _get_bars(symbol: str) -> pd.DataFrame:
    """Fetch the last ~37 daily bars for a ticker and return as a DataFrame."""
    client = StockHistoricalDataClient(
        api_key=cfg.ALPACA_API_KEY,
        secret_key=cfg.ALPACA_SECRET_KEY,
    )
    start = datetime.now() - timedelta(days=60)  # wide window to ensure enough trading days
    request = StockBarsRequest(
        symbol_or_symbols=[symbol],
        timeframe=TimeFrame.Day,
        start=start,
    )
    bars = client.get_stock_bars(request)
    df = bars.df
    if df.empty:
        return pd.DataFrame()
    # bars.df has a MultiIndex (symbol, timestamp) — drop the symbol level
    if isinstance(df.index, pd.MultiIndex):
        df = df.xs(symbol, level="symbol")
    return df.sort_index()


def compute_signal(symbol: str) -> dict:
    """
    Compute the fear-dip signal for one ticker.
    Returns a dict with return, z-score, and whether the ticker is flagged.
    Returns None if there is not enough price history.
    """
    df = _get_bars(symbol)

    if len(df) < LOOKBACK_DAYS + 2:
        return None

    # Daily return = (today's close - yesterday's close) / yesterday's close
    df["return"] = df["close"].pct_change()
    df = df.dropna(subset=["return"])

    if len(df) < LOOKBACK_DAYS + 1:
        return None

    today_return = float(df["return"].iloc[-1])
    baseline = df["return"].iloc[-(LOOKBACK_DAYS + 1):-1]  # last N days excluding today

    mean = float(baseline.mean())
    std = float(baseline.std())

    if std < 0.0001:  # flat stock — avoid division by near-zero
        z_score = 0.0
    else:
        z_score = (today_return - mean) / std

    return {
        "symbol": symbol,
        "date": df.index[-1].date().isoformat(),
        "daily_return": round(today_return, 6),
        "z_score": round(z_score, 4),
        "flagged": z_score < FLAG_THRESHOLD,
    }
