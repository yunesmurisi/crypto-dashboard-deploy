def render_dashboard_card(title: str, value: str, subtitle: str = "", accent: str = "var(--accent)") -> str:
    return (
        f"<div class='dashboard-card'>"
        f"<div style='font-size:.78rem;color:var(--muted);text-transform:uppercase;letter-spacing:.12em;margin-bottom:8px'>{title}</div>"
        f"<div style='font-size:2rem;font-weight:800;color:{accent};line-height:1.05;margin-bottom:6px'>{value}</div>"
        f"<div style='font-size:.92rem;color:var(--muted)'>{subtitle}</div>"
        f"</div>"
    )


def render_metric_tile(title: str, value: str, detail: str = "", badge: str = "") -> str:
    badge_html = f"<span class='metric-pill {badge}'>{badge.replace('-', ' ').title()}</span>" if badge else ""
    return (
        f"<div class='dashboard-tile'>"
        f"<h4>{title}{badge_html}</h4>"
        f"<div style='font-size:1.5rem;font-weight:800;line-height:1.1;margin-top:8px;color:var(--text)'>{value}</div>"
        f"<p style='color:var(--muted)'>{detail}</p>"
        f"</div>"
    )


def render_section_header(title: str, subtitle: str = "") -> str:
    description = f"<div class='section-subtitle'>{subtitle}</div>" if subtitle else ""
    return (
        f"<div class='section-title'>{title}</div>"
        f"{description}"
    )
