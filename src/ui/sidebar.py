import streamlit as st

from src.data.market_data import TIMEFRAMES
from src.ui.theme import THEME_OPTIONS


def render_sidebar(watchlist_symbols: list):
    st.sidebar.markdown(
        "<div class='sidebar-block'><h3>SuperSignal</h3>Institutional crypto terminal for advanced traders.</div>",
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("<div class='sidebar-divider'></div>", unsafe_allow_html=True)

    theme_default = st.session_state.get("theme", THEME_OPTIONS[0])
    theme = st.sidebar.selectbox(
        "Theme",
        THEME_OPTIONS,
        index=THEME_OPTIONS.index(theme_default) if theme_default in THEME_OPTIONS else 0,
        help="Choose the interface theme for the dashboard.",
    )
    st.session_state.theme = theme

    st.sidebar.markdown("<div class='sidebar-divider'></div>", unsafe_allow_html=True)
    st.sidebar.subheader("Market")

    symbol_default = st.query_params.get(
        "symbol",
        st.session_state.get("selected_symbol", watchlist_symbols[0])
    )

    if isinstance(symbol_default, list):
        symbol_default = symbol_default[0]
    if "/" not in symbol_default and symbol_default.endswith("USDT"):
        base = symbol_default.replace("USDT", "")
        symbol_default = f"{base}/USDT"

    symbol = st.sidebar.selectbox(
        "Symbol",
        watchlist_symbols,
        index=watchlist_symbols.index(symbol_default) if symbol_default in watchlist_symbols else 0,
    )

    st.session_state.selected_symbol = symbol
    st.query_params["symbol"] = symbol

    timeframe_default = st.query_params.get(
        "timeframe",
        st.session_state.get("selected_timeframe", list(TIMEFRAMES)[0])
    )

    if isinstance(timeframe_default, list):
        timeframe_default = timeframe_default[0]

    timeframe = st.sidebar.selectbox(
        "Timeframe",
        list(TIMEFRAMES),
        index=list(TIMEFRAMES).index(timeframe_default),
    )

    st.session_state.selected_timeframe = timeframe
    st.query_params["timeframe"] = timeframe
    limit     = st.sidebar.slider("Candle Limit", 100, 1000, 500, 50)

    st.sidebar.subheader("Auto-Refresh")
    refresh_option = st.sidebar.select_slider(
        "Interval", options=["Off", "30s", "1m", "5m"], value="Off"
    )
    ms_map    = {"Off": None, "30s": 30_000, "1m": 60_000, "5m": 300_000}
    refresh_ms = ms_map[refresh_option]

    st.sidebar.markdown("<div class='sidebar-divider'></div>", unsafe_allow_html=True)
    st.sidebar.subheader("Chart Overlays")
    show = {}
    with st.sidebar.expander("Trend", expanded=False):
        show["ema_9"]      = st.checkbox("EMA 9",    True,  key="s_e9")
        show["ema_21"]     = st.checkbox("EMA 21",   True,  key="s_e21")
        show["ema_50"]     = st.checkbox("EMA 50",   True,  key="s_e50")
        show["ema_200"]    = st.checkbox("EMA 200",  True,  key="s_e200")
        show["sma_20"]     = st.checkbox("SMA 20",   False, key="s_s20")
        show["sma_50"]     = st.checkbox("SMA 50",   False, key="s_s50")
        show["sma_200"]    = st.checkbox("SMA 200",  False, key="s_s200")
        show["vwap"]       = st.checkbox("VWAP",     False, key="s_vwap")
        show["supertrend"] = st.checkbox("Supertrend", False, key="s_st")
        show["ichimoku"]   = st.checkbox("Ichimoku", False, key="s_ich")
        show["psar"]       = st.checkbox("Parabolic SAR", False, key="s_psar")
    with st.sidebar.expander("Volatility", expanded=False):
        show["bb"]       = st.checkbox("Bollinger Bands",  True,  key="s_bb")
        show["keltner"]  = st.checkbox("Keltner Channel",  False, key="s_kc")
        show["donchian"] = st.checkbox("Donchian Channel", False, key="s_dc")
    with st.sidebar.expander("Smart Money", expanded=False):
        show["fvg"]      = st.checkbox("Fair Value Gaps",  True, key="s_fvg")
        show["ob"]       = st.checkbox("Order Blocks",     True, key="s_ob")
        show["sr_lines"] = st.checkbox("Support/Resistance", True, key="s_sr")

    st.sidebar.subheader("Risk Management")

    capital_default = st.query_params.get("capital", "100")
    if isinstance(capital_default, list):
        capital_default = capital_default[0]

    capital = st.sidebar.number_input(
        "Paper Capital ($)",
        5.0,
        1_000_000.0,
        value=float(capital_default),
        step=1.0,
        format="%.2f"
    )

    st.query_params["capital"] = str(capital)

    risk_default = st.query_params.get("risk", "moderate")
    if isinstance(risk_default, list):
        risk_default = risk_default[0]

    risk_tolerance = st.sidebar.select_slider(
        "Risk Tolerance",
        ["conservative", "moderate", "aggressive"],
        value=risk_default
    )

    st.query_params["risk"] = risk_tolerance

    sl_default = st.query_params.get("sl", "2.0")
    if isinstance(sl_default, list):
        sl_default = sl_default[0]

    sl_pct = st.sidebar.slider(
        "Stop Loss %",
        0.5,
        10.0,
        value=float(sl_default),
        step=0.5
    )

    st.query_params["sl"] = str(sl_pct)
    stop_loss_pct = sl_pct / 100

    tp_default = st.query_params.get("tp", "4.0")
    if isinstance(tp_default, list):
        tp_default = tp_default[0]

    tp_pct = st.sidebar.slider(
        "Take Profit %",
        1.0,
        20.0,
        value=float(tp_default),
        step=0.5
    )

    st.query_params["tp"] = str(tp_pct)
    take_profit_pct = tp_pct / 100

    rr = take_profit_pct / stop_loss_pct if stop_loss_pct else 2.0

    st.sidebar.markdown(f"**R/R:** 1:{rr:.1f}")

    st.sidebar.subheader("Backtesting")
    bt_pos_size = st.sidebar.slider("Position Size %", 5, 50, 10, 5) / 100

    st.sidebar.markdown("<div class='sidebar-divider'></div>", unsafe_allow_html=True)
    st.sidebar.info("🔒 **Paper Trading Only** — no real funds.")

    return dict(
        symbol=symbol, timeframe=timeframe, limit=limit,
        refresh_ms=refresh_ms, refresh_option=refresh_option,
        auto_refresh=refresh_ms is not None,
        show=show,
        capital=capital, risk_tolerance=risk_tolerance,
        stop_loss_pct=stop_loss_pct, take_profit_pct=take_profit_pct,
        risk_reward=rr, bt_pos_size=bt_pos_size,
        theme=theme,
    )
