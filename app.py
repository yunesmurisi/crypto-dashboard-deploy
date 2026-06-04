# SuperSignal AI Engine
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime
from timezone_fix import setup_timezone, now_local, now_str

setup_timezone()

from streamlit_autorefresh import st_autorefresh

from src.data.market_data import fetch_ohlcv, fetch_tickers_for, SYMBOLS, TIMEFRAMES
from src.data.coingecko import (
    fetch_top20_markets, format_large_number, format_supply, FALLBACK_SYMBOLS,
)
from src.data.fear_greed import fetch_fear_greed_index, get_fg_color, get_fg_emoji
from src.data.orderbook import fetch_order_book
from src.analysis.indicators import add_all_indicators, get_current_indicator_values
from src.analysis.advanced_indicators import (
    add_all_advanced_indicators, get_advanced_indicator_values,
)
from src.analysis.smc import analyze_smc
from src.analysis.mtf import fetch_mtf_analysis, MTF_TIMEFRAMES, MTF_LABELS
from src.analysis.signals import generate_signal, SIGNAL_BUY, SIGNAL_SELL, SIGNAL_HOLD
from src.analysis.support_resistance import find_support_resistance
from src.analysis.backtest import run_backtest
from src.ml import load_ml_predictions
from src.data.news_sentiment import get_news_sentiment
from src.risk.risk_manager import assess_risk
from src.ui.cards import (
    render_section_header,
    render_dashboard_card,
    render_metric_tile,
)
from src.ui.loaders import render_empty_state, render_notice_badge, render_skeleton_loader
from src.ui.sidebar import render_sidebar
from src.ui.theme import render_theme_css, THEME_OPTIONS, THEME_TOKENS
from src.ui.charts import render_advanced_chart, render_fear_greed_gauge
from src.ui.overview import render_overview
from src.ui.technical import render_technical
from src.ui.smart_money import render_smart_money
from src.ui.orderbook import render_orderbook
from src.ui.mtf import render_mtf
from src.ui.signals import render_ai_signals
from src.ui.portfolio import render_portfolio
from src.ui.utils import fmt_price

st.set_page_config(
    page_title="SuperSignal",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(ttl=10, show_spinner=False)
def load_orderbook(symbol: str):
    """Order book - cached 10s with retry, timeout, and fallback."""
    def fetch_once():
        return fetch_order_book(symbol)

    ob = None
    for attempt in range(2):
        try:
            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(fetch_once)
                ob = future.result(timeout=3)
            if ob and isinstance(ob, dict) and "bids" in ob and "asks" in ob:
                return ob
        except Exception:
            ob = None
    return {
        "best_bid": 0.0,
        "best_ask": 0.0,
        "spread": 0.0,
        "spread_pct": 0.0,
        "buy_pct": 50.0,
        "sell_pct": 50.0,
        "imbalance": 0.0,
        "cum_delta": 0.0,
        "bids": [{"price": 0, "size": 0, "cumulative": 0, "value": 0}],
        "asks": [{"price": 0, "size": 0, "cumulative": 0, "value": 0}],
        "source": "synthetic",
    }


@st.cache_data(ttl=15, show_spinner=False)
def load_watchlist():
    """Fetch the watchlist symbols and CoinGecko data for the dashboard."""
    try:
        return fetch_top20_markets()
    except Exception:
        return FALLBACK_SYMBOLS[:], {}


@st.cache_data(ttl=15, show_spinner=False)
def load_tickers_for_watchlist(symbols_key: str):
    """Fetch live ticker quotes for a watchlist represented by a pipe-delimited key."""
    symbols = [s.strip() for s in symbols_key.split("|") if s.strip()]
    if not symbols:
        return {}
    try:
        return fetch_tickers_for(symbols)
    except Exception:
        return {}


@st.cache_data(ttl=15, show_spinner=False)
def load_fear_greed():
    """Fetch the current Fear & Greed index."""
    try:
        return fetch_fear_greed_index()
    except Exception:
        return {"value": 50, "classification": "Neutral"}


@st.cache_data(ttl=15, show_spinner=False)
def load_full_data(symbol: str, timeframe: str, limit: int):
    """Load OHLCV plus primary indicators for a selected symbol."""
    try:
        df = fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        if df is None or df.empty:
            return pd.DataFrame()
        return add_all_indicators(df)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=15, show_spinner=False)
def load_watchlist_data(symbol: str, timeframe: str = "1h", limit: int = 80):
    """Load watchlist scan data for a symbol at a given timeframe."""
    try:
        df = fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        if df is None or df.empty:
            return pd.DataFrame()
        return add_all_indicators(df)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=15, show_spinner=False)
def load_smc(symbol: str, timeframe: str = "1h", limit: int = 250):
    """Load Smart Money Concepts (SMC) analysis data."""
    try:
        df = fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        if df is None or df.empty:
            return _default_smc()
        df = add_all_indicators(df)
        return analyze_smc(df)
    except Exception:
        return _default_smc()


def _default_smc() -> dict:
    return {
        "premium_discount": {
            "current_zone": "N/A",
            "premium_start": 0.0,
            "discount_start": 0.0,
        },
        "bull_fvg": [],
        "bear_fvg": [],
        "bull_ob": [],
        "bear_ob": [],
        "bos_bull": [],
        "bos_bear": [],
        "choch_bull": [],
        "choch_bear": [],
        "current_price": 0.0,
    }


def _rendered_tabs() -> list:
    if "_rendered_tabs" not in st.session_state:
        st.session_state["_rendered_tabs"] = []
    return st.session_state["_rendered_tabs"]


def mark_tab_rendered(name: str):
    tabs = _rendered_tabs()
    if name not in tabs:
        tabs.append(name)


def is_tab_rendered(name: str) -> bool:
    return name in st.session_state.get("_rendered_tabs", [])


def _default_mtf() -> dict:
    def _tf_template():
        return {
            "score": 0,
            "verdict": "N/A",
            "signal": "N/A",
            "color": "#999",
            "details": {"trend": "Unavailable"},
            "indicators": {},
            "momentum": 0,
            "confidence": 0.0,
        }
    results = {tf: _tf_template() for tf in ["1m", "5m", "15m", "1h", "4h"]}
    results["_overall"] = {
        "signal": "N/A",
        "score": 0,
        "alignment": "Neutral",
        "verdict": "N/A",
        "avg_score": 0.0,
        "color": "#999",
        "confidence": 0.0,
        "bullish": 0,
        "bearish": 0,
        "hold": 0,
        "agreement": 0,
        "base_tf": "1h",
    }
    return results

@st.cache_data(ttl=15, show_spinner=False)
def load_mtf_data(symbol: str, base_tf: str = "1h"):
    """Multi-Timeframe analysis - cached 15s with concurrency and safe defaults."""
    tfs = ["1m", "5m", "15m", "1h", "4h"]

    def default_tf(tf: str):
        return {
            "score": 0,
            "verdict": "N/A",
            "signal": "N/A",
            "color": "#999",
            "details": {"trend": "Unavailable"},
            "indicators": {},
            "momentum": 0,
            "confidence": 0.0,
        }

    def normalize_indicator_value(df, col, default=0.0):
        val = df[col].iloc[-1] if col in df.columns else default
        return float(val) if pd.notna(val) else default

    def classify(scores: dict) -> dict:
        score = scores.get("score", 0)
        if score >= 2.0:
            signal = "BUY"
            alignment = "Strong Bullish"
            color = "#1a7f37"
        elif score >= 1.0:
            signal = "BUY"
            alignment = "Bullish"
            color = "#2ecc71"
        elif score <= -2.0:
            signal = "SELL"
            alignment = "Strong Bearish"
            color = "#8b0000"
        elif score <= -1.0:
            signal = "SELL"
            alignment = "Bearish"
            color = "#e74c3c"
        else:
            signal = "HOLD"
            alignment = "Neutral"
            color = "#f59e0b"
        scores["signal"] = signal
        scores["alignment"] = alignment
        scores["color"] = color
        scores["confidence"] = min(max(abs(score) / 2.0, 0.0), 1.0)
        return scores

    def load_tf(tf: str):
        try:
            limit = 150 if tf == "1m" else 250
            df = fetch_ohlcv(symbol, timeframe=tf, limit=limit)
            if df is None or df.empty or len(df) < 2:
                raise ValueError("no data")
            df = add_all_indicators(df)
            last = df.iloc[-1]
            prev = df.iloc[-2]
            ind = {
                "close":       normalize_indicator_value(df, "close"),
                "rsi":         normalize_indicator_value(df, "rsi", 50),
                "macd":        normalize_indicator_value(df, "macd"),
                "macd_signal": normalize_indicator_value(df, "macd_signal"),
                "ema_9":       normalize_indicator_value(df, "ema_9"),
                "ema_21":      normalize_indicator_value(df, "ema_21"),
                "ema_50":      normalize_indicator_value(df, "ema_50"),
                "ema_200":     normalize_indicator_value(df, "ema_200"),
                "bb_pct":      normalize_indicator_value(df, "bb_pct", 0.5),
            }
            score = 0
            details = {}
            rsi = ind["rsi"]
            if rsi < 30:
                score += 2
                details["rsi"] = "Oversold"
            elif rsi < 45:
                score += 1
                details["rsi"] = "Leaning Bull"
            elif rsi > 70:
                score -= 2
                details["rsi"] = "Overbought"
            elif rsi > 55:
                score -= 1
                details["rsi"] = "Leaning Bear"
            else:
                details["rsi"] = "Neutral"
            macd = ind["macd"]
            macd_sig = ind["macd_signal"]
            macd_score = 1 if macd > macd_sig else -1
            score += macd_score
            details["macd"] = "Bullish" if macd_score > 0 else "Bearish"
            if ind["ema_9"] > ind["ema_21"]:
                score += 1
                details["ema_9_21"] = "9/21 Bullish"
            else:
                score -= 1
                details["ema_9_21"] = "9/21 Bearish"
            if ind["ema_50"] > ind["ema_200"]:
                score += 1
                details["ema"] = "Bullish"
            else:
                score -= 1
                details["ema"] = "Bearish"
            trend_score = 1 if last["close"] >= prev["close"] else -1
            score += trend_score
            details["trend"] = "Uptrend" if trend_score > 0 else "Downtrend"
            motion = float((last["close"] - prev["close"]) / prev["close"] * 100) if prev["close"] else 0
            result = {
                "score": score,
                "verdict": "BUY" if score > 0 else "SELL" if score < 0 else "HOLD",
                "details": details,
                "indicators": ind,
                "momentum": round(motion, 2),
                "confidence": min(max(abs(score) / 4.0, 0.0), 1.0),
            }
            return tf, classify(result)
        except Exception:
            return tf, default_tf(tf)

    results = {tf: default_tf(tf) for tf in tfs}
    try:
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = {executor.submit(load_tf, tf): tf for tf in tfs}
            for future in as_completed(futures, timeout=15):
                tf = futures.get(future)
                try:
                    tf, data = future.result()
                except Exception:
                    data = default_tf(tf)
                results[tf] = data
    except Exception:
        return _default_mtf()

    if not results:
        results = {tf: default_tf(tf) for tf in tfs}

    valid_scores = [v["score"] for v in results.values() if isinstance(v, dict)]
    avg_score = float(np.mean(valid_scores)) if valid_scores else 0.0
    overall_signal = "HOLD"
    if avg_score >= 1.0:
        overall_signal = "BUY"
    elif avg_score <= -1.0:
        overall_signal = "SELL"
    overall = {
        "signal": overall_signal,
        "score": min(max((avg_score + 2) / 4.0, 0.0), 1.0),
        "alignment": "Bullish" if avg_score > 0 else "Bearish" if avg_score < 0 else "Neutral",
        "verdict": overall_signal,
        "avg_score": avg_score,
        "color": "#2ecc71" if avg_score > 0 else ("#e74c3c" if avg_score < 0 else "#fbbf24"),
        "confidence": min(max(abs(avg_score) / 2.0, 0.0), 1.0),
        "bullish": sum(1 for v in results.values() if v.get("score", 0) > 0),
        "bearish": sum(1 for v in results.values() if v.get("score", 0) < 0),
        "hold": sum(1 for v in results.values() if v.get("score", 0) == 0),
        "agreement": sum(1 for v in results.values() if v.get("signal") == overall_signal),
        "base_tf": base_tf,
    }
    results["_overall"] = overall
    return results

@st.cache_data(ttl=120, show_spinner=False)
def load_news_sentiment(symbol: str):
    """News sentiment - cached 120s (static-like data)."""
    try:
        return get_news_sentiment(symbol)
    except Exception:
        return {"score": 0.0, "sentiment": "neutral"}

# ── sidebar ───────────────────────────────────────────────────────────────────




# ── Tab 2: Technical Analysis ─────────────────────────────────────────────────










# ── Tab 6: AI Signals ─────────────────────────────────────────────────────────

# ── Tab 7: Backtest ───────────────────────────────────────────────────────────

def render_backtest(df, cfg, symbol):
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        render_empty_state("Backtest requires market data. Select a valid symbol and timeframe.")
        return
    st.markdown(render_section_header("Strategy Backtester", "Simulate trade performance with premium risk controls"), unsafe_allow_html=True)
    bc1, bc2 = st.columns(2)
    with bc1:
        bt_sl  = st.slider("Stop Loss %",   0.5, 10.0, cfg["stop_loss_pct"]*100,  0.5) / 100
        bt_tp  = st.slider("Take Profit %", 1.0, 20.0, cfg["take_profit_pct"]*100, 0.5) / 100
    with bc2:
        bt_cap = st.number_input("Starting Capital ($)", 5.0, 1_000_000.0, float(cfg["capital"]), 1.0, format="%.2f")
        if bt_cap < 5:
            st.error("⚠️ Minimum capital is $5.00")
            bt_cap = 5.0
        bt_pos = st.slider("Position Size %", 5, 50, int(cfg["bt_pos_size"]*100), 5) / 100

    if st.button("▶️ Run Backtest", type="primary"):
        with st.spinner("Preparing full dataset for backtest…"):
            try:
                full_df = load_full_data(symbol, cfg.get("timeframe", "1h"), cfg["limit"])
            except Exception:
                full_df = df
        with st.spinner("Running backtest…"):
            bt_r = run_backtest(full_df, initial_capital=bt_cap,
                                stop_loss_pct=bt_sl, take_profit_pct=bt_tp,
                                position_size_pct=bt_pos)
        st.session_state["bt_result"] = bt_r
        st.success("Done!")

    if "bt_result" not in st.session_state:
        st.info("Configure parameters above and click **Run Backtest**.")
        return

    m = st.session_state["bt_result"]["metrics"]
    if m["total_trades"] == 0:
        st.warning("No trades generated. Try different SL/TP or more candles.")
        return

    st.markdown(
        "<div class='dashboard-grid'>" +
        render_dashboard_card("Total Return", f"${m['total_return']:,.2f}", f"{m['total_return_pct']:+.2f}%") +
        render_dashboard_card("Win Rate", f"{m['win_rate']:.1f}%", f"{m['winning_trades']}W / {m['losing_trades']}L") +
        render_dashboard_card("Sharpe Ratio", f"{m['sharpe_ratio']:.3f}", "Risk-adjusted returns") +
        render_dashboard_card("Max Drawdown", f"{m['max_drawdown']:.2f}%", "Peak-to-trough", "#f97316") +
        render_dashboard_card("Total Trades", str(m['total_trades']), "Market events") +
        render_dashboard_card("Profit Factor", f"{m['profit_factor']:.3f}", "Gross profit / loss") +
        "</div>",
        unsafe_allow_html=True,
    )

    eq = st.session_state["bt_result"]["equity_curve"].reset_index()
    if len(eq):
        fig = go.Figure(go.Scatter(x=eq["timestamp"], y=eq["equity"],
            fill="tozeroy", fillcolor="rgba(38,166,154,0.10)",
            line=dict(color="#26a69a", width=2), name="Portfolio"))
        fig.update_layout(height=260, title="Equity Curve",
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            yaxis=dict(tickprefix="$", gridcolor="rgba(255,255,255,0.04)"),
            xaxis=dict(gridcolor="rgba(255,255,255,0.04)"),
            margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig, width="stretch")

    trades = st.session_state["bt_result"]["trades"]
    if trades:
        td = pd.DataFrame(trades)
        td["pnl_pct"] = (td["pnl_pct"] * 100).round(2)
        td["pnl"]     = td["pnl"].round(2)
        td["entry"]   = td["entry"].round(6)
        td["exit"]    = td["exit"].round(6)
        st.caption("**Recent Trades**")
        st.dataframe(td[["timestamp","entry","exit","pnl","pnl_pct","exit_reason"]].tail(20),
                     width="stretch", hide_index=True)


# ── Tab 8: Portfolio (Paper Trading) ──────────────────────────────────────────

# ── Fear & Greed gauge ────────────────────────────────────────────────────────

# ── main ─────────────────────────────────────────────────────────────────────

def main():
    watchlist_symbols, cg_data = load_watchlist()

    if not watchlist_symbols:
        watchlist_symbols = FALLBACK_SYMBOLS[:10]

    cfg = render_sidebar(watchlist_symbols)
    render_theme_css(cfg["theme"])

    if cfg["auto_refresh"]:
        count = st_autorefresh(interval=cfg["refresh_ms"], key="live_refresh")
    else:
        count = 0

    st.markdown(
        f"<h2 style='margin-bottom:0'>📈 SuperSignal</h2>"
        f"<div style='color:#8b949e;font-size:.85em'>"
        f"Top {len(watchlist_symbols)} coins by MCap · Binance + CoinGecko + Fear&amp;Greed · "
        f"Paper trading only 🔒 · {now_str('%H:%M:%S')} WIB"
        + (f" · Auto-refresh {cfg['refresh_option']} (#{count})" if cfg["auto_refresh"] else "")
        + f"</div>",
        unsafe_allow_html=True,
    )

    symbol    = cfg["symbol"]
    timeframe = cfg["timeframe"]
    symbols_key = "|".join(watchlist_symbols)

    # ── Load core data ──────────────────────────────────────────────────────
    with st.spinner("Loading data…"):
        tickers = load_tickers_for_watchlist(symbols_key)
        fg      = load_fear_greed()
        # For UI responsiveness, load a smaller slice for initial rendering.
        ui_limit = min(cfg["limit"], 250)
        df      = load_full_data(symbol, timeframe, ui_limit)

    if df is None or df.empty:
        st.warning("No market data available for this symbol/timeframe.")
        return
    ind = get_current_indicator_values(df)
    ind["bb_width"] = float(df["bb_width"].iloc[-1]) if "bb_width" in df.columns else 0.0
    adv = get_advanced_indicator_values(df)
    sr  = find_support_resistance(df)

    # ── Watchlist scanner (basic indicators only) ───────────────────────────
    @st.cache_data(ttl=10, show_spinner=False)
    def scan_symbol_cached(sym: str):
        """Cached watchlist scan to avoid duplicate 1h fetches."""
        try:
            dft = load_watchlist_data(sym, "1h", limit=80)
            i = get_current_indicator_values(dft)
            i["bb_width"] = (
                float(dft["bb_width"].iloc[-1])
                if "bb_width" in dft.columns else 0.0
            )
            return (sym, i, generate_signal(i, 0.0))
        except Exception:
            return (sym, {}, {"signal": "HOLD", "confidence": 0.5, "reasons": []})
    
    def scan_symbol(sym):
        return scan_symbol_cached(sym)

    ind_map = {}

    signal_map = {}

    with st.spinner("Quick market scan..."):

        with ThreadPoolExecutor(max_workers=5) as executor:

            results = executor.map(scan_symbol, watchlist_symbols)

        for sym, indicators, signal in results:
            ind_map[sym] = indicators
            signal_map[sym] = signal        


    # ── Heavy sources are loaded lazily per tab to keep the dashboard responsive.
    smc = _default_smc()
    ob = {
        "best_bid": 0.0,
        "best_ask": 0.0,
        "spread": 0.0,
        "spread_pct": 0.0,
        "buy_pct": 50.0,
        "sell_pct": 50.0,
        "imbalance": 0.0,
        "cum_delta": 0.0,
        "bids": [{"price": 0, "size": 0, "cumulative": 0, "value": 0}],
        "asks": [{"price": 0, "size": 0, "cumulative": 0, "value": 0}],
        "source": "synthetic",
    }
    mtf = _default_mtf()

    # ── Tabs ────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
        "📊 Overview",
        "📈 Technical",
        "💰 Smart Money",
        "📖 Order Book",
        "⏰ Multi-TF",
        "🤖 AI Signals",
        "🔬 Backtest",
        "📋 Portfolio",
    ])

    with tab1:
        render_overview(tickers, cg_data, watchlist_symbols, ind_map, signal_map, fg)

    with tab2:
        render_technical(df, ind, adv, symbol, sr, cfg, fg)

    with tab3:
        if "smc" not in st.session_state:
            with st.spinner("Loading Smart Money data…"):
                st.session_state.smc = load_smc(symbol, timeframe, cfg["limit"])
        render_smart_money(df, st.session_state.smc, symbol)

    with tab4:
        if "ob" not in st.session_state:
            with st.spinner("Fetching order book…"):
                st.session_state.ob = load_orderbook(symbol)
        render_orderbook(st.session_state.ob, symbol)

    with tab5:
        if "mtf" not in st.session_state:
            with st.spinner("Loading multi-timeframe analysis…"):
                st.session_state.mtf = load_mtf_data(symbol, timeframe)
        render_mtf(st.session_state.mtf, symbol, cfg["theme"])

    with tab6:
        # PERF: Lazy load AI Signals - only compute when tab opened
        if not is_tab_rendered("ai_signals"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("**🤖 Analyzing...**")
                render_skeleton_loader("60px", 1)
            with col2:
                render_skeleton_loader("240px", 1)
            with col3:
                render_skeleton_loader("80px", 1)
            mark_tab_rendered("ai_signals")
        
        with st.spinner("Loading sentiment…"):
            sentiment = load_news_sentiment(symbol)
        sentiment_score = sentiment.get("score", 0.0)
        fg_val = fg.get("value", 50)
        # Use session-state heavy loaders if available (loaded when user opened those tabs)
        smc_used = st.session_state.get("smc", smc)
        ob_used = st.session_state.get("ob", ob)
        mtf_used = st.session_state.get("mtf", mtf)
        mtf_overall = mtf_used.get("_overall", {}) if mtf_used else {}

        signal_result = generate_signal(
            ind, sentiment_score,
            advanced=adv, smc=smc_used, mtf_overall=mtf_overall,
            orderbook=ob_used, fg_value=fg_val,
        )
        risk = assess_risk(
            cfg["capital"], ind["close"],
            ind.get("atr", ind["close"] * 0.02),
            signal_result["confidence"],
            cfg["risk_tolerance"],
        )
        risk["risk_reward"] = cfg["risk_reward"]
        with st.spinner("Training ML models and generating predictions…"):
            df_serialized = df.reset_index().to_json(date_format="iso", orient="split")
            ml_result = load_ml_predictions(symbol, df_serialized)

        # persist for Portfolio tab
        st.session_state["signal_result"] = signal_result
        st.session_state["ml_result"] = ml_result
        render_ai_signals(ind, adv, smc_used, mtf_used, ob_used, sentiment, fg,
                  signal_result, ml_result, risk, symbol, cfg)

    with tab7:
        # PERF: Lazy load Backtest - expensive computation only when tab opened
        if not is_tab_rendered("backtest"):
            col1, col2 = st.columns([1, 1])
            with col1:
                st.markdown("**🔬 Running Backtest...**")
                render_skeleton_loader("150px", 2)
            with col2:
                render_skeleton_loader("360px", 1)
            mark_tab_rendered("backtest")
        render_backtest(df, cfg, symbol)

    with tab8:
        # PERF: Lazy load Portfolio - only compute when tab opened
        if not is_tab_rendered("portfolio"):
            st.markdown("**📋 Loading Portfolio...**")
            render_skeleton_loader("200px", 2)
            mark_tab_rendered("portfolio")
        
        if "signal_result" in st.session_state:
            signal_result = st.session_state.get("signal_result")
            risk = assess_risk(cfg["capital"], ind["close"],
                               ind.get("atr", ind["close"]*0.02),
                               signal_result["confidence"], cfg["risk_tolerance"])
            risk["risk_reward"] = cfg["risk_reward"]
        else:
            sentiment = load_news_sentiment(symbol)
            sentiment_score = sentiment.get("score", 0.0)
            signal_result = generate_signal(ind, sentiment_score, advanced=adv, smc=st.session_state.get("smc", smc))
            risk = assess_risk(cfg["capital"], ind["close"],
                               ind.get("atr", ind["close"]*0.02),
                               signal_result["confidence"], cfg["risk_tolerance"])
            risk["risk_reward"] = cfg["risk_reward"]
            st.session_state["signal_result"] = signal_result
        render_portfolio(signal_result, ind, risk, symbol, cfg["capital"])

    st.caption(
        f"Binance (CCXT) · CoinGecko · alternative.me (Fear&Greed) · "
        f"{now_str('%Y-%m-%d %H:%M WIB')} · Paper Trading Only"
    )


if __name__ == "__main__":
    main()