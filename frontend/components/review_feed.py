"""
review_feed.py
──────────────
Customer Review Feed component connecting genuine customer feedback to
Aspect Extraction -> Issue Detection -> Priority -> Action Recommendation.
"""

import html
import streamlit as st
import pandas as pd
from frontend.ui_utils import render_html, render_section_heading
from frontend.components.aspect_analyzer import extract_aspects_and_issues
from frontend.theme import (
    BG_CARD,
    BG_SOFT_FILL,
    BORDER_SUBTLE,
    CARD_SHADOW,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    TEXT_CAPTION,
    ACCENT_DATA,
    SEMANTIC_NEU,
    SEMANTIC_NEU_SOFT,
    SEMANTIC_NEU_BORDER,
    sentiment_style,
    priority_style,
)


def _rating_label(rating) -> str:
    """Format numeric star rating into accessible warm amber stars safely."""
    try:
        val = int(round(float(rating)))
        val = max(1, min(5, val))
    except (ValueError, TypeError):
        val = 5
    stars = "★" * val + "☆" * (5 - val)
    return f'<span style="color:{SEMANTIC_NEU}; font-size:13px; letter-spacing:1px;">{stars}</span> <span style="color:{TEXT_MUTED}; font-size:11px; font-variant-numeric:tabular-nums;">{val}/5</span>'


def render_review_feed(df: pd.DataFrame, key_prefix: str = "feed"):
    """Renders the analytical Customer Review Feed."""
    if len(df) == 0:
        st.info("No reviews match the selected filter criteria.")
        return

    render_section_heading(
        title="Customer review feed & diagnostics",
        subtitle="Filterable customer feedback mapped to automated aspect detection and recommended actions",
    )

    df_feed = df.copy()
    if "helpful_votes" not in df_feed.columns:
        df_feed["helpful_votes"] = 0
    df_feed["helpful_votes"] = pd.to_numeric(df_feed["helpful_votes"], errors="coerce").fillna(0).astype(int)

    if "rating" not in df_feed.columns:
        df_feed["rating"] = 5.0
    df_feed["rating"] = pd.to_numeric(df_feed["rating"], errors="coerce").fillna(5.0)

    df_feed["is_mismatch"] = (
        ((df_feed["rating"] >= 4.0) & (df_feed["sentiment"] == "negative")) |
        ((df_feed["rating"] <= 2.0) & (df_feed["sentiment"] == "positive"))
    )

    sort_options = ["Most Recent", "Highest Rating", "Lowest Rating", "Most Helpful"]
    if df_feed["is_mismatch"].any():
        sort_options.append("Mismatch Cases Only")

    col_sort, col_aspect, col_size = st.columns([1.5, 1.5, 1])

    with col_sort:
        sort_by = st.selectbox(
            "Sort reviews",
            sort_options,
            key=f"{key_prefix}_sort",
        )

    with col_aspect:
        aspect_filter = st.selectbox(
            "Filter aspect",
            ["All Aspects", "Product Quality", "Delivery", "Packaging",
             "Customer Service", "Price & Value", "Performance", "Usability & Application"],
            key=f"{key_prefix}_aspect_filter",
        )

    with col_size:
        page_size = st.selectbox("Reviews per page", [10, 25, 50], index=0, key=f"{key_prefix}_page_size")

    if sort_by == "Highest Rating":
        df_feed = df_feed.sort_values(by="rating", ascending=False)
    elif sort_by == "Lowest Rating":
        df_feed = df_feed.sort_values(by="rating", ascending=True)
    elif sort_by == "Most Helpful":
        df_feed = df_feed.sort_values(by="helpful_votes", ascending=False)
    elif sort_by == "Mismatch Cases Only":
        df_feed = df_feed[df_feed["is_mismatch"]]
    elif sort_by == "Most Recent" and "date_dt" in df_feed.columns:
        df_feed = df_feed.sort_values(by="date_dt", ascending=False)

    if aspect_filter != "All Aspects":
        df_feed["has_aspect"] = df_feed["text"].apply(
            lambda t: aspect_filter in extract_aspects_and_issues(str(t)).get("all_aspects", [])
        )
        df_feed = df_feed[df_feed["has_aspect"]]

    total_rows = len(df_feed)
    st.caption(f"Displaying {min(page_size, total_rows):,} of {total_rows:,} reviews")

    if total_rows == 0:
        st.info("No reviews match this specific feed filter.")
        return

    sample_df = df_feed.head(page_size)

    for _, row in sample_df.iterrows():
        intel = extract_aspects_and_issues(
            str(row["text"]),
            sentiment=str(row.get("sentiment", "neutral")),
            rating=float(row.get("rating", 3.0)),
        )

        sentiment_str = str(row.get("sentiment", "neutral")).upper()
        badge_color, badge_bg, badge_border = sentiment_style(sentiment_str)
        p_color, _, _ = priority_style(intel["priority"])

        mismatch_html = ""
        if row.get("is_mismatch"):
            mismatch_html = (
                f'<span style="background:{SEMANTIC_NEU_SOFT};color:{SEMANTIC_NEU};border:1px solid {SEMANTIC_NEU_BORDER};'
                f'padding:2px 8px;border-radius:5px;font-size:10.5px;font-weight:600;">'
                f'Mismatch: {row["rating"]:.0f}★ vs {sentiment_str.capitalize()}</span>'
            )

        title_text = html.escape(str(row.get("title", "")).strip())
        title_html = (
            f'<div style="font-weight:600;font-size:14px;color:{TEXT_PRIMARY};margin-bottom:4px;">{title_text}</div>'
            if title_text else ""
        )

        verified_html = (
            f'<span style="color:{ACCENT_DATA};font-size:11px;font-weight:600;">✓ Verified purchase</span>'
            if row.get("verified_purchase") else ""
        )

        helpful = row.get("helpful_votes", 0)
        helpful_html = f'<span style="color:{TEXT_CAPTION};font-size:11px;">{helpful} helpful votes</span>' if helpful > 0 else ""

        full_text = str(row["text"])
        snippet = html.escape(full_text[:280]) + ("…" if len(full_text) > 280 else "")

        card_html = f"""
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:12px;padding:16px 20px;margin-bottom:10px;box-shadow:{CARD_SHADOW};">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
                    <span>{_rating_label(row['rating'])}</span>
                    <span style="background:{badge_bg};color:{badge_color};border:1px solid {badge_border};padding:2px 8px;border-radius:5px;font-size:11px;font-weight:600;">
                        {sentiment_str.capitalize()}
                    </span>
                    {mismatch_html}
                </div>
                <div style="font-size:11px;color:{TEXT_CAPTION};font-family:'JetBrains Mono',monospace;">{str(row.get('date', ''))[:10]}</div>
            </div>

            {title_html}
            <div style="color:{TEXT_SECONDARY};font-size:13px;line-height:1.55;margin-bottom:10px;">
                "{snippet}"
            </div>

            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;border-top:1px solid {BORDER_SUBTLE};padding-top:10px;">
                <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:12px;">
                    <span style="background:{BG_SOFT_FILL};color:{TEXT_SECONDARY};padding:2px 8px;border-radius:5px;">
                        <b style="color:{TEXT_PRIMARY};">Aspect:</b> {intel['primary_aspect']}
                    </span>
                    <span style="background:{BG_SOFT_FILL};color:{TEXT_SECONDARY};padding:2px 8px;border-radius:5px;">
                        <b style="color:{TEXT_PRIMARY};">Issue:</b> {intel['issue']}
                    </span>
                    <span style="background:{BG_SOFT_FILL};color:{p_color};font-weight:600;padding:2px 8px;border-radius:5px;">
                        Priority: {intel['priority'].capitalize()}
                    </span>
                </div>
                <div style="display:flex;align-items:center;gap:10px;font-size:11px;">
                    <span style="color:{TEXT_CAPTION};">ASIN: <code style="color:{TEXT_MUTED};font-size:11px;">{row.get('product', 'N/A')}</code></span>
                    {verified_html}
                    {helpful_html}
                </div>
            </div>

            <div style="background:{BG_SOFT_FILL};box-shadow:inset 2.5px 0 0 0 {p_color};padding:8px 12px;margin-top:10px;border-radius:6px;font-size:12px;color:{TEXT_SECONDARY};">
                <b style="color:{TEXT_PRIMARY};">Action:</b> {intel['suggested_action']}
            </div>
        </div>
        """

        render_html(card_html)

        if len(full_text) > 280:
            with st.expander("View full review text", expanded=False):
                st.write(full_text)
                st.caption(f"Primary Aspect: {intel['primary_aspect']} | Issue: {intel['issue']} | Recommended Action: {intel['suggested_action']}")
