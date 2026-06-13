"""
Email notifier.
Sends an alert when flagged tickers are found.
Uses Gmail SMTP with an App Password (not your real Gmail password).
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from config import cfg


def send_alert(flagged: list, analyses: dict) -> bool:
    """
    Send an email listing flagged tickers and their Claude analyses.
    flagged  : list of (symbol, signal, recommendation) tuples from run_scan()
    analyses : dict of symbol -> analysis text from run_scan()
    Returns True on success, False on failure.
    """
    if not cfg.EMAIL_SENDER or not cfg.EMAIL_PASSWORD or not cfg.EMAIL_RECIPIENT:
        print("  Email skipped — EMAIL_SENDER/PASSWORD/RECIPIENT not set in .env")
        return False

    date_str = datetime.now().strftime("%Y-%m-%d")
    symbols = [s for s, _, _ in flagged]
    subject = f"Fear-Dip Alert: {', '.join(symbols)} flagged ({date_str})"

    body = _build_body(flagged, analyses, date_str)

    try:
        msg = MIMEMultipart()
        msg["From"] = cfg.EMAIL_SENDER
        msg["To"] = cfg.EMAIL_RECIPIENT
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(cfg.EMAIL_SENDER, cfg.EMAIL_PASSWORD)
            server.send_message(msg)

        print(f"  Email sent to {cfg.EMAIL_RECIPIENT}")
        return True

    except Exception as e:
        print(f"  Email failed: {e}")
        return False


def _build_body(flagged: list, analyses: dict, date_str: str) -> str:
    lines = [
        "Fear-Dip Scanner Alert",
        "=" * 40,
        f"Date: {date_str}",
        f"Scan time: 8:00 AM ET",
        "",
        "FLAGGED TICKERS",
        "-" * 40,
    ]

    for symbol, signal, rec in flagged:
        lines += [
            "",
            f"{symbol}  ({rec['strength'].upper()})",
            f"Return today : {signal['daily_return'] * 100:+.2f}%",
            f"Z-score      : {signal['z_score']:+.2f}",
        ]
        if symbol in analyses:
            lines += ["", "Claude's Analysis:", analyses[symbol]]
        lines.append("")

    lines += [
        "-" * 40,
        "Open your dashboard: http://localhost:8501",
    ]
    return "\n".join(lines)
