import streamlit as st
import plotly.graph_objects as go

from src.ui.cards import render_section_header, render_dashboard_card
from src.ui.loaders import render_notice_badge
from src.ui.theme import THEME_TOKENS
from src.analysis.mtf import MTF_TIMEFRAMES, MTF_LABELS


def render_mtf(mtf: dict, symbol: str, theme_name: str = "Institutional Dark"):
    if not mtf or not isinstance(mtf, dict):
        st.info("⏰ Multi-timeframe data unavailable")
        return

    if "_overall" not in mtf:
        st.info("⏰ Multi-timeframe data unavailable")
        return

    theme = THEME_TOKENS.get(theme_name, THEME_TOKENS["Institutional Dark"])
    st.markdown(render_section_header(
        f"Multi-Timeframe Analysis — {symbol}",
        "Fast institutional regime alignment view"
    ), unsafe_allow_html=True)

    overall = mtf.get("_overall", {
        "verdict": "N/A", "color": theme["muted"], "avg_score": 0,
        "bullish": 0, "bearish": 0, "hold": 0,
        "confidence": 0.0, "agreement": 0,
        "signal": "N/A", "alignment": "Unavailable",
    })
    if overall.get("signal") in {"N/A", "HOLD"} and overall.get("avg_score", 0) == 0:
        render_notice_badge(
            "Multi-timeframe analysis is partially degraded. Showing best available data.",
            kind="warning",
        )
    ov = overall.get("verdict", "N/A")
    ov_c = overall.get("color", theme["muted"])
    avg = overall.get("avg_score", 0)
    conf = int(overall.get("confidence", 0.0) * 100)

    st.markdown(
        "<div class='dashboard-grid'>"
        + render_dashboard_card("MTF Consensus", ov, f"Avg score {avg:+.2f} · {conf}% confidence", ov_c)
        + render_dashboard_card("Bullish Timeframes", str(overall.get("bullish", 0)), "Weighted alignment", theme["success"]) 
        + render_dashboard_card("Bearish Timeframes", str(overall.get("bearish", 0)), "Market pressure", theme["danger"]) 
        + render_dashboard_card("Neutral / Hold", str(overall.get("hold", 0)), "Divergence zones", theme["warning"]) 
        + "</div>",
        unsafe_allow_html=True,
    )

    tfs = [tf for tf in MTF_TIMEFRAMES if tf in mtf]
    if not tfs:
        st.info("No timeframe data available")
        return

    cards_html = ""
    for tf in tfs:
        d = mtf[tf]
        tf_color = d.get("color", theme["muted"])
        momentum = d.get("momentum", 0)
        confidence = int(d.get("confidence", 0.0) * 100)
        trend = d.get("details", {}).get("trend", "Neutral")
        cards_html += (
            "<div class='dashboard-card' style='padding:18px;'>"
            f"<div class='metric-label'>{MTF_LABELS.get(tf, tf)}</div>"
            f"<div style='font-size:1.4rem;font-weight:800;color:{tf_color};margin-bottom:4px'>{d.get('verdict', 'N/A')}</div>"
            f"<div style='font-size:.88rem;color:var(--muted);margin-bottom:12px'>Trend: {trend}</div>"
            f"<div style='display:flex;gap:7px;flex-wrap:wrap'>"
            f"<span class='metric-pill' style='background:rgba(37,99,235,0.12);color:{theme['accent']}'>Momentum {momentum}%</span>"
            f"<span class='metric-pill' style='background:rgba(248,113,113,0.12);color:{theme['danger']}'>Conf {confidence}%</span>"
            f"<span class='metric-pill' style='background:rgba(16,185,129,0.12);color:{theme['success']}'>Signal {d.get('signal','N/A')}</span>"
            f"</div>"
            "</div>"
        )
    st.markdown(f"<div class='dashboard-grid'>{cards_html}</div>", unsafe_allow_html=True)

    st.markdown("#### Alignment Matrix")
    metrics = ["rsi", "macd", "ema_9_21", "ema", "trend"]
    metric_labels = {
        "rsi": "RSI", "macd": "MACD", "ema_9_21": "EMA 9/21",
        "ema": "EMA 50/200", "trend": "Trend",
    }
    heat_data = []
    heat_colors = []
    for tf in tfs:
        row_d = []
        row_c = []
        for m in metrics:
            v = mtf[tf].get("details", {}).get(m, "N/A")
            row_d.append(v)
            if any(label in v for label in ["Bull", "Oversold", "Strong Bull"]):
                row_c.append(theme["heat_bull"])
            elif any(label in v for label in ["Bear", "Overbought", "Strong Bear"]):
                row_c.append(theme["heat_bear"])
            else:
                row_c.append("rgba(128,128,128,0.15)")
        heat_data.append(row_d)
        heat_colors.append(row_c)

    fig = go.Figure(data=go.Table(
        header=dict(
            values=["Timeframe"] + [metric_labels[m] for m in metrics],
            fill_color=theme["panel_bg"],
            font=dict(color=theme["text"], size=12),
            align="center",
        ),
        cells=dict(
            values=[
                [MTF_LABELS.get(tf, tf) for tf in tfs],
                *[[heat_data[i][j] for i in range(len(tfs))] for j in range(len(metrics))],
            ],
            fill_color=[theme["card_bg"]] + [[heat_colors[i][j] for i in range(len(tfs))] for j in range(len(metrics))],
            font=dict(color=theme["text"], size=11),
            align="center",
            height=32,
        ),
    ))
    fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0), paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, width="stretch")
