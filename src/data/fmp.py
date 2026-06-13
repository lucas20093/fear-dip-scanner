"""
Financial Modeling Prep (FMP) data client.
Fetches company fundamentals and recent news headlines.

Uses FMP's stable API namespace (/stable/) — the old /api/v3/ endpoints
return 403 for new free-tier accounts.
"""

import requests
from config import cfg

FMP_STABLE = "https://financialmodelingprep.com/stable"


def _get(endpoint: str, params: dict = None):
    """Make a GET request to FMP stable API and return parsed JSON."""
    params = params or {}
    params["apikey"] = cfg.FMP_API_KEY
    response = requests.get(f"{FMP_STABLE}/{endpoint}", params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def get_quote(symbol: str) -> dict:
    """Return latest quote (price, market cap, PE ratio, change %) for a ticker."""
    data = _get("quote", params={"symbol": symbol})
    if not data:
        return {}
    if isinstance(data, list):
        return data[0]
    return data


def get_news(symbol: str, limit: int = 5) -> list:
    """
    Return up to `limit` recent news headlines for a ticker.
    Returns a list of plain strings (headline + source).
    Falls back to an empty list if the endpoint is unavailable.
    """
    try:
        data = _get("news/stock", params={"symbol": symbol, "limit": limit})
        if not isinstance(data, list):
            return []
        headlines = []
        for item in data[:limit]:
            title = item.get("title") or item.get("headline") or ""
            source = item.get("site") or item.get("source") or ""
            if title:
                headlines.append(f"{title} ({source})" if source else title)
        return headlines
    except Exception:
        return []
