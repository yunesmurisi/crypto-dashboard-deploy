def fmt_price(price: float, _sym: str = "") -> str:
    if price == 0:
        return "$0"
    if price >= 10_000:
        return f"${price:,.2f}"
    if price >= 1:
        return f"${price:,.3f}"
    if price >= 0.001:
        return f"${price:.5f}"
    return f"${price:.2e}"


def pct_str(v: float) -> str:
    arrow = "▲" if v >= 0 else "▼"
    color = "#26a69a" if v >= 0 else "#ef5350"
    return f"<span style='color:{color}'>{arrow} {abs(v):.2f}%</span>"


def signal_color(s: str) -> str:
    return {"BUY": "#26a69a", "SELL": "#ef5350", "HOLD": "#f39c12"}.get(s, "#888")


def sig_badge(sig: str) -> str:
    cls = {"BUY": "badge-buy", "SELL": "badge-sell"}.get(sig, "badge-hold")
    return f"<span class='{cls}'>{sig}</span>"


def sentiment_color(s: str) -> str:
    return {"positive": "#26a69a", "negative": "#ef5350", "neutral": "#f39c12"}.get(s, "#888")


def verdict_color(v: str) -> str:
    return {
        "Strong Buy":  "#1a7f37",
        "Buy":         "#26a69a",
        "Hold":        "#f39c12",
        "Sell":        "#ef5350",
        "Strong Sell": "#8b0000",
    }.get(v, "#888")
