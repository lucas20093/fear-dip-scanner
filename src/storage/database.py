"""
SQLite storage layer.
Tables:
  - scans    : one row per scanner run
  - signals  : one row per ticker per scan (includes quant indicators)
  - analyses : Claude's AI analysis for flagged tickers
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "fear_dip.db")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables if they don't already exist. Safe to call repeatedly."""
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                run_at  TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS signals (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id      INTEGER NOT NULL,
                symbol       TEXT NOT NULL,
                date         TEXT NOT NULL,
                daily_return REAL NOT NULL,
                z_score      REAL NOT NULL,
                rsi          REAL,
                pct_b        REAL,
                vol_ratio    REAL,
                fear_score   REAL,
                flagged      INTEGER NOT NULL,
                FOREIGN KEY (scan_id) REFERENCES scans(id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id    INTEGER NOT NULL,
                symbol     TEXT NOT NULL,
                created_at TEXT NOT NULL,
                analysis   TEXT NOT NULL,
                FOREIGN KEY (scan_id) REFERENCES scans(id)
            )
        """)
        # Add new quant columns to existing DBs that predate Phase 5
        for col, typ in [("rsi","REAL"), ("pct_b","REAL"), ("vol_ratio","REAL"), ("fear_score","REAL")]:
            try:
                conn.execute(f"ALTER TABLE signals ADD COLUMN {col} {typ}")
            except Exception:
                pass  # column already exists


def create_scan() -> int:
    with _connect() as conn:
        cursor = conn.execute(
            "INSERT INTO scans (run_at) VALUES (?)",
            (datetime.utcnow().isoformat(),),
        )
        return cursor.lastrowid


def save_signal(scan_id: int, signal: dict) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO signals
              (scan_id, symbol, date, daily_return, z_score, rsi, pct_b, vol_ratio, fear_score, flagged)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                scan_id,
                signal["symbol"],
                signal["date"],
                signal["daily_return"],
                signal["z_score"],
                signal.get("rsi"),
                signal.get("pct_b"),
                signal.get("vol_ratio"),
                signal.get("fear_score"),
                1 if signal["flagged"] else 0,
            ),
        )


def get_recent_signals(n: int = 200) -> list:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM signals ORDER BY id DESC LIMIT ?", (n,)
        ).fetchall()
        return [dict(row) for row in rows]


def save_analysis(scan_id: int, symbol: str, analysis: str) -> None:
    with _connect() as conn:
        conn.execute(
            "INSERT INTO analyses (scan_id, symbol, created_at, analysis) VALUES (?, ?, ?, ?)",
            (scan_id, symbol, datetime.utcnow().isoformat(), analysis),
        )


def get_recent_analyses(n: int = 20) -> list:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM analyses ORDER BY id DESC LIMIT ?", (n,)
        ).fetchall()
        return [dict(row) for row in rows]


def get_scan_history(limit: int = 10) -> list:
    """Return the most recent scan records."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM scans ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]
