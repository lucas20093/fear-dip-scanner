"""
Fear-Dip Scanner — Streamlit dashboard.
Run with: venv/bin/streamlit run src/dashboard/app.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pandas as pd
import streamlit as st
from src.storage.database import init_db, get_recent_signals, get_recent_analyses
from src.scanner import run_scan, WATCHLIST

# ── Page config ───────────────────────────────────────────
st.set_page_config(
    page_title="Fear-Dip Scanner",
    page_icon="📉",
    layout="wide",
)

init_db()

# ── Sidebar ───────────────────────────────────────────────
with st.sidebar:
    st.title("📉 Fear-Dip Scanner")
    st.caption(f"Watching {len(WATCHLIST)} large-cap tech stocks")
    st.divider()

    st.subheader("Run a Scan")
    if st.button("🔍 Scan Now", type="primary", use_container_width=True):
        log_area = st.empty()
        messages = []

        def on_progress(msg):
            messages.append(msg)
            log_area.code("\n".join(messages))

        with st.spinner("Scanning..."):
            run_scan(progress_callback=on_progress)

        st.success("Scan complete!")
        st.rerun()

    st.divider()

    st.subheader("Force Analyze")
    st.caption("Test Claude's analysis on any ticker, even on a calm day.")
    ticker_input = st.text_input("Ticker symbol", placeholder="e.g. AAPL").strip().upper()
    if st.button("Analyze", use_container_width=True) and ticker_input:
        with st.spinner(f"Analyzing {ticker_input}..."):
            run_scan(force_analyze=ticker_input)
        st.success(f"{ticker_input} analyzed!")
        st.rerun()

# ── Load data ─────────────────────────────────────────────
signals = get_recent_signals(100)
analyses = get_recent_analyses(20)

# ── Main area ─────────────────────────────────────────────
st.header("Latest Scan Results")

if not signals:
    st.info("No data yet. Click **Scan Now** in the sidebar to run your first scan.")
    st.stop()

# Isolate the most recent scan
latest_scan_id = signals[0]["scan_id"]
latest = [s for s in signals if s["scan_id"] == latest_scan_id]

# Build a lookup of symbol -> analysis for the latest scan
analyses_by_symbol = {
    a["symbol"]: a["analysis"]
    for a in analyses
    if a["scan_id"] == latest_scan_id
}

# ── Metrics row ───────────────────────────────────────────
flagged_count = sum(1 for s in latest if s["flagged"])
col1, col2, col3 = st.columns(3)
col1.metric("Tickers Scanned", len(latest))
col2.metric("Flagged", flagged_count, delta=None)
col3.metric("Scan Date", latest[0]["date"] if latest else "—")

st.divider()

# ── Signal table ──────────────────────────────────────────
df = pd.DataFrame(latest)
df["Return %"] = (df["daily_return"] * 100).round(2)
df["Status"] = df["flagged"].apply(lambda x: "🚨 Flagged" if x else "✅ Normal")
df = df.rename(columns={"symbol": "Ticker", "z_score": "Z-Score", "date": "Date"})
df = df[["Ticker", "Return %", "Z-Score", "Status", "Date"]]
df = df.sort_values("Z-Score")  # worst drops at the top

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Return %": st.column_config.NumberColumn(format="%.2f%%"),
        "Z-Score":  st.column_config.NumberColumn(format="%.2f"),
    },
)

# ── Flagged tickers + Claude analysis ─────────────────────
flagged = [s for s in latest if s["flagged"]]

if flagged:
    st.divider()
    st.header("🚨 Flagged Tickers — AI Analysis")

    for signal in sorted(flagged, key=lambda s: s["z_score"]):
        sym = signal["symbol"]
        ret = signal["daily_return"] * 100
        z   = signal["z_score"]

        with st.expander(f"**{sym}**  —  {ret:+.2f}%  |  z-score: {z:+.2f}", expanded=True):
            analysis = analyses_by_symbol.get(sym)
            if analysis:
                st.markdown(analysis)
            else:
                st.info("No AI analysis saved for this ticker in this scan.")

# ── Recent analyses history ───────────────────────────────
other_analyses = [a for a in analyses if a["scan_id"] != latest_scan_id]
if other_analyses:
    st.divider()
    st.header("Historical Analyses")
    for a in other_analyses[:5]:
        with st.expander(f"{a['symbol']}  —  {a['created_at'][:10]}"):
            st.markdown(a["analysis"])
