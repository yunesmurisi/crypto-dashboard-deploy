import pandas as pd
import streamlit as st

from src.risk.risk_manager import calculate_position_size
from src.ui.cards import render_dashboard_card, render_section_header
from src.ui.loaders import render_empty_state
from src.ui.utils import fmt_price, sig_badge
from timezone_fix import now_str


def render_portfolio(signal_result, ind, risk, symbol, capital):
    if not isinstance(signal_result, dict) or not signal_result:
        render_empty_state("Portfolio signal engine unavailable.")
        return
    if not isinstance(ind, dict) or not ind:
        render_empty_state("Pricing data unavailable.")
        return
    if not isinstance(risk, dict) or not risk:
        render_empty_state("Risk sizing unavailable.")
        return

    st.markdown(render_section_header("Paper Trading Portfolio", "Institutional trade log with sizing and risk controls"), unsafe_allow_html=True)
    if "paper_trades" not in st.session_state:
        st.session_state.paper_trades = []

    sig   = signal_result.get("signal", "HOLD")
    close = ind["close"]
    pos   = risk["position_size"]
    ts    = now_str("%Y-%m-%d %H:%M:%S WIB")

    st.markdown(
        "<div class='dashboard-grid'>"
        + render_dashboard_card("Active Signal", sig, f"Price @ {fmt_price(close, symbol)}")
        + render_dashboard_card("Capital", f"${capital:,.2f}", "Paper trading balance")
        + render_dashboard_card("Position Size", f"${pos['position_value']:,.2f}", f"{pos['units']:.6f} units")
        + "</div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Signal:** {sig_badge(sig)} at `{fmt_price(close, symbol)}`", unsafe_allow_html=True)
        st.markdown(f"**Capital:** `${capital:,.2f}`")
        if sig == "BUY":
            if st.button("📥 Log BUY Trade", type="primary"):
                st.session_state.paper_trades.append({
                    "time": ts, "symbol": symbol, "signal": "BUY",
                    "price": close, "size": pos["position_value"],
                    "units": pos["units"], "SL": risk["stop_loss"],
                    "TP": risk["take_profit"], "conf": signal_result["confidence"],
                })
                st.success(f"Logged BUY {pos['units']:.6f} {symbol.split('/')[0]} @ {fmt_price(close, symbol)}")
        elif sig == "SELL":
            if st.button("📤 Log SELL Trade", type="secondary"):
                st.session_state.paper_trades.append({
                    "time": ts, "symbol": symbol, "signal": "SELL",
                    "price": close, "size": pos["position_value"],
                    "units": pos["units"], "SL": risk["stop_loss"],
                    "TP": risk["take_profit"], "conf": signal_result["confidence"],
                })
        else:
            st.info("Signal is HOLD — no action.")
    with col2:
        if st.session_state.paper_trades:
            if st.button("🗑️ Clear Log"):
                st.session_state.paper_trades = []
                st.rerun()

    if st.session_state.paper_trades:
        st.dataframe(pd.DataFrame(st.session_state.paper_trades), width="stretch", hide_index=True)

    st.divider()
    st.subheader("Position Sizing Calculator")
    r1, r2 = st.columns(2)
    with r1:
        custom_cap   = st.number_input("Capital ($)", 5.0, 1_000_000.0, float(capital), 1.0, format="%.2f", key="rc")
        if custom_cap < 5:
            st.error("⚠️ Minimum capital is $5.00")
            custom_cap = 5.0
        custom_entry = st.number_input("Entry Price", 0.000001, 1_000_000.0, float(close), key="re",
                                       format="%.6f")
        custom_sl    = st.number_input("Stop Loss", 0.000001, 1_000_000.0, float(risk["stop_loss"]),
                                       key="rsl", format="%.6f")
    with r2:
        custom_tp    = st.number_input("Take Profit", 0.000001, 1_000_000.0, float(risk["take_profit"]),
                                       key="rtp", format="%.6f")
        custom_risk  = st.slider("Risk per Trade %", 0.1, 5.0, 1.0, 0.1, key="rrp") / 100
        custom_maxp  = st.slider("Max Position %",   5,   50,  25,  5,   key="rmp") / 100

    sz     = calculate_position_size(custom_cap, custom_entry, custom_sl, custom_risk, custom_maxp)
    rr_c   = abs(custom_tp - custom_entry) / abs(custom_entry - custom_sl) if abs(custom_entry - custom_sl) > 0 else 0
    q1, q2, q3, q4 = st.columns(4)
    q1.metric("Units",          f"{sz['units']:.6f}")
    q2.metric("Position Value", f"${sz['position_value']:.2f}")
    q3.metric("Risk Amount",    f"${sz['risk_amount']:.2f}")
    q4.metric("Risk/Reward",    f"1:{rr_c:.2f}")
