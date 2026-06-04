import streamlit as st
import pandas as pd
import numpy as np

from src.ui.cards import render_section_header, render_dashboard_card
from src.ui.utils import fmt_price
from src.data.coingecko import format_large_number
from src.data.fear_greed import get_fg_color, get_fg_emoji
from src.analysis.signals import SIGNAL_BUY, SIGNAL_SELL, SIGNAL_HOLD


def render_overview(tickers, cg_data, watchlist_symbols, ind_map, signal_map, fg):
    st.markdown(render_section_header(
        "Market Overview",
        "Premium crypto market pulse with institutional-grade sentiment, movers, and AI signal insights."
    ), unsafe_allow_html=True)

    all_prices = []
    all_changes = []
    total_mcap = 0
    for sym in watchlist_symbols:
        t = tickers.get(sym, {})
        cg = cg_data.get(sym, {})
        price = t.get("last", 0) or cg.get("current_price", 0)
        change = t.get("percentage", 0) or cg.get("price_change_percentage_24h", 0)
        cap = cg.get("market_cap", 0)
        all_prices.append(price)
        all_changes.append(change)
        total_mcap += cap

    avg_change = np.mean(all_changes) if all_changes else 0
    buy_count = sum(1 for sig in signal_map.values() if sig.get("signal") == SIGNAL_BUY)
    sell_count = sum(1 for sig in signal_map.values() if sig.get("signal") == SIGNAL_SELL)
    hold_count = sum(1 for sig in signal_map.values() if sig.get("signal") == SIGNAL_HOLD)
    avg_conf = np.mean([sig.get("confidence", 0.0) for sig in signal_map.values()]) if signal_map else 0.0

    mover_data = []
    for sym in watchlist_symbols:
        t = tickers.get(sym, {})
        cg = cg_data.get(sym, {})
        pct = t.get("percentage", 0) or cg.get("price_change_percentage_24h", 0)
        mover_data.append((sym, pct, t.get("last", 0) or cg.get("current_price", 0)))
    movers = sorted(mover_data, key=lambda x: x[1], reverse=True)
    top_gainers = movers[:3]
    top_losers = movers[-3:][::-1]

    with st.container():
        cols = st.columns(4)
        cols[0].markdown(render_dashboard_card(
            "Total Watchlist Market Cap",
            format_large_number(total_mcap),
            "Aggregate value across tracked crypto assets.",
            accent="#60a5fa"
        ), unsafe_allow_html=True)
        cols[1].markdown(render_dashboard_card(
            "Avg 24h Change",
            f"{avg_change:+.2f}%",
            "Weighted performance across selected coins.",
            accent="#26a69a" if avg_change >= 0 else "#ef5350"
        ), unsafe_allow_html=True)
        cols[2].markdown(render_dashboard_card(
            "AI Market Pulse",
            f"{buy_count} BUY / {sell_count} SELL",
            f"{hold_count} Neutral · {avg_conf*100:.0f}% avg confidence",
            accent="#fbbf24"
        ), unsafe_allow_html=True)
        fg_val = fg.get("value", 50)
        fg_c = get_fg_color(fg_val)
        fg_cl = fg.get("classification", "Neutral")
        cols[3].markdown(render_dashboard_card(
            "Fear & Greed",
            f"{fg_val}",
            f"{get_fg_emoji(fg_cl)} {fg_cl}",
            accent=fg_c
        ), unsafe_allow_html=True)

    st.markdown("<div class='dashboard-grid'>", unsafe_allow_html=True)
    for sym, pct, price in top_gainers:
        color = "#26a69a"
        st.markdown(render_dashboard_card(
            f"{sym} Top Gainer",
            f"{pct:+.2f}%",
            f"{fmt_price(price, sym)}",
            accent=color
        ), unsafe_allow_html=True)
    for sym, pct, price in top_losers:
        color = "#ef5350"
        st.markdown(render_dashboard_card(
            f"{sym} Top Loser",
            f"{pct:+.2f}%",
            f"{fmt_price(price, sym)}",
            accent=color
        ), unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("### 📋 Market Scanner")
    st.caption(f"{len(watchlist_symbols)} coins · sorted by Market Cap · indicators on 200-candle 1h OHLCV")

    rows = []
    for sym in watchlist_symbols:
        t       = tickers.get(sym, {})
        cg      = cg_data.get(sym, {})
        ind     = ind_map.get(sym, {})
        sig_res = signal_map.get(sym, {})

        price = t.get("last", 0) or cg.get("current_price", 0)
        pct   = t.get("percentage", 0) or cg.get("price_change_percentage_24h", 0)
        vol   = t.get("quoteVolume", 0) or cg.get("total_volume", 0)
        mcap  = cg.get("market_cap", 0)
        sig   = sig_res.get("signal", "—")
        conf  = sig_res.get("confidence", 0.0)

        ema9  = ind.get("ema_9", 0)
        ema21 = ind.get("ema_21", 0)
        cross = (
            "🟢 Bull X" if ind.get("ema_bullish_cross")
            else "🔴 Bear X" if ind.get("ema_bearish_cross")
            else ("↑" if ind.get("ema9_above_ema21") else "↓")
        )
        rows.append({
            "Pair":       sym,
            "Name":       cg.get("name", sym.split("/")[0]),
            "Price":      fmt_price(price, sym),
            "24h %":      f"{'▲' if pct>=0 else '▼'} {abs(pct):.2f}%",
            "Market Cap": format_large_number(cg.get("market_cap", 0)),
            "Volume 24h": format_large_number(
                t.get("quoteVolume", 0) or cg.get("total_volume", 0)
            ),
            "RSI":        f"{ind.get('rsi', 0):.1f}" if ind.get("rsi") else "—",
            "MACD":       f"{ind.get('macd', 0):.4f}" if ind.get("macd") is not None else "—",
            "EMA 9":      fmt_price(ema9, sym) if ema9 else "—",
            "EMA 21":     fmt_price(ema21, sym) if ema21 else "—",
            "EMA 50":     fmt_price(ind.get("ema_50", 0), sym) if ind.get("ema_50") else "—",
            "EMA 200":    fmt_price(ind.get("ema_200", 0), sym) if ind.get("ema_200") else "—",
            "Cross":      cross,
            "Signal":     sig,
            "Conf %":     f"{conf*100:.0f}%" if conf else "—",
        })

    df_table = pd.DataFrame(rows)

    def color_sig(val):
        return {
            "BUY":  "color:#26a69a;font-weight:700",
            "SELL": "color:#ef5350;font-weight:700",
            "HOLD": "color:#f39c12",
        }.get(val, "")

    def color_pct(val):
        if isinstance(val, str):
            return "color:#26a69a" if val.startswith("▲") else "color:#ef5350"
        return ""

    styled = df_table.style.map(color_sig, subset=["Signal"]).map(color_pct, subset=["24h %"])
    st.dataframe(styled, width="stretch", hide_index=True)
