"""
Financial Modeling Prep (FMP) data client.
Fetches company fundamentals and recent news headlines.
Phase 1 will add: get_news(symbol) -> list[dict]
"""

import requests
from config import cfg

FMP_BASE = "https://financialmodelingprep.com/api/v3"


def _get(endpoint: str, params: dict = None):
    """Make a GET request to FMP and return parsed JSON."""
    params = params or {}
    params["apikey"] = cfg.FMP_API_KEY
    response = requests.get(f"{FMP_BASE}/{endpoint}", params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def get_quote(symbol: str) -> dict:
    """Return latest quote (price, market cap, PE ratio, change %) for a ticker."""
    data = _get(f"quote/{symbol}")
    if not data:
        return {}
    return data[0]
