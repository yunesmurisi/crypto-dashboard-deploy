import streamlit as st

THEME_OPTIONS = ["Institutional Dark", "Premium Light"]
THEME_TOKENS = {
    "Institutional Dark": {
        "app_bg": "#05101d",
        "panel_bg": "rgba(9,17,31,0.94)",
        "card_bg": "rgba(10,18,30,0.96)",
        "card_border": "rgba(97,156,255,0.16)",
        "text": "#e2e8f0",
        "muted": "#94a3b8",
        "accent": "#60a5fa",
        "accent_alt": "#26c6da",
        "success": "#26a69a",
        "danger": "#ef5350",
        "warning": "#fbbf24",
        "shadow": "0 24px 60px rgba(10,18,35,0.28)",
        "sidebar": "rgba(8,12,18,0.98)",
        "tab_bg": "rgba(15,23,42,0.95)",
        "tab_active": "rgba(34,70,124,0.95)",
        "tab_border": "rgba(97,156,255,0.18)",
        "heat_bull": "rgba(38,166,154,0.28)",
        "heat_bear": "rgba(239,83,80,0.28)",
    },
    "Premium Light": {
        "app_bg": "#eff5fb",
        "panel_bg": "#f5f8ff",
        "card_bg": "rgba(255,255,255,0.98)",
        "card_border": "rgba(37,99,235,0.15)",
        "text": "#102a43",
        "muted": "#64748b",
        "accent": "#2563eb",
        "accent_alt": "#1d4ed8",
        "success": "#047857",
        "danger": "#b91c1c",
        "warning": "#c2410b",
        "shadow": "0 22px 52px rgba(15,23,42,0.08)",
        "sidebar": "#eef4fb",
        "tab_bg": "#e7f0ff",
        "tab_active": "#ffffff",
        "tab_border": "rgba(37,99,235,0.18)",
        "heat_bull": "rgba(34,197,94,0.18)",
        "heat_bear": "rgba(248,113,113,0.18)",
    },
}


def get_theme_css(theme_name: str) -> str:
    t = THEME_TOKENS.get(theme_name, THEME_TOKENS["Institutional Dark"])
    return f"""
    <style>
    :root {{
      --app-bg: {t['app_bg']};
      --panel-bg: {t['panel_bg']};
      --card-bg: {t['card_bg']};
      --card-border: {t['card_border']};
      --text: {t['text']};
      --muted: {t['muted']};
      --accent: {t['accent']};
      --accent-alt: {t['accent_alt']};
      --success: {t['success']};
      --danger: {t['danger']};
      --warning: {t['warning']};
      --shadow: {t['shadow']};
      --sidebar: {t['sidebar']};
      --tab-bg: {t['tab_bg']};
      --tab-active: {t['tab_active']};
      --tab-border: {t['tab_border']};
      --heat-bull: {t['heat_bull']};
      --heat-bear: {t['heat_bear']};
    }}
    body, .stApp, .block-container, .main {{ background: var(--app-bg) !important; color: var(--text) !important; }}
    section[data-testid="stSidebar"], .sidebar .css-1lcbmhc, .stSidebar {{ background: var(--sidebar) !important; border-right: 1px solid var(--card-border); }}
    .sidebar-block {{ background: var(--panel-bg); border-color: var(--card-border); color: var(--text); padding: 18px 20px; border-radius: 18px; box-shadow: var(--shadow); }}
    .sidebar-block h3 {{ color: var(--text); margin-bottom: 10px; }}
    .sidebar-block p {{ color: var(--muted); margin-bottom: 0; }}
    .stSidebar .element-container {{ background: transparent !important; }}
    .stSidebar .stSelectbox > div > div, .stSidebar .stSlider > div, .stSidebar .stNumberInput > div, .stSidebar .stCheckbox > div, .stSidebar .stRadio > div {{ border-radius: 16px !important; }}
    .dashboard-card, .dashboard-tile, .table-card, .terminal-card, .signal-card {{ background: var(--card-bg); border-color: var(--card-border); box-shadow: var(--shadow); color: var(--text); border-radius: 20px; padding: 18px 20px; }}
    .dashboard-card:hover, .signal-card:hover {{ transform: translateY(-3px); }}
    .dashboard-card {{ border: 1px solid var(--card-border); }}
    .dashboard-tile {{ border: 1px solid var(--card-border); }}
    .table-card {{ border: 1px solid var(--card-border); }}
    .terminal-card {{ border: 1px solid var(--card-border); }}
    .metric-pill {{ color: var(--text); padding: 7px 14px; font-size: 0.78rem; }}
    .metric-pill.buy {{ background: rgba(38,166,154,0.14); color: var(--success); }}
    .metric-pill.sell {{ background: rgba(239,83,80,0.14); color: var(--danger); }}
    .metric-pill.hold {{ background: rgba(251,191,36,0.16); color: var(--warning); }}
    .signal-card.buy {{ box-shadow: 0 20px 52px rgba(38,166,154,0.16); }}
    .signal-card.sell {{ box-shadow: 0 20px 52px rgba(239,83,80,0.16); }}
    .signal-card.hold {{ box-shadow: 0 20px 52px rgba(251,191,36,0.14); }}
    .signal-badge {{ background: var(--accent); color: #fff; }}
    .small-muted {{ color: var(--muted); }}
    .conf-wrap, .dom-wrap {{ background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.12); border-radius: 12px; }}
    .conf-bar {{ background: rgba(255,255,255,0.12); }}
    .dom-bar {{ background: rgba(255,255,255,0.12); }}
    .risk-badge {{ color: var(--text); }}
    .risk-low {{ background: linear-gradient(90deg, var(--success), #a5f3c9); }}
    .risk-medium {{ background: linear-gradient(90deg, var(--warning), #fde68a); }}
    .risk-high {{ background: linear-gradient(90deg, var(--danger), #fca5a5); }}
    .section-title {{ color: var(--text); font-size: 1.45rem; letter-spacing: -0.02em; margin-bottom: 0.35rem; }}
    .section-subtitle {{ color: var(--muted); margin-bottom: 1.15rem; font-size: 0.95rem; }}
    .stTabs [role="tab"] {{ display: inline-flex !important; align-items: center; justify-content: center; gap: 0.45rem; min-height: 52px; padding: 0.9rem 1rem; margin-right: 8px; border-radius: 14px 14px 0 0; border: 1px solid var(--tab-border); background: var(--tab-bg); color: var(--text); transition: transform .18s ease, box-shadow .18s ease, background .18s ease; font-size: 0.95rem; font-weight: 600; }}
    .stTabs [role="tab"]:hover {{ transform: translateY(-1px); box-shadow: 0 12px 30px rgba(0,0,0,0.08); }}
    .stTabs [role="tab"][aria-selected="true"] {{ background: var(--tab-active); color: var(--text); box-shadow: 0 10px 28px rgba(0,0,0,0.14); border-bottom: 4px solid var(--accent); }}
    .stTabs [role="tab"] span, .stTabs [role="tab"] svg {{ line-height: 1.2; }}
    .signal-item {{ background: rgba(255,255,255,0.08); color: var(--text); }}
    .table-card h5 {{ color: var(--text); }}
    button[aria-label*="Theme"], button[title*="Theme"], [data-testid="stThemeToggle"] {{ display: none !important; }}
    .stButton>button {{ border-radius: 14px; padding: 0.95rem 1rem; font-weight: 700; }}
    .stSidebar .stButton>button {{ width: 100%; }}
    .stSidebar label {{ color: var(--text) !important; font-weight: 600; }}
    .stSidebar .stSelectbox>div, .stSidebar .stSlider>div, .stSidebar .stNumberInput>div {{ background: var(--card-bg) !important; border: 1px solid var(--card-border) !important; box-shadow: inset 0 0 0 rgba(0,0,0,0.02); }}
    .stSidebar .stSlider .expy {{
      background: transparent !important;
    }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 0.6; }}
      50% {{ opacity: 1; }}
    }}
    @media (max-width: 1024px) {{ .stTabs [role="tab"] {{ padding: 0.75rem 0.85rem; min-height: 48px; }} }}
    @media (max-width: 760px) {{ .stTabs [role="tab"] {{ flex: 1 1 auto; margin-right: 6px; min-width: 120px; }} }}
    </style>
    """


def render_theme_css(theme_name: str):
    st.markdown(get_theme_css(theme_name), unsafe_allow_html=True)
