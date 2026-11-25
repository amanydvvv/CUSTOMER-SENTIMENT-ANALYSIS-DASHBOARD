"""
ui_utils.py
───────────
Utility functions for safe HTML rendering and unified typography/card headers in Streamlit.
"""

import html
import streamlit as st

try:
    from frontend.theme import (
        BORDER_SUBTLE,
        BG_CARD,
        BG_SOFT_FILL,
        CARD_SHADOW,
        TEXT_PRIMARY,
        TEXT_SECONDARY,
        TEXT_MUTED,
        TEXT_CAPTION,
    )
except ImportError:
    from theme import (
        BORDER_SUBTLE,
        BG_CARD,
        BG_SOFT_FILL,
        CARD_SHADOW,
        TEXT_PRIMARY,
        TEXT_SECONDARY,
        TEXT_MUTED,
        TEXT_CAPTION,
    )


def clean_html(html_str: str) -> str:
    """
    Strip leading and trailing whitespace from every line and join with spaces.
    Preserves natural whitespace between wrapped prose while eliminating indented-code-block escaping.
    """
    lines = [line.strip() for line in html_str.strip().splitlines() if line.strip()]
    return " ".join(lines)


def render_html(html_str: str):
    """Render sanitized multi-line HTML cleanly inside Streamlit."""
    st.markdown(clean_html(html_str), unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str, badge_text: str = ""):
    """Render a consistent editorial page header with optional quiet right status badge."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    badge_html = (
        f'<span style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};'
        f'box-shadow:{CARD_SHADOW};color:{TEXT_SECONDARY};font-size:11px;font-weight:600;'
        f'padding:5px 11px;border-radius:7px;white-space:nowrap;font-variant-numeric:tabular-nums;">'
        f'{html.escape(badge_text)}</span>'
        if badge_text else ""
    )
    render_html(f"""
    <div style="width:100%;display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;padding:0.15rem 0 14px 0;border-bottom:1px solid {BORDER_SUBTLE};margin-bottom:16px;">
        <div style="max-width:780px;">
            <h1 style="font-size:22px;font-weight:700;color:{TEXT_PRIMARY};letter-spacing:-0.025em;margin:0 0 4px 0;line-height:1.2;">
                {safe_title}
            </h1>
            <div style="color:{TEXT_MUTED};font-size:13px;line-height:1.5;margin:0;">
                {safe_sub}
            </div>
        </div>
        {f'<div>{badge_html}</div>' if badge_html else ''}
    </div>
    """)


def render_section_heading(
    title: str,
    subtitle: str = "",
    right_badge: str = "",
    badge_color: str = "",
    badge_bg: str = "",
    badge_border: str = "",
):
    """Render a typographic section heading without heavy outer card boxing."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    b_col = badge_color or TEXT_SECONDARY
    b_bg = badge_bg or BG_SOFT_FILL
    b_bdr = badge_border or BORDER_SUBTLE
    badge_html = (
        f'<span style="background:{b_bg};color:{b_col};border:1px solid {b_bdr};'
        f'padding:3px 9px;border-radius:6px;font-size:11px;font-weight:600;white-space:nowrap;'
        f'font-variant-numeric:tabular-nums;">{html.escape(right_badge)}</span>'
        if right_badge else ""
    )
    sub_html = (
        f'<div style="font-size:12.5px;color:{TEXT_CAPTION};margin-top:2px;line-height:1.45;">{safe_sub}</div>'
        if safe_sub else ""
    )
    render_html(f"""
    <div style="width:100%;display:flex;justify-content:space-between;align-items:flex-end;gap:12px;flex-wrap:wrap;margin:10px 0 8px 0;">
        <div>
            <div style="font-size:14.5px;font-weight:600;color:{TEXT_PRIMARY};letter-spacing:-0.015em;line-height:1.3;">
                {safe_title}
            </div>
            {sub_html}
        </div>
        {badge_html}
    </div>
    """)


def render_chart_card_header(title: str, subtitle: str = "", right_badge: str = "", badge_color: str = ""):
    """
    Render a clean header inside a bordered chart card container (st.container(border=True)).
    Uses sentence-case title hierarchy rather than uppercase shouting.
    """
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    badge_col = badge_color or TEXT_MUTED
    badge_html = (
        f'<span style="background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};font-size:11px;color:{badge_col};'
        f'font-weight:600;padding:2px 8px;border-radius:6px;white-space:nowrap;">{html.escape(right_badge)}</span>'
        if right_badge else ""
    )
    sub_html = (
        f'<div style="font-size:12px;color:{TEXT_CAPTION};margin-top:2px;line-height:1.4;">{safe_sub}</div>'
        if safe_sub else ""
    )
    render_html(f"""
    <div style="width:100%;margin-bottom:4px;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <span style="font-size:13.5px;font-weight:600;color:{TEXT_PRIMARY};letter-spacing:-0.01em;line-height:1.3;">
                {safe_title}
            </span>
            {badge_html}
        </div>
        {sub_html}
    </div>
    """)
