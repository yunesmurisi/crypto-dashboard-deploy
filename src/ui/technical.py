import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.ui.cards import render_section_header, render_dashboard_card
from src.ui.charts import render_advanced_chart, render_fear_greed_gauge
from src.ui.utils import fmt_price
from src.data.coingecko import format_large_number
from src.ui.loaders import render_empty_state


def render_technical(df, ind, adv, symbol, sr, cfg, fg):
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        render_empty_state("Technical analysis data unavailable. Try a different timeframe.")
        return
    if not ind or not isinstance(ind, dict):
        render_empty_state("Technical indicators unavailable.")
        return
    st.markdown(render_section_header(
        "Technical Dashboard",
        "Compact professional indicators, chart overlays, and support/resistance insights."
    ), unsafe_allow_html=True)
    bullish_cross = ind.get("ema_bullish_cross", False)
    bearish_cross = ind.get("ema_bearish_cross", False)
    if bullish_cross:
        st.success("🟢 **EMA 9 × EMA 21 Bullish Crossover** on latest candle")
    elif bearish_cross:
        st.error("🔴 **EMA 9 × EMA 21 Bearish Crossover** on latest candle")

    close = ind["close"]

    def ind_card(label, val_str, sub="", color="#ccc"):
        return (
            f"<div class='dashboard-card' style='text-align:center'>"
            f"<div class='metric-label'>{label}</div>"
            f"<div class='metric-val' style='color:{color};font-size:1.35em'>{val_str}</div>"
            f"<div style='font-size:.78em;color:#8b949e;margin-top:5px'>{sub}</div>"
            f"</div>"
        )

    rsi = ind.get("rsi", 0)
    rsi_c = "#ef5350" if rsi > 70 else ("#26a69a" if rsi < 30 else "#f1c40f")
    macd  = ind.get("macd", 0)
    macd_sig = ind.get("macd_signal", 0)
    macd_c   = "#26a69a" if macd > macd_sig else "#ef5350"

    cols = st.columns(6)
    cols[0].markdown(ind_card("RSI (14)", f"{rsi:.1f}",
        "Overbought" if rsi>70 else "Oversold" if rsi<30 else "Neutral", rsi_c),
        unsafe_allow_html=True)
    cols[1].markdown(ind_card("MACD", f"{macd:.4f}", f"Sig {macd_sig:.4f}", macd_c),
        unsafe_allow_html=True)
    stk  = adv.get("stochrsi_k", 50)
    std  = adv.get("stochrsi_d", 50)
    stk_c = "#ef5350" if stk > 80 else ("#26a69a" if stk < 20 else "#f39c12")
    cols[2].markdown(ind_card("Stoch RSI K", f"{stk:.1f}", f"D {std:.1f}", stk_c),
        unsafe_allow_html=True)
    cci = adv.get("cci", 0)
    cci_c = "#ef5350" if cci > 100 else ("#26a69a" if cci < -100 else "#f39c12")
    cols[3].markdown(ind_card("CCI (20)", f"{cci:.1f}",
        "Overbought" if cci>100 else "Oversold" if cci<-100 else "Neutral", cci_c),
        unsafe_allow_html=True)
    adx = adv.get("adx", 25)
    adx_c = "#26a69a" if adx > 30 else "#8b949e"
    cols[4].markdown(ind_card("ADX (14)", f"{adx:.1f}",
        "Strong" if adx>30 else "Weak", adx_c), unsafe_allow_html=True)
    roc = adv.get("roc", 0)
    roc_c = "#26a69a" if roc > 0 else "#ef5350"
    cols[5].markdown(ind_card("ROC (12)", f"{roc:.2f}%", "", roc_c), unsafe_allow_html=True)

    cols2 = st.columns(6)
    ema9  = ind.get("ema_9", close)
    ema21 = ind.get("ema_21", close)
    ema50 = ind.get("ema_50", close)
    ema200 = ind.get("ema_200", close)
    cols2[0].markdown(ind_card("EMA 9",   fmt_price(ema9, symbol),
        "🟢 Bull" if ema9>ema21 else "🔴 Bear", "#26a69a" if ema9>ema21 else "#ef5350"),
        unsafe_allow_html=True)
    cols2[1].markdown(ind_card("EMA 21",  fmt_price(ema21, symbol),
        f"Gap {abs(ema9-ema21)/ema21*100:.2f}%" if ema21 else "",
        "#26a69a" if ema9>ema21 else "#ef5350"), unsafe_allow_html=True)
    cols2[2].markdown(ind_card("EMA 50",  fmt_price(ema50, symbol),
        "↑ Bullish" if close>ema50 else "↓ Bearish", "#26a69a" if close>ema50 else "#ef5350"),
        unsafe_allow_html=True)
    cols2[3].markdown(ind_card("EMA 200", fmt_price(ema200, symbol),
        "Above" if close>ema200 else "Below", "#26a69a" if close>ema200 else "#ef5350"),
        unsafe_allow_html=True)
    vwap = adv.get("vwap", close)
    cols2[4].markdown(ind_card("VWAP", fmt_price(vwap, symbol),
        "Above" if close>vwap else "Below", "#26a69a" if close>vwap else "#ef5350"),
        unsafe_allow_html=True)
    sma20 = adv.get("sma_20", close)
    cols2[5].markdown(ind_card("SMA 20", fmt_price(sma20, symbol),
        "Above" if close>sma20 else "Below", "#26a69a" if close>sma20 else "#ef5350"),
        unsafe_allow_html=True)

    cols3 = st.columns(6)
    mfi = adv.get("mfi", 50)
    mfi_c = "#ef5350" if mfi > 80 else ("#26a69a" if mfi < 20 else "#f39c12")
    cols3[0].markdown(ind_card("MFI (14)", f"{mfi:.1f}",
        "Overbought" if mfi>80 else "Oversold" if mfi<20 else "Neutral", mfi_c),
        unsafe_allow_html=True)
    cmf = adv.get("cmf", 0)
    cmf_c = "#26a69a" if cmf > 0.05 else ("#ef5350" if cmf < -0.05 else "#f39c12")
    cols3[1].markdown(ind_card("CMF (20)", f"{cmf:.3f}",
        "Inflow" if cmf>0 else "Outflow", cmf_c), unsafe_allow_html=True)
    obv = adv.get("obv", 0)
    cols3[2].markdown(ind_card("OBV", format_large_number(abs(obv)).replace("$",""),
        "↑" if obv>0 else "↓", "#26a69a" if obv>0 else "#ef5350"), unsafe_allow_html=True)
    bb_pct = ind.get("bb_pct", 0.5) * 100
    bb_c   = "#ef5350" if bb_pct > 80 else ("#26a69a" if bb_pct < 20 else "#f39c12")
    cols3[3].markdown(ind_card("BB %B",   f"{bb_pct:.1f}%", "", bb_c), unsafe_allow_html=True)
    st_dir = adv.get("supertrend_dir", 0)
    st_c   = "#26a69a" if st_dir == 1 else ("#ef5350" if st_dir == -1 else "#8b949e")
    st_lbl = "Bullish" if st_dir == 1 else ("Bearish" if st_dir == -1 else "N/A")
    cols3[4].markdown(ind_card("Supertrend", st_lbl, "", st_c), unsafe_allow_html=True)
    psar_bull = adv.get("psar_bull", True)
    cols3[5].markdown(ind_card("Parabolic SAR", "Bullish" if psar_bull else "Bearish", "", "#26a69a" if psar_bull else "#ef5350"), unsafe_allow_html=True)

    st.divider()

    # Chart
    chart_col, fg_col = st.columns([3, 1])
    with chart_col:
        st.markdown(f"### 📊 {symbol} Chart")
        render_advanced_chart(df, symbol, sr, cfg.get("show", True), adv)
    with fg_col:
        st.markdown("#### 😨 Fear & Greed")
        render_fear_greed_gauge(fg)

    st.divider()

    # Support/Resistance
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### 📏 Support / Resistance")
        nr = sr.get("nearest_resistance", 0)
        ns = sr.get("nearest_support", 0)
        st.markdown(f"🔴 **Resistance:** {fmt_price(nr, symbol)} (+{sr.get('resistance_pct',0):.2f}%)")
        st.markdown(f"🟢 **Support:** {fmt_price(ns, symbol)} (-{sr.get('support_pct',0):.2f}%)")
        for name, key in [("R2","pivot_r2"),("R1","pivot_r1"),("PP","pivot"),("S1","pivot_s1"),("S2","pivot_s2")]:
            val = sr.get(key, 0)
            c = "#ef5350" if "R" in name else ("#f1c40f" if "PP" in name else "#26a69a")
            st.markdown(f"<span style='color:{c}'><b>{name}</b>: {fmt_price(val, symbol)}</span>", unsafe_allow_html=True)
    with c2:
        st.markdown("#### 📊 Ichimoku Cloud")
        ich_a = adv.get("ich_senkou_a", 0)
        ich_b = adv.get("ich_senkou_b", 0)
        ten   = adv.get("ich_tenkan", 0)
        kij   = adv.get("ich_kijun", 0)
        cloud_top    = max(ich_a, ich_b)
        cloud_bottom = min(ich_a, ich_b)
        cloud_color  = "#26a69a" if ich_a > ich_b else "#ef5350"
        cloud_label  = "Bullish Cloud" if ich_a > ich_b else "Bearish Cloud"
        st.markdown(f"**Tenkan-sen (9):** {fmt_price(ten, symbol)}")
        st.markdown(f"**Kijun-sen (26):** {fmt_price(kij, symbol)}")
        st.markdown(f"**Senkou A:** {fmt_price(ich_a, symbol)}")
        st.markdown(f"**Senkou B:** {fmt_price(ich_b, symbol)}")
        st.markdown(f"<span style='color:{cloud_color}'><b>Cloud:</b> {cloud_label} ({fmt_price(cloud_bottom, symbol)} – {fmt_price(cloud_top, symbol)})</span>", unsafe_allow_html=True)
        pos = ("Above cloud 🚀" if close > cloud_top else "Below cloud 📉" if close < cloud_bottom else "Inside cloud ⚠️")
        st.markdown(f"**Price position:** {pos}")
