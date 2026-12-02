"""
ui_utils.py
───────────
Utility functions for safe HTML rendering, clean editorial typography,
and unified hairline-divided review feed sheets across Sentiment Core.
"""

import html
import re
import streamlit as st

try:
    from frontend.theme import (
        BORDER_SUBTLE,
        DIVIDER_FEED,
        BG_CARD,
        BG_SOFT_FILL,
        BG_SHELL,
        TEXT_PRIMARY,
        TEXT_SECONDARY,
        TEXT_MUTED,
        TEXT_CAPTION,
    )
except ImportError:
    from theme import (
        BORDER_SUBTLE,
        DIVIDER_FEED,
        BG_CARD,
        BG_SOFT_FILL,
        BG_SHELL,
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


def clean_display_snippet(text: str, max_len: int | None = None) -> tuple[str, bool]:
    """Normalize raw HTML line-break artifacts (e.g. <br />) and optionally truncate prose."""
    cleaned = re.sub(r"<br\s*/?>", " ", str(text), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if max_len is not None and len(cleaned) > max_len:
        return cleaned[:max_len], True
    return cleaned, False


def compute_clean_quarter_ticks(quarters: list[str], max_ticks: int = 5) -> list[str]:
    """Select non-overlapping X-axis quarter ticks while preserving start and end coverage."""
    n_q = len(quarters)
    if n_q <= max_ticks + 1:
        return list(quarters)
    step = max(2, n_q // max(max_ticks, 1))
    tick_indices = list(range(0, n_q, step))
    min_gap = max(4, round(step * 0.72))
    if (n_q - 1) - tick_indices[-1] >= min_gap:
        tick_indices.append(n_q - 1)
    else:
        tick_indices[-1] = n_q - 1
    return [quarters[i] for i in tick_indices]


def render_page_header(title: str, subtitle: str = "", badge_text: str = "", keycap_text: str = "", compact: bool = False):
    """Render a calm editorial page header with optional quiet right metadata label."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle) if subtitle else ""
    right_label = badge_text or keycap_text
    meta_html = (
        f'<span style="color:{TEXT_CAPTION};font-size:11px;font-weight:500;'
        f'white-space:nowrap;font-variant-numeric:tabular-nums;">'
        f'{html.escape(right_label)}</span>'
        if right_label else ""
    )
    if compact:
        sub_inline = (
            f'<span style="color:{TEXT_MUTED};font-size:12px;margin-left:10px;">{safe_sub}</span>'
            if safe_sub else ""
        )
        render_html(f"""
        <div style="width:100%;display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap;padding:0 0 8px 0;border-bottom:1px solid {DIVIDER_FEED};margin-bottom:10px;">
            <div style="display:flex;align-items:baseline;flex-wrap:wrap;gap:2px;">
                <h1 style="font-size:18px;font-weight:600;color:{TEXT_PRIMARY};letter-spacing:-0.02em;margin:0;line-height:1.2;">
                    {safe_title}
                </h1>
                {sub_inline}
            </div>
            {f'<div>{meta_html}</div>' if meta_html else ''}
        </div>
        """)
        return

    sub_block = (
        f'<div style="color:{TEXT_MUTED};font-size:12.5px;line-height:1.45;margin:0;">{safe_sub}</div>'
        if safe_sub else ""
    )
    render_html(f"""
    <div style="width:100%;display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;padding:0.05rem 0 11px 0;border-bottom:1px solid {DIVIDER_FEED};margin-bottom:12px;">
        <div style="max-width:820px;">
            <h1 style="font-size:21px;font-weight:600;color:{TEXT_PRIMARY};letter-spacing:-0.025em;margin:0 0 3px 0;line-height:1.2;">
                {safe_title}
            </h1>
            {sub_block}
        </div>
        {f'<div>{meta_html}</div>' if meta_html else ''}
    </div>
    """)


def format_latency_ms(latency_ms: float | None) -> str:
    """Format model latency cleanly without noisy sub-millisecond decimal jitter."""
    if latency_ms is None:
        return ""
    val = float(latency_ms)
    if val < 1.0:
        return "< 1 ms"
    return f"{round(val):,} ms"


def render_diagnostic_skeleton():
    """Render a calm Warm Stone shimmer skeleton matching the compact live diagnostic bento."""
    render_html(f"""
    <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;padding:14px 16px;margin-top:6px;">
        <div style="display:flex;justify-content:space-between;align-items:center;padding-bottom:9px;border-bottom:1px solid {DIVIDER_FEED};margin-bottom:10px;">
            <div style="display:flex;align-items:center;gap:8px;">
                <div class="skeleton-block" style="width:96px;height:12px;"></div>
                <div class="skeleton-block" style="width:72px;height:22px;border-radius:6px;"></div>
                <div class="skeleton-block" style="width:110px;height:12px;"></div>
            </div>
            <div class="skeleton-block" style="width:105px;height:16px;"></div>
        </div>
        <div class="skeleton-block" style="height:34px;border-radius:8px;margin-bottom:10px;"></div>
        <div class="diag-split-grid">
            <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:12px;">
                <div class="skeleton-block" style="height:40px;margin-bottom:8px;"></div>
                <div class="skeleton-block" style="height:56px;margin-bottom:8px;"></div>
                <div class="skeleton-block" style="height:22px;width:68%;"></div>
            </div>
            <div style="display:flex;flex-direction:column;gap:8px;">
                <div class="attribution-grid-2">
                    <div class="skeleton-block" style="height:50px;border-radius:10px;"></div>
                    <div class="skeleton-block" style="height:50px;border-radius:10px;"></div>
                    <div class="skeleton-block" style="height:50px;border-radius:10px;"></div>
                    <div class="skeleton-block" style="height:50px;border-radius:10px;"></div>
                </div>
                <div class="skeleton-block" style="height:54px;border-radius:10px;"></div>
            </div>
        </div>
    </div>
    """)


def render_batch_skeleton():
    """Render a Warm Stone shimmer skeleton matching the batch triage summary split and queue."""
    render_html(f"""
    <div style="margin-top:10px;">
        <div class="batch-summary-grid">
            <div class="kpi-grid-4" style="margin-bottom:0;">
                <div class="skeleton-block" style="height:142px;border-radius:12px;"></div>
                <div class="skeleton-block" style="height:142px;border-radius:12px;"></div>
                <div class="skeleton-block" style="height:142px;border-radius:12px;"></div>
                <div class="skeleton-block" style="height:142px;border-radius:12px;"></div>
            </div>
            <div class="skeleton-block" style="height:142px;border-radius:14px;"></div>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:12px;padding:14px;">
            <div class="skeleton-block" style="height:18px;width:42%;margin-bottom:10px;"></div>
            <div class="skeleton-block" style="height:28px;margin-bottom:7px;"></div>
            <div class="skeleton-block" style="height:28px;margin-bottom:7px;"></div>
            <div class="skeleton-block" style="height:28px;width:96%;"></div>
        </div>
    </div>
    """)


def render_dashboard_skeleton():
    """Render a Warm Stone shimmer skeleton for initial corpus or SKU analytics load."""
    render_html(f"""
    <div>
        <div class="kpi-grid-4" style="margin-bottom:14px;">
            <div class="skeleton-block" style="height:92px;border-radius:12px;"></div>
            <div class="skeleton-block" style="height:92px;border-radius:12px;"></div>
            <div class="skeleton-block" style="height:92px;border-radius:12px;"></div>
            <div class="skeleton-block" style="height:92px;border-radius:12px;"></div>
        </div>
        <div class="attribution-grid-2">
            <div class="skeleton-block" style="height:240px;border-radius:14px;"></div>
            <div class="skeleton-block" style="height:240px;border-radius:14px;"></div>
        </div>
    </div>
    """)


def render_eyebrow_bar(title: str, inline_meta: str = ""):
    """Render a tracked uppercase eyebrow bar with quiet inline monospace metadata."""
    safe_title = html.escape(title)
    meta_html = (
        f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:11px;color:{TEXT_CAPTION};font-weight:500;">'
        f'{html.escape(inline_meta)}</span>'
        if inline_meta else ""
    )
    render_html(f"""
    <div style="display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin:10px 0 8px 0;">
        <span style="font-size:11px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.06em;">
            {safe_title}
        </span>
        {meta_html}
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
    """Render a calm typographic section heading with quiet right metadata."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    b_col = badge_color or TEXT_CAPTION
    badge_html = (
        f'<span style="color:{b_col};font-size:11.5px;font-weight:600;white-space:nowrap;'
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
    """Render a clean header inside a chart container without uppercase shouting or box badges."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    badge_col = badge_color or TEXT_CAPTION
    badge_html = (
        f'<span style="font-size:11px;color:{badge_col};font-weight:600;white-space:nowrap;">{html.escape(right_badge)}</span>'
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


def editorial_feed_row_html(
    date_label: str,
    rating_html: str,
    sentiment_label: str,
    badge_color: str,
    badge_bg: str,
    badge_border: str,
    quote_html: str,
    title_text: str = "",
    tags_html: str = "",
    meta_right_html: str = "",
    extra_badges_html: str = "",
    action_html: str = "",
) -> str:
    """
    Build one hairline-divided row for unified editorial review/evidence sheets.
    Left gutter holds date, star rating, and polarity; right body holds readable prose and inline metadata.
    """
    safe_date = html.escape(date_label)
    safe_title = (
        f'<div style="font-weight:600;font-size:13.5px;color:{TEXT_PRIMARY};margin-bottom:4px;">{html.escape(title_text)}</div>'
        if title_text else ""
    )
    footer_html = (
        f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-top:8px;font-size:12px;color:{TEXT_MUTED};">'
        f'<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">{tags_html}</div>'
        f'<div style="display:flex;align-items:center;gap:10px;font-size:11px;">{meta_right_html}</div>'
        f'</div>'
        if (tags_html or meta_right_html) else ""
    )
    return f"""
    <div class="editorial-feed-row">
        <div class="editorial-feed-gutter">
            <div style="font-size:11px;color:{TEXT_CAPTION};font-family:'JetBrains Mono',monospace;">{safe_date}</div>
            <div>{rating_html}</div>
            <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:2px;">
                <span style="background:{badge_bg};color:{badge_color};padding:2px 7px;border-radius:5px;font-size:10.5px;font-weight:600;display:inline-block;">
                    {html.escape(sentiment_label)}
                </span>
                {extra_badges_html}
            </div>
        </div>
        <div style="min-width:0;">
            {safe_title}
            <div style="color:{TEXT_SECONDARY};font-size:13.5px;line-height:1.58;">
                {quote_html}
            </div>
            {footer_html}
            {action_html}
        </div>
    </div>
    """


def wrap_editorial_feed_sheet(rows_html: str) -> str:
    """Wrap concatenated editorial feed rows inside one calm bordered white paper container."""
    return (
        f'<div class="editorial-feed-sheet" style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};'
        f'border-radius:14px;overflow:hidden;margin-bottom:14px;">{rows_html}</div>'
    )
