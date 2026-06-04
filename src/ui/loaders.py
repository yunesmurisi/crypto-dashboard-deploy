import streamlit as st


def render_notice_badge(message: str, kind: str = "info") -> None:
    colors = {
        "info": ("#2563eb", "rgba(37,99,235,0.08)"),
        "warning": ("#f59e0b", "rgba(251,146,60,0.12)"),
        "error": ("#ef4444", "rgba(239,68,68,0.12)"),
    }
    fg, bg = colors.get(kind, ("#64748b", "rgba(100,116,139,0.1)"))
    st.markdown(
        f"<div style='padding:12px 16px;border-radius:14px;border:1px solid rgba(255,255,255,0.1);"
        f"background:{bg};color:{fg};font-size:0.95rem;margin-bottom:16px;line-height:1.4;'>"
        f"<strong>{message}</strong></div>",
        unsafe_allow_html=True,
    )


def render_empty_state(message: str = "Data unavailable.", icon: str = "⚠️") -> None:
    st.markdown(
        f"<div style='padding:18px 20px;border-radius:18px;border:1px solid rgba(255,255,255,0.08);"
        f"background:rgba(255,255,255,0.05);color:var(--muted);font-size:0.95rem;'>"
        f"{icon} {message}</div>",
        unsafe_allow_html=True,
    )


def render_skeleton_loader(height: str = "200px", count: int = 1):
    """Lightweight placeholder during data load."""
    for _ in range(count):
        st.markdown(
            f"<div style='background:rgba(255,255,255,0.08);height:{height};border-radius:12px;"
            f"margin-bottom:16px;animation:pulse 1.5s infinite' />\n",
            unsafe_allow_html=True
        )
