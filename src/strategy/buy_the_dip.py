"""
Buy-the-dip strategy.
Takes a signal dict from the engine and returns a recommendation.
Phase 2 will enrich this with fundamentals and Claude analysis.
"""

STRONG_FLAG_THRESHOLD = -3.0  # z-score below this is a "strong" signal


def evaluate(signal: dict) -> dict:
    """
    Given a signal, return a recommendation dict.
    strength: 'strong', 'moderate', or 'none'
    """
    if not signal or not signal.get("flagged"):
        return {"symbol": signal["symbol"], "strength": "none", "reason": "No unusual drop detected."}

    z = signal["z_score"]

    if z < STRONG_FLAG_THRESHOLD:
        strength = "strong"
        reason = f"Drop is {abs(z):.1f} standard deviations below normal — severe fear signal."
    else:
        strength = "moderate"
        reason = f"Drop is {abs(z):.1f} standard deviations below normal — moderate fear signal."

    return {
        "symbol": signal["symbol"],
        "strength": strength,
        "reason": reason,
        "daily_return_pct": round(signal["daily_return"] * 100, 2),
        "z_score": signal["z_score"],
    }
