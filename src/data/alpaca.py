"""
Alpaca data client.
Fetches daily OHLCV price bars for ticker symbols.
"""

import pandas as pd
from datetime import datetime, timedelta
from config import cfg
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockLatestBarRequest, StockBarsRequest
from alpaca.data.timeframe import TimeFrame


def get_client() -> StockHistoricalDataClient:
    return StockHistoricalDataClient(
        api_key=cfg.ALPACA_API_KEY,
        secret_key=cfg.ALPACA_SECRET_KEY,
    )


def get_latest_bar(symbol: str) -> dict:
    """Return the most recent daily bar for a single ticker."""
    client = get_client()
    request = StockLatestBarRequest(symbol_or_symbols=[symbol])
    bars = client.get_stock_latest_bar(request)
    bar = bars[symbol]
    return {
        "symbol":    symbol,
        "close":     bar.close,
        "open":      bar.open,
        "high":      bar.high,
        "low":       bar.low,
        "volume":    bar.volume,
        "timestamp": bar.timestamp,
    }


def get_price_history(symbol: str, days: int = 365) -> pd.DataFrame:
    """
    Fetch up to `days` calendar days of daily OHLCV bars for one ticker.
    Returns a DataFrame indexed by date, sorted oldest → newest.
    Used by the dashboard to draw charts.
    """
    client  = get_client()
    start   = datetime.now() - timedelta(days=days)
    request = StockBarsRequest(
        symbol_or_symbols=[symbol],
        timeframe=TimeFrame.Day,
        start=start,
    )
    bars = client.get_stock_bars(request)
    df   = bars.df
    if df.empty:
        return pd.DataFrame()
    if isinstance(df.index, pd.MultiIndex):
        df = df.xs(symbol, level="symbol")
    return df.sort_index()
