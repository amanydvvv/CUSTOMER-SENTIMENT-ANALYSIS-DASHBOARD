"""
review_feed.py
──────────────
Customer Review Feed component connecting genuine customer feedback to
Aspect Extraction -> Issue Detection -> Priority -> Action Recommendation
inside a single unified hairline-divided editorial sheet.
"""

import html
import streamlit as st
import pandas as pd
from frontend.ui_utils import (
    render_html,
    render_eyebrow_bar,
    clean_display_snippet,
    editorial_feed_row_html,
    wrap_editorial_feed_sheet,
)
from frontend.components.aspect_analyzer import extract_aspects_and_issues
from frontend.theme import (
    BG_CARD,
    BG_SOFT_FILL,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    TEXT_CAPTION,
    SEMANTIC_POS,
    SEMANTIC_NEU,
    SEMANTIC_NEU_SOFT,
    SEMANTIC_NEU_BORDER,
    sentiment_style,
    priority_style,
)


def _rating_label(rating) -> str:
    """Format numeric star rating into accessible warm ochre stars safely."""
    try:
        val = int(round(float(rating)))
        val = max(1, min(5, val))
    except (ValueError, TypeError):
        val = 5
    stars = "★" * val + "☆" * (5 - val)
    return (
        f'<span style="color:{SEMANTIC_NEU};font-size:12.5px;letter-spacing:0.8px;">{stars}</span> '
        f'<span style="color:{TEXT_MUTED};font-size:11px;font-variant-numeric:tabular-nums;">{val}/5</span>'
    )


def render_review_feed(df: pd.DataFrame, key_prefix: str = "feed"):
    """Renders the analytical Customer Review Feed inside one unified hairline editorial sheet."""
    if len(df) == 0:
        st.info("No reviews match the selected filter criteria.")
        return

    df_feed = df.copy()
    if "helpful_votes" not in df_feed.columns:
        df_feed["helpful_votes"] = 0
    df_feed["helpful_votes"] = pd.to_numeric(df_feed["helpful_votes"], errors="coerce").fillna(0).astype(int)

    if "rating" not in df_feed.columns:
        df_feed["rating"] = 5.0
    df_feed["rating"] = pd.to_numeric(df_feed["rating"], errors="coerce").fillna(5.0)

    df_feed["is_mismatch"] = (
        ((df_feed["rating"] >= 4.0) & (df_feed["sentiment"] == "negative"))
        | ((df_feed["rating"] <= 2.0) & (df_feed["sentiment"] == "positive"))
    )

    sort_options = ["Most Recent", "Highest Rating", "Lowest Rating", "Most Helpful"]
    if df_feed["is_mismatch"].any():
        sort_options.append("Mismatch Cases Only")

    col_sort, col_aspect, col_size = st.columns([1.5, 1.5, 1])

    with col_sort:
        sort_by = st.selectbox("Sort reviews", sort_options, key=f"{key_prefix}_sort")

    with col_aspect:
        aspect_filter = st.selectbox(
            "Filter aspect",
            [
                "All Aspects",
                "Product Quality",
                "Delivery",
                "Packaging",
                "Customer Service",
                "Price & Value",
                "Performance",
                "Usability & Application",
            ],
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
    render_eyebrow_bar(
        title="Customer review feed",
        inline_meta=f"Star-labeled corpus · Showing {min(page_size, total_rows):,} of {total_rows:,} reviews",
    )

    if total_rows == 0:
        st.info("No reviews match this specific feed filter.")
        return

    sample_df = df_feed.head(page_size)
    row_blocks = []
    truncated_records = []

    for idx, (_, row) in enumerate(sample_df.iterrows(), start=1):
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
                f'padding:2px 7px;border-radius:5px;font-size:10px;font-weight:600;">'
                f'Mismatch</span>'
            )

        title_text = str(row.get("title", "")).strip()
        verified_html = (
            f'<span style="color:{SEMANTIC_POS};font-size:11px;font-weight:600;">✓ Verified</span>'
            if row.get("verified_purchase")
            else ""
        )
        helpful = int(row.get("helpful_votes", 0))
        helpful_html = (
            f'<span style="color:{TEXT_CAPTION};font-size:11px;">{helpful} helpful</span>'
            if helpful > 0
            else ""
        )

        full_text = str(row["text"])
        cleaned_short, is_truncated = clean_display_snippet(full_text, max_len=360)
        snippet = html.escape(cleaned_short) + ("…" if is_truncated else "")
        date_str = str(row.get("date", ""))[:10] or "N/A"

        tags_html = (
            f'<span><b style="color:{TEXT_PRIMARY};">Aspect:</b> {html.escape(intel["primary_aspect"])}</span>'
            f'<span style="color:{TEXT_CAPTION};">·</span>'
            f'<span><b style="color:{TEXT_PRIMARY};">Issue:</b> {html.escape(intel["issue"])}</span>'
            f'<span style="color:{TEXT_CAPTION};">·</span>'
            f'<span style="color:{p_color};font-weight:600;">● {intel["priority"].capitalize()} priority</span>'
        )
        meta_right_html = (
            f'<span style="color:{TEXT_CAPTION};font-family:\'JetBrains Mono\',monospace;">ASIN {html.escape(str(row.get("product", "N/A")))}</span>'
            f'{verified_html}{helpful_html}'
        )
        action_html = (
            f'<div style="margin-top:6px;font-size:12px;color:{TEXT_MUTED};line-height:1.45;">'
            f'<b style="color:{TEXT_SECONDARY};font-weight:600;">Action:</b> {html.escape(intel["suggested_action"])}</div>'
        )

        row_blocks.append(
            editorial_feed_row_html(
                date_label=date_str,
                rating_html=_rating_label(row["rating"]),
                sentiment_label=sentiment_str.capitalize(),
                badge_color=badge_color,
                badge_bg=badge_bg,
                badge_border=badge_border,
                quote_html=f'"{snippet}"',
                title_text=title_text,
                tags_html=tags_html,
                meta_right_html=meta_right_html,
                extra_badges_html=mismatch_html,
                action_html=action_html,
            )
        )

        if is_truncated:
            truncated_records.append((idx, date_str, row["rating"], full_text, intel))

    render_html(wrap_editorial_feed_sheet("".join(row_blocks)))

    if truncated_records:
        with st.expander(
            f"View full review text ({len(truncated_records)} extended entries)",
            expanded=False,
            icon=":material/subject:",
        ):
            for idx, d_str, r_val, txt, intel in truncated_records:
                st.markdown(f"**#{idx} · {d_str} · {float(r_val):.0f}★**")
                st.write(txt)
                st.caption(
                    f"Primary Aspect: {intel['primary_aspect']} | Issue: {intel['issue']} | Action: {intel['suggested_action']}"
                )
