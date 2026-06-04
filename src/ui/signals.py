import pandas as pd
import plotly.express as px
import streamlit as st

from src.ui.cards import render_section_header
from src.ui.loaders import render_empty_state
from src.ui.utils import signal_color, sig_badge


def render_ai_signals(ind, adv, smc, mtf, ob, sentiment, fg, signal_result, ml_result,
                      risk, symbol, cfg):
    if not isinstance(signal_result, dict) or not signal_result:
        render_empty_state("AI signal data unavailable.")
        return
    if not isinstance(ind, dict) or not ind:
        render_empty_state("Technical indicator data unavailable.")
        return
    if not isinstance(risk, dict) or not risk:
        render_empty_state("Risk assessment unavailable.")
        return

    st.markdown("### 🤖 AI Signal Engine")

    sig  = signal_result.get("signal", "HOLD")
    conf = signal_result.get("confidence", 0.0)
    sc   = signal_result.get("score", 0.0)
    bull = signal_result.get("bull_signals", 0)
    bear = signal_result.get("bear_signals", 0)
    norm = signal_result.get("normalized_score", 0)
    color = signal_color(sig)

    inst_label = signal_result.get("institutional_bias", "Neutral")
    inst_score = signal_result.get("institutional_bias_score", 0.0)
    market_regime = signal_result.get("market_regime", "N/A")
    trend_strength = float(signal_result.get("trend_strength", 0.0))
    if trend_strength >= 0.9:
        trend_category = "Extreme"
    elif trend_strength >= 0.66:
        trend_category = "Strong"
    elif trend_strength >= 0.33:
        trend_category = "Moderate"
    else:
        trend_category = "Weak"
    risk_level = signal_result.get("risk_level", "N/A")

    css_state = "buy" if sig == "BUY" else ("sell" if sig == "SELL" else "hold")
    dominance_total = bull + bear
    if dominance_total > 0:
        bull_pct = bull / dominance_total * 100
    else:
        bull_pct = ob.get("buy_pct", 50)
    bear_pct = max(0.0, 100 - bull_pct)

    rclass = "risk-low" if risk_level == "Low" else ("risk-medium" if risk_level == "Medium" else "risk-high")

    with st.container():
        left, right = st.columns([1, 2])
        with left:
            st.markdown(
                f"<div class='signal-card {css_state}'><div style='display:flex;align-items:center;justify-content:space-between'>"
                f"<div style='display:flex;flex-direction:column;align-items:flex-start'>"
                f"<div class='signal-badge' style='background:{color}'>{sig}</div>"
                f"<div class='small-muted' style='margin-top:6px'>Confidence</div>"
                f"<div style='font-size:1.6em;font-weight:800;color:{color}'>{conf*100:.1f}%</div>"
                f"<div class='conf-wrap'><div class='conf-bar'><div class='conf-fill' style='width:{conf*100:.1f}%;background:{color}'></div></div></div>"
                f"</div>"
                f"<div style='text-align:right'>"
                f"<div class='small-muted'>Raw</div><div style='font-weight:700'>{sc:+.2f}</div>"
                f"<div class='small-muted' style='margin-top:8px'>Normalized</div><div style='font-weight:700'>{norm:+.3f}</div>"
                f"</div></div>"
                f"<div style='margin-top:8px' class='dom-wrap'><div class='dom-bar'><div class='dom-bull' style='width:{bull_pct:.1f}%;'></div><div class='dom-bear' style='width:{bear_pct:.1f}%;'></div></div></div>"
                f"</div>",
                unsafe_allow_html=True,
            )

        with right:
            st.markdown(
                f"<div class='signal-card'><div class='signal-row'>"
                f"<div style='flex:1'><div class='signal-meta'><b>Institutional:</b> {inst_label} ({inst_score:+.3f})</div></div>"
                f"<div style='flex:1'><div class='signal-meta'><b>Regime:</b> {market_regime}</div></div>"
                f"<div style='flex:1' style='text-align:right'><div class='signal-meta'><b>Risk:</b> <span class='risk-badge {rclass}'>{risk_level}</span></div></div>"
                f"</div>"
                f"<div style='height:8px'></div>"
                f"<div class='signal-row'>"
                f"<div style='flex:1'><div class='signal-item'><b>Trend:</b> {trend_category}</div></div>"
                f"<div style='flex:1'><div class='signal-item'><b>Bull:</b> {bull}</div></div>"
                f"<div style='flex:1'><div class='signal-item'><b>Bear:</b> {bear}</div></div>"
                f"</div></div></div>",
                unsafe_allow_html=True,
            )

    st.divider()
    st.markdown("#### Signal Reasoning (top factors by weight)")
    reasons = signal_result.get("reasons", [])
    for i, r in enumerate(reasons[:12]):
        icon = "🟢" if any(w in r.lower() for w in
                           ["bull","oversold","above","positive","discount","dominant bid","strong buy"]) \
               else "🔴" if any(w in r.lower() for w in
                                ["bear","overbought","below","negative","premium","dominant ask","strong sell"]) \
               else "⚪"
        st.caption(f"{icon} {r}")

    st.divider()
    st.subheader("🤖 ML Predictions")
    if ml_result is None or ml_result.get("error"):
        message = "ML: No predictions available"
        if isinstance(ml_result, dict) and ml_result.get("error"):
            message += f" — {ml_result['error']}"
        st.warning(message)
    else:
        direction = ml_result.get("direction", "?")
        prob      = ml_result.get("combined_probability", 0.5)
        dir_c     = "#26a69a" if direction == "UP" else "#ef5350"
        mc1, mc2, mc3, mc4 = st.columns(4)
        mc1.markdown(
            f"<div class='terminal-card' style='text-align:center'>"
            f"<div class='metric-label'>ML Consensus</div>"
            f"<div style='font-size:1.8em;color:{dir_c};font-weight:700'>"
            f"{('↑' if direction=='UP' else '↓')} {direction}</div></div>",
            unsafe_allow_html=True)
        mc2.metric("Up Probability", f"{prob*100:.1f}%")
        rf  = ml_result.get("rf", {}) or {}
        rfm = rf.get("meta", {}) or {}
        mc3.metric("RF Accuracy", f"{rfm.get('test_accuracy', rfm.get('train_accuracy',0))*100:.1f}%")
        xgb  = ml_result.get("xgb", {}) or {}
        xgbm = xgb.get("meta", {}) or {}
        mc4.metric("XGB Accuracy", f"{xgbm.get('test_accuracy', xgbm.get('train_accuracy',0))*100:.1f}%")

        fi = ml_result.get("feature_importance", {})
        if fi:
            fi_df = pd.DataFrame(list(fi.items()), columns=["Feature","Importance"]).sort_values("Importance")
            fig = px.bar(fi_df.tail(10), x="Importance", y="Feature", orientation="h",
                         title="Top Feature Importances", color="Importance",
                         color_continuous_scale="teal")
            fig.update_layout(height=240, paper_bgcolor="rgba(0,0,0,0)",
                              plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=0,r=0,t=40,b=0))
            st.plotly_chart(fig, width="stretch")
