"""
Claude AI analysis module.
Sends a fear-dip ticker + context to Claude and returns a structured analysis.
Phase 1 will implement:
  - analyze_ticker(symbol, signal, news) -> str
    Builds a prompt with price signal + recent headlines and asks Claude
    whether the drop looks like a buying opportunity or a warning sign.
"""

import anthropic
from config import cfg

MODEL = "claude-haiku-4-5-20251001"


def get_client() -> anthropic.Anthropic:
    """Return an authenticated Anthropic client."""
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
