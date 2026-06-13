"""
Alpaca data client.
Fetches daily OHLCV price bars for a list of ticker symbols.
Phase 1 will add: get_bars(symbols, start, end) -> pd.DataFrame
"""

from config import cfg
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockLatestBarRequest


def get_client() -> StockHistoricalDataClient:
    """Return an authenticated Alpaca data client."""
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
        "symbol": symbol,
        "close": bar.close,
        "open": bar.open,
        "high": bar.high,
        "low": bar.low,
        "volume": bar.volume,
        "timestamp": bar.timestamp,
    }
