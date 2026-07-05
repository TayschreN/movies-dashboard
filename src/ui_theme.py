# src/ui_theme.py
"""Tema visual compartilhado entre as páginas do dashboard."""

import streamlit as st

PALETTE = {
    "bg": "#0B0E14",
    "bg_card": "#151922",
    "gold": "#E3B23C",
    "crimson": "#C1443B",
    "text": "#F2EFE9",
    "text_muted": "#9AA3B2",
    "border": "#262B36",
}

COLORWAY = ["#E3B23C", "#C1443B", "#4C9AA8", "#7C6FAE", "#8A9A5B", "#D98A5F"]


def inject_custom_css():
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
    }}

    .stApp {{
        background-color: {PALETTE['bg']};
        color: {PALETTE['text']};
    }}

    section[data-testid="stSidebar"] {{
        background-color: {PALETTE['bg_card']};
        border-right: 1px solid {PALETTE['border']};
    }}

    h1 {{
        font-family: 'Bebas Neue', sans-serif;
        letter-spacing: 3px;
        color: {PALETTE['gold']} !important;
    }}

    [data-testid="stMetric"] {{
        background-color: {PALETTE['bg_card']};
        border: 1px solid {PALETTE['border']};
        border-radius: 10px;
        padding: 14px 16px 8px 16px;
    }}
    [data-testid="stMetricLabel"] {{ color: {PALETTE['text_muted']} !important; }}
    [data-testid="stMetricValue"] {{ color: {PALETTE['gold']} !important; }}

    .filmstrip-header {{
        position: relative;
        background: linear-gradient(180deg, #1c1f27 0%, #12141a 100%);
        border-top: 3px solid {PALETTE['gold']};
        border-bottom: 3px solid {PALETTE['gold']};
        padding: 16px 22px;
        margin: 34px 0 18px 0;
        border-radius: 4px;
    }}
    .filmstrip-header::before, .filmstrip-header::after {{
        content: "";
        position: absolute;
        left: 0; right: 0;
        height: 10px;
        background-image: radial-gradient(circle, {PALETTE['bg']} 3px, transparent 3.5px);
        background-size: 20px 10px;
        background-repeat: repeat-x;
    }}
    .filmstrip-header::before {{ top: -6px; }}
    .filmstrip-header::after {{ bottom: -6px; }}
    .filmstrip-header h2 {{
        font-family: 'Bebas Neue', sans-serif;
        letter-spacing: 2px;
        color: {PALETTE['gold']};
        margin: 0;
        font-size: 1.5rem;
    }}
    .filmstrip-header p {{
        color: {PALETTE['text_muted']};
        margin: 4px 0 0 0;
        font-size: 0.85rem;
    }}

    .insight-box {{
        background-color: {PALETTE['bg_card']};
        border-left: 4px solid {PALETTE['gold']};
        border-radius: 6px;
        padding: 14px 18px;
        margin: 8px 0 26px 0;
        color: {PALETTE['text']};
        font-size: 0.92rem;
        line-height: 1.5;
    }}
    .insight-box b {{ color: {PALETTE['gold']}; }}

    .fact-card {{
        background-color: {PALETTE['bg_card']};
        border: 1px solid {PALETTE['border']};
        border-radius: 10px;
        padding: 16px;
        text-align: center;
        height: 100%;
    }}
    .fact-card .fact-label {{
        color: {PALETTE['text_muted']};
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }}
    .fact-card .fact-value {{
        color: {PALETTE['gold']};
        font-size: 1.05rem;
        font-weight: 600;
        margin-top: 4px;
    }}
    </style>
    """, unsafe_allow_html=True)


def section_header(title, subtitle=None):
    subtitle_html = f"<p>{subtitle}</p>" if subtitle else ""
    st.markdown(f"""
    <div class="filmstrip-header">
        <h2>{title}</h2>
        {subtitle_html}
    </div>
    """, unsafe_allow_html=True)


def insight_box(text):
    st.markdown(f'<div class="insight-box">💡 <b>Insight:</b> {text}</div>', unsafe_allow_html=True)


def fact_card_html(label, value):
    return f"""
    <div class="fact-card">
        <div class="fact-label">{label}</div>
        <div class="fact-value">{value}</div>
    </div>
    """


def style_fig(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=PALETTE['bg_card'],
        plot_bgcolor=PALETTE['bg_card'],
        font=dict(color=PALETTE['text'], family="Inter"),
        margin=dict(t=30, l=10, r=10, b=10),
        colorway=COLORWAY,
    )
    return fig


def format_currency(value):
    if value is None or (hasattr(value, '__len__') is False and value != value):  # NaN check
        return "N/A"
    try:
        value = float(value)
    except (TypeError, ValueError):
        return "N/A"
    if value >= 1e9:
        return f"${value/1e9:.1f}B"
    if value >= 1e6:
        return f"${value/1e6:.1f}M"
    if value >= 1e3:
        return f"${value/1e3:.1f}K"
    return f"${value:.0f}"