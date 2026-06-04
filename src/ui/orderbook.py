import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.ui.cards import render_section_header, render_dashboard_card, render_metric_tile
from src.ui.loaders import render_empty_state, render_notice_badge
from src.ui.utils import fmt_price


def render_orderbook(ob: dict, symbol: str):
    if not ob or not isinstance(ob, dict):
        render_empty_state("Orderbook data unavailable")
        return

    st.markdown(render_section_header("Order Book", "Live bid/ask depth and liquidity"), unsafe_allow_html=True)

    spread_note = f"Spread {fmt_price(ob.get('spread', 0), symbol)}"
    buy_pct = f"{ob.get('buy_pct', 0):.1f}%"
    sell_pct = f"{ob.get('sell_pct', 0):.1f}%"
    imbalance = f"{ob.get('imbalance', 0):.2f}"
    imb_label = "Buy-heavy" if ob.get('imbalance', 0) > 0 else "Sell-heavy"
    imb_badge = "buy" if ob.get('imbalance', 0) > 0 else "sell"

    st.markdown(
        "<div class='dashboard-grid'>"
        + render_dashboard_card('Best Bid', fmt_price(ob.get('best_bid', 0), symbol), 'Near-term support', '#26a69a')
        + render_dashboard_card('Best Ask', fmt_price(ob.get('best_ask', 0), symbol), 'Immediate resistance', '#ef5350')
        + render_dashboard_card('Spread', fmt_price(ob.get('spread', 0), symbol), spread_note, '#6b7280')
        + "</div>", unsafe_allow_html=True,
    )

    # Bid / Ask tables
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div class='table-card'><h5 style='margin:0 0 12px;color:#e2e8f0'>🟢 Top Bids</h5></div>", unsafe_allow_html=True)
        bids_df = pd.DataFrame(ob.get("bids", [])).rename(columns={"price":"Price","size":"Size","cumulative":"Cumulative","value":"Value ($)"})
        if not bids_df.empty:
            bids_df["Price"] = bids_df["Price"].apply(lambda x: fmt_price(x, symbol))
            bids_df["Size"] = bids_df["Size"].round(4)
            bids_df["Cumulative"] = bids_df["Cumulative"].round(4)
            bids_df["Value ($)"] = bids_df["Value ($)"].apply(lambda x: f"${x:,.1f}")
            st.dataframe(bids_df[["Price","Size","Cumulative","Value ($)"],], width="stretch", hide_index=True)
        else:
            st.info("No bid rows")

    with col2:
        st.markdown("<div class='table-card'><h5 style='margin:0 0 12px;color:#e2e8f0'>🔴 Top Asks</h5></div>", unsafe_allow_html=True)
        asks_df = pd.DataFrame(ob.get("asks", [])).rename(columns={"price":"Price","size":"Size","cumulative":"Cumulative","value":"Value ($)"})
        if not asks_df.empty:
            asks_df["Price"] = asks_df["Price"].apply(lambda x: fmt_price(x, symbol))
            asks_df["Size"] = asks_df["Size"].round(4)
            asks_df["Cumulative"] = asks_df["Cumulative"].round(4)
            asks_df["Value ($)"] = asks_df["Value ($)"].apply(lambda x: f"${x:,.1f}")
            st.dataframe(asks_df[["Price","Size","Cumulative","Value ($)"],], width="stretch", hide_index=True)
        else:
            st.info("No ask rows")

    # Depth chart
    st.markdown("##### 📊 Depth Heatmap")
    bids_list = ob.get("bids", [])
    asks_list = ob.get("asks", [])
    bid_prices = [b.get("price", 0) for b in bids_list]
    ask_prices = [a.get("price", 0) for a in asks_list]
    bid_cum = [b.get("cumulative", 0) for b in bids_list]
    ask_cum = [a.get("cumulative", 0) for a in asks_list]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=bid_prices, y=bid_cum, name="Bid Depth", fill="tozeroy", fillcolor="rgba(38,166,154,0.3)", line=dict(color="#26a69a", width=2)))
    fig.add_trace(go.Scatter(x=ask_prices, y=ask_cum, name="Ask Depth", fill="tozeroy", fillcolor="rgba(239,83,80,0.3)", line=dict(color="#ef5350", width=2)))
    fig.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=0, t=20, b=0), xaxis_title="Price", yaxis_title="Cumulative Volume")
    st.plotly_chart(fig, width="stretch")

    # Buy/Sell pressure
    st.markdown("##### ⚖️ Buy / Sell Pressure")
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(x=["Buy Pressure"], y=[ob.get("buy_pct", 0)], marker_color="#26a69a"))
    fig2.add_trace(go.Bar(x=["Sell Pressure"], y=[ob.get("sell_pct", 0)], marker_color="#ef5350"))
    fig2.update_layout(height=180, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=0,r=0,t=10,b=0), showlegend=False, yaxis=dict(range=[0,100], ticksuffix="%"))
    st.plotly_chart(fig2, width="stretch")

    st.metric("Cumulative Delta", f"{ob.get('cum_delta', 0):+,.4f}", "Net buying" if ob.get('cum_delta', 0) > 0 else "Net selling")
