"""
Claude AI analysis module.
Sends a flagged ticker's signal data and recent news to Claude
and returns a plain-English analysis of whether the drop is a
buying opportunity or a warning sign.
"""

import anthropic
from config import cfg

MODEL = "claude-haiku-4-5-20251001"


def get_client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=cfg.ANTHROPIC_API_KEY)


def test_connection() -> str:
    """Send a minimal prompt to verify the API key works."""
    client = get_client()
    message = client.messages.create(
        model=MODEL,
        max_tokens=64,
        messages=[{"role": "user", "content": "Reply with exactly: Claude API connection successful."}],
    )
    return message.content[0].text


def analyze_ticker(symbol: str, signal: dict, news_headlines: list) -> str:
    """
    Ask Claude whether a flagged stock's drop is a buying opportunity or a warning.

    signal         : dict from compute_signal() — contains daily_return, z_score, date
    news_headlines : list of recent headline strings from FMP
    Returns        : plain-English analysis as a string
    """
    ret_pct = signal["daily_return"] * 100
    z = signal["z_score"]
    date = signal["date"]

    if news_headlines:
        news_block = "\n".join(f"  - {h}" for h in news_headlines)
    else:
        news_block = "  No recent news headlines available."

    prompt = f"""You are a financial analyst assistant helping a non-technical investor evaluate a sharp stock drop.

Stock: {symbol}
Date: {date}
Today's price change: {ret_pct:+.2f}%
Z-score: {z:+.2f} (this drop was {abs(z):.1f} standard deviations worse than this stock's typical daily move)

Recent news headlines:
{news_block}

Please provide a concise analysis covering three things:
1. What likely drove this drop (based on the headlines, or general context if no headlines)
2. Whether this looks like a fear-driven overreaction (potential buying opportunity) or a sign of a real underlying problem (reason for caution)
3. A single bottom-line sentence summarizing your view

Keep the language simple — write for someone who understands business but not financial jargon.
Do not give explicit buy/sell advice. Aim for 4-6 sentences total."""

    client = get_client()
    message = client.messages.create(
        model=MODEL,
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text.strip()
