import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.ui.cards import render_section_header
from src.ui.utils import fmt_price
from src.ui.loaders import render_empty_state, render_notice_badge


def render_smart_money(df: pd.DataFrame, smc: dict, symbol: str):
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        render_empty_state("Smart Money data unavailable. Check symbol/timeframe and try again.")
        return
    if not smc or not isinstance(smc, dict):
        render_empty_state("Smart Money data unavailable. SMC analysis could not be loaded.")
        return

    st.markdown(render_section_header(
        "Smart Money Concepts",
        "Institutional order flow, FVGs, liquidity zones and SMC insights in a premium dashboard."
    ), unsafe_allow_html=True)

    pd_zone = smc.get("premium_discount", {})
    zone    = pd_zone.get("current_zone", "N/A")
    zone_c  = "#26a69a" if zone == "Discount" else ("#ef5350" if zone == "Premium" else "#f39c12")
    bull_fvg = smc.get("bull_fvg", [])
    bear_fvg = smc.get("bear_fvg", [])
    bull_ob  = smc.get("bull_ob", [])
    bear_ob  = smc.get("bear_ob", [])
    bos_bull = smc.get("bos_bull", [])
    bos_bear = smc.get("bos_bear", [])
    choch_b  = smc.get("choch_bull", [])
    choch_br = smc.get("choch_bear", [])

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Zone",         zone,         delta=None)
    m2.metric("Bullish FVG",  len(bull_fvg), delta=None)
    m3.metric("Bearish FVG",  len(bear_fvg), delta=None)
    m4.metric("Bullish OB",   len(bull_ob),  delta=None)
    m5.metric("Bearish OB",   len(bear_ob),  delta=None)

    st.markdown(
        f"<div class='terminal-card'>"
        f"<b>Price Zone:</b> <span style='color:{zone_c};font-size:1.1em'><b>{zone}</b></span> &nbsp;|&nbsp; "
        f"BOS Bull: <b style='color:#26a69a'>{len(bos_bull)}</b> &nbsp;|&nbsp; "
        f"BOS Bear: <b style='color:#ef5350'>{len(bos_bear)}</b> &nbsp;|&nbsp; "
        f"CHoCH Bull: <b style='color:#26a69a'>{len(choch_b)}</b> &nbsp;|&nbsp; "
        f"CHoCH Bear: <b style='color:#ef5350'>{len(choch_br)}</b>"
        f"</div>",
        unsafe_allow_html=True,
    )

    # SMC Chart
    recent = df.tail(200)
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=recent.index, open=recent["open"], high=recent["high"],
        low=recent["low"], close=recent["close"],
        name="OHLC",
        increasing_line_color="#26a69a", decreasing_line_color="#ef5350",
        increasing_fillcolor="#26a69a", decreasing_fillcolor="#ef5350",
    ))

    for fvg in bull_fvg[-4:]:
        fig.add_shape(type="rect", x0=fvg.get("time", recent.index[0]), x1=recent.index[-1], y0=fvg.get("low", 0), y1=fvg.get("high", 0), fillcolor="rgba(38,166,154,0.08)", line_width=0)
    for fvg in bear_fvg[-4:]:
        fig.add_shape(type="rect", x0=fvg.get("time", recent.index[0]), x1=recent.index[-1], y0=fvg.get("low", 0), y1=fvg.get("high", 0), fillcolor="rgba(239,83,80,0.08)", line_width=0)

    fig.update_layout(height=360, paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, width="stretch")
