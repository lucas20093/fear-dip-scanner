"""
Fear-Dip Scanner — Streamlit dashboard (Phase 5).
Run with: venv/bin/streamlit run src/dashboard/app.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from src.storage.database import init_db, get_recent_signals, get_recent_analyses, get_scan_history
from src.scanner import run_scan
from src.universe import UNIVERSE, TICKER_SECTOR, WATCHLIST
from src.data.alpaca import get_price_history

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Fear-Dip Scanner",
    page_icon="📉",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .fear-high   { color: #ff4444; font-weight: bold; }
    .fear-med    { color: #ff8800; font-weight: bold; }
    .fear-low    { color: #44bb44; }
    .metric-card { background: #1e1e2e; border-radius: 8px; padding: 12px 20px; }
    div[data-testid="stMetric"] { background: #1e1e2e; border-radius: 8px; padding: 10px; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def fear_label(score) -> str:
    if score is None:
        return "—"
    if score >= 60:
        return f"🔴 {score:.0f}"
    if score >= 40:
        return f"🟠 {score:.0f}"
    if score >= 20:
        return f"🟡 {score:.0f}"
    return f"🟢 {score:.0f}"


def build_chart(symbol: str, days: int = 365, signal_date: str = None) -> go.Figure:
    """
    Build a three-panel Plotly chart:
      1. Candlestick + Bollinger Bands
      2. RSI with overbought/oversold lines
      3. Volume bars with 20-day average
    """
    df = get_price_history(symbol, days=days)
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No price data available", showarrow=False, font_size=16)
        return fig

    # ── Bollinger Bands ───────────────────────────────────────────────────────
    close = df["close"]
    mid   = close.rolling(20).mean()
    std   = close.rolling(20).std()
    bb_upper = mid + 2 * std
    bb_lower = mid - 2 * std

    # ── RSI ───────────────────────────────────────────────────────────────────
    delta = close.diff()
    gain  = delta.clip(lower=0).rolling(14).mean()
    loss  = (-delta.clip(upper=0)).rolling(14).mean()
    rs    = gain / loss.replace(0, float("nan"))
    rsi   = 100 - (100 / (1 + rs))

    # ── Volume 20-day avg ─────────────────────────────────────────────────────
    vol_avg = df["volume"].rolling(20).mean()

    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.04,
        row_heights=[0.60, 0.20, 0.20],
        subplot_titles=(f"{symbol} Price  +  Bollinger Bands", "RSI (14)", "Volume"),
    )

    # ── Panel 1: Candlestick ──────────────────────────────────────────────────
    fig.add_trace(go.Candlestick(
        x=df.index, open=df["open"], high=df["high"],
        low=df["low"], close=df["close"],
        name="Price", increasing_line_color="#26a69a", decreasing_line_color="#ef5350",
    ), row=1, col=1)

    fig.add_trace(go.Scatter(
        x=df.index, y=bb_upper, name="BB Upper",
        line=dict(color="rgba(100,149,237,0.6)", width=1, dash="dot"), showlegend=True,
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=df.index, y=mid, name="BB Mid",
        line=dict(color="rgba(100,149,237,0.4)", width=1), showlegend=False,
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=df.index, y=bb_lower, name="BB Lower",
        line=dict(color="rgba(100,149,237,0.6)", width=1, dash="dot"),
        fill="tonexty", fillcolor="rgba(100,149,237,0.04)", showlegend=True,
    ), row=1, col=1)

    if signal_date:
        fig.add_vline(x=signal_date, line_color="#ff4444", line_dash="dash",
                      annotation_text="Signal", annotation_position="top left", row=1, col=1)

    # ── Panel 2: RSI ──────────────────────────────────────────────────────────
    fig.add_trace(go.Scatter(
        x=df.index, y=rsi, name="RSI", line=dict(color="#ab47bc", width=1.5),
    ), row=2, col=1)
    fig.add_hline(y=70, line_color="rgba(239,83,80,0.5)",  line_dash="dot", row=2, col=1)
    fig.add_hline(y=30, line_color="rgba(38,166,154,0.5)", line_dash="dot", row=2, col=1)
    fig.add_hrect(y0=0, y1=30, fillcolor="rgba(38,166,154,0.05)", line_width=0, row=2, col=1)
    fig.add_hrect(y0=70, y1=100, fillcolor="rgba(239,83,80,0.05)", line_width=0, row=2, col=1)

    # ── Panel 3: Volume ───────────────────────────────────────────────────────
    colors = ["#ef5350" if c < o else "#26a69a"
              for c, o in zip(df["close"], df["open"])]
    fig.add_trace(go.Bar(
        x=df.index, y=df["volume"], name="Volume", marker_color=colors, opacity=0.7,
    ), row=3, col=1)
    fig.add_trace(go.Scatter(
        x=df.index, y=vol_avg, name="Vol 20MA",
        line=dict(color="rgba(255,255,255,0.5)", width=1),
    ), row=3, col=1)

    # ── Layout ────────────────────────────────────────────────────────────────
    fig.update_layout(
        height=620,
        template="plotly_dark",
        paper_bgcolor="#0e1117",
        plot_bgcolor="#0e1117",
        showlegend=True,
        legend=dict(orientation="h", y=1.02, x=0),
        xaxis_rangeslider_visible=False,
        margin=dict(l=10, r=10, t=40, b=10),
    )
    fig.update_xaxes(
        rangeselector=dict(
            bgcolor="#1e1e2e",
            buttons=[
                dict(count=1,  label="1M", step="month",  stepmode="backward"),
                dict(count=3,  label="3M", step="month",  stepmode="backward"),
                dict(count=6,  label="6M", step="month",  stepmode="backward"),
                dict(count=1,  label="1Y", step="year",   stepmode="backward"),
                dict(step="all", label="All"),
            ],
        ),
        row=1, col=1,
    )
    fig.update_yaxes(title_text="Price ($)", row=1, col=1)
    fig.update_yaxes(title_text="RSI", range=[0, 100], row=2, col=1)
    fig.update_yaxes(title_text="Volume", row=3, col=1)

    return fig


# ── Load data ─────────────────────────────────────────────────────────────────
signals_raw  = get_recent_signals(500)
analyses_raw = get_recent_analyses(50)
scan_history = get_scan_history(10)

latest_scan_id = signals_raw[0]["scan_id"] if signals_raw else None
latest_signals = [s for s in signals_raw if s["scan_id"] == latest_scan_id] if latest_scan_id else []
analyses_map   = {a["symbol"]: a["analysis"] for a in analyses_raw if a["scan_id"] == latest_scan_id} if latest_scan_id else {}


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("📉 Fear-Dip Scanner")
    st.caption(f"Universe: {len(WATCHLIST)} stocks across {len(UNIVERSE)} sectors")
    st.divider()

    st.subheader("🔍 Scan Controls")
    if st.button("Run Full Scan", type="primary", use_container_width=True):
        log_area = st.empty()
        messages = []
        def on_progress(msg):
            messages.append(msg)
            log_area.code("\n".join(messages[-15:]))  # show last 15 lines
        with st.spinner("Scanning universe..."):
            run_scan(progress_callback=on_progress)
        st.success("Scan complete!")
        st.rerun()

    st.divider()
    st.subheader("🧪 Force Analyze")
    st.caption("Run Claude on any ticker regardless of signal.")
    ticker_input = st.text_input("Ticker", placeholder="e.g. NVDA").strip().upper()
    if st.button("Analyze", use_container_width=True) and ticker_input:
        with st.spinner(f"Analyzing {ticker_input}..."):
            run_scan(force_analyze=ticker_input)
        st.success("Done!")
        st.rerun()

    st.divider()
    st.subheader("🗂 Filters")
    sector_options = ["All Sectors"] + list(UNIVERSE.keys())
    selected_sector = st.selectbox("Sector", sector_options)
    flagged_only    = st.toggle("Flagged only", value=False)
    min_fear        = st.slider("Min Fear Score", 0, 100, 0)

    st.divider()
    if scan_history:
        st.caption("Recent scans")
        for s in scan_history[:5]:
            st.caption(f"  #{s['id']}  {s['run_at'][:16].replace('T', ' ')} UTC")


# ── Main area — tabs ──────────────────────────────────────────────────────────
tab_scanner, tab_universe, tab_history = st.tabs(["📡 Scanner", "🌐 Universe", "📜 History"])


# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — SCANNER
# ════════════════════════════════════════════════════════════════════════════
with tab_scanner:
    if not latest_signals:
        st.info("No scan data yet. Click **Run Full Scan** in the sidebar to get started.")
        st.stop()

    # ── Metrics row ───────────────────────────────────────────────────────────
    flagged_list  = [s for s in latest_signals if s["flagged"]]
    n_flagged     = len(flagged_list)
    top_signal    = max(latest_signals, key=lambda s: s.get("fear_score") or 0)
    last_run      = scan_history[0]["run_at"][:16].replace("T", " ") + " UTC" if scan_history else "—"

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Stocks Scanned",  len(latest_signals))
    c2.metric("Flagged",         n_flagged, delta=f"{'⚠️ action needed' if n_flagged else ''}")
    c3.metric("Top Fear Score",  f"{top_signal.get('fear_score', 0):.0f}  ({top_signal['symbol']})")
    c4.metric("Last Scan",       last_run)

    st.divider()

    # ── Build display DataFrame ───────────────────────────────────────────────
    rows = []
    for s in latest_signals:
        sector = TICKER_SECTOR.get(s["symbol"], "—")
        if selected_sector != "All Sectors" and sector != selected_sector:
            continue
        fear = s.get("fear_score") or 0
        if flagged_only and not s["flagged"]:
            continue
        if fear < min_fear:
            continue
        rows.append({
            "Ticker":      s["symbol"],
            "Sector":      sector,
            "Return %":    round(s["daily_return"] * 100, 2),
            "Z-Score":     s["z_score"],
            "RSI":         s.get("rsi"),
            "Vol Ratio":   s.get("vol_ratio"),
            "Fear Score":  fear,
            "Status":      "🚨 Flagged" if s["flagged"] else "✅ Normal",
        })

    df_display = pd.DataFrame(rows).sort_values("Fear Score", ascending=False)

    if df_display.empty:
        st.warning("No stocks match the current filters.")
    else:
        st.subheader("Discovery Table")
        st.caption("Click any row to load its chart below.")

        selection = st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            on_select="rerun",
            selection_mode="single-row",
            column_config={
                "Return %":   st.column_config.NumberColumn(format="%.2f%%"),
                "Z-Score":    st.column_config.NumberColumn(format="%.2f"),
                "RSI":        st.column_config.NumberColumn(format="%.1f"),
                "Vol Ratio":  st.column_config.NumberColumn(format="%.2fx"),
                "Fear Score": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.0f"),
            },
        )

        # ── Stock detail panel ────────────────────────────────────────────────
        selected_symbol = None
        if selection.selection.rows:
            idx = selection.selection.rows[0]
            selected_symbol = df_display.iloc[idx]["Ticker"]
        elif flagged_list:
            selected_symbol = max(flagged_list, key=lambda s: s.get("fear_score") or 0)["symbol"]
        elif rows:
            selected_symbol = df_display.iloc[0]["Ticker"]

        if selected_symbol:
            st.divider()
            sig = next((s for s in latest_signals if s["symbol"] == selected_symbol), None)

            col_title, col_badges = st.columns([3, 2])
            with col_title:
                sector_label = TICKER_SECTOR.get(selected_symbol, "")
                st.subheader(f"{selected_symbol}   `{sector_label}`")
            with col_badges:
                if sig:
                    fear = sig.get("fear_score", 0)
                    rsi  = sig.get("rsi", 50)
                    b1, b2, b3, b4 = st.columns(4)
                    b1.metric("Fear Score", fear_label(fear))
                    b2.metric("RSI", f"{rsi:.1f}" if rsi else "—")
                    b3.metric("Vol Ratio", f"{sig.get('vol_ratio', 1):.2f}x")
                    b4.metric("Return", f"{sig['daily_return']*100:+.2f}%")

            signal_date = sig["date"] if sig else None
            with st.spinner(f"Loading chart for {selected_symbol}..."):
                fig = build_chart(selected_symbol, days=365, signal_date=signal_date)
            st.plotly_chart(fig, use_container_width=True)

            # Claude analysis
            analysis = analyses_map.get(selected_symbol)
            if analysis:
                with st.expander("🤖 Claude's Analysis", expanded=True):
                    st.markdown(analysis)
            elif sig and sig["flagged"]:
                st.info("This ticker was flagged but has no saved analysis. Run **Force Analyze** to generate one.")


# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — UNIVERSE
# ════════════════════════════════════════════════════════════════════════════
with tab_universe:
    st.subheader("Stock Universe")
    st.caption(f"{len(WATCHLIST)} stocks across {len(UNIVERSE)} sectors. Edit `src/universe.py` to add or remove tickers.")

    for sector, tickers in UNIVERSE.items():
        with st.expander(f"**{sector}**  ({len(tickers)} stocks)", expanded=False):
            st.write("  ".join(f"`{t}`" for t in tickers))


# ════════════════════════════════════════════════════════════════════════════
# TAB 3 — HISTORY
# ════════════════════════════════════════════════════════════════════════════
with tab_history:
    st.subheader("Scan History")

    if not scan_history:
        st.info("No scans recorded yet.")
    else:
        for scan in scan_history:
            scan_id   = scan["id"]
            scan_time = scan["run_at"][:16].replace("T", " ") + " UTC"
            scan_sigs = [s for s in signals_raw if s["scan_id"] == scan_id]
            scan_flag = [s for s in scan_sigs if s["flagged"]]
            scan_ana  = [a for a in analyses_raw if a["scan_id"] == scan_id]

            label = f"Scan #{scan_id}  —  {scan_time}  |  {len(scan_sigs)} stocks  |  {len(scan_flag)} flagged"
            with st.expander(label, expanded=(scan_id == latest_scan_id)):
                if scan_flag:
                    for s in sorted(scan_flag, key=lambda x: x.get("fear_score") or 0, reverse=True):
                        sym   = s["symbol"]
                        fear  = s.get("fear_score")
                        ana   = next((a["analysis"] for a in scan_ana if a["symbol"] == sym), None)
                        st.markdown(f"**{sym}**  —  {s['daily_return']*100:+.2f}%  |  "
                                    f"z={s['z_score']:+.2f}  |  Fear: {fear_label(fear)}")
                        if ana:
                            st.markdown(f"> {ana[:300]}{'…' if len(ana) > 300 else ''}")
                        st.divider()
                else:
                    st.caption("No flags in this scan.")
