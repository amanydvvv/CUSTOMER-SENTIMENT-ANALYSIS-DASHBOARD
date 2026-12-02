"""
sidebar_filters.py
──────────────────
Calm editorial sidebar filter panel for Historical Pulse.
Persists applied filter criteria across page navigation and uses an explicit
Apply / Reset form workflow so users can combine multiple criteria smoothly.
"""

from datetime import date
from typing import Tuple
import pandas as pd
import streamlit as st

try:
    from frontend.data_loader import load_historical_dataset, filter_dataset
    from frontend.ui_utils import render_html
    from frontend.theme import (
        DIVIDER_FEED,
        TEXT_MUTED,
        TEXT_CAPTION,
        SEMANTIC_POS,
        SEMANTIC_NEG,
    )
except ImportError:
    from data_loader import load_historical_dataset, filter_dataset
    from ui_utils import render_html
    from theme import (
        DIVIDER_FEED,
        TEXT_MUTED,
        TEXT_CAPTION,
        SEMANTIC_POS,
        SEMANTIC_NEG,
    )

FILTER_STATE_KEY = "corpus_filters"

_WIDGET_KEYS = [
    "sidebar_f_search",
    "sidebar_f_sentiments",
    "sidebar_f_ratings",
    "sidebar_f_products",
    "sidebar_f_date_range",
    "sidebar_f_verified",
]


def _default_filters() -> dict:
    return {
        "products": [],
        "ratings": [],
        "sentiments": [],
        "search": "",
        "date_range": (),
        "verified": False,
    }


def get_active_corpus_filters() -> dict:
    """Return persisted Historical Pulse filters, initializing defaults when absent."""
    saved = st.session_state.get(FILTER_STATE_KEY)
    if not isinstance(saved, dict):
        saved = _default_filters()
        st.session_state[FILTER_STATE_KEY] = saved
    return {
        "products": list(saved.get("products", [])),
        "ratings": list(saved.get("ratings", [])),
        "sentiments": list(saved.get("sentiments", [])),
        "search": str(saved.get("search", "")),
        "date_range": tuple(saved.get("date_range", ())),
        "verified": bool(saved.get("verified", False)),
    }


def reset_corpus_filters():
    """Clear both persisted filters and sidebar widget keys before re-render."""
    st.session_state[FILTER_STATE_KEY] = _default_filters()
    for wk in _WIDGET_KEYS:
        st.session_state.pop(wk, None)


def has_active_filters(filters: dict) -> bool:
    """Return True if any corpus filter criterion is active."""
    return bool(
        filters.get("products")
        or filters.get("ratings")
        or filters.get("sentiments")
        or str(filters.get("search", "")).strip()
        or filters.get("date_range")
        or filters.get("verified")
    )


def _unpack_date_range(date_range) -> Tuple[date | None, date | None]:
    """Normalize single date, 1-tuple, or 2-tuple range into ordered bounds."""
    if not date_range:
        return None, None
    if isinstance(date_range, (list, tuple)):
        if len(date_range) == 0:
            return None, None
        if len(date_range) == 1:
            return date_range[0], None
        d_from, d_to = date_range[0], date_range[1]
        if d_from and d_to and d_from > d_to:
            d_from, d_to = d_to, d_from
        return d_from, d_to
    return date_range, date_range


@st.cache_data(show_spinner=False)
def _get_cached_catalog() -> tuple[list[str], date, date]:
    """Extract top 25 SKUs and dataset date bounds once from cached corpus."""
    df_raw = load_historical_dataset()
    if df_raw is None or df_raw.empty:
        return [], date(2001, 1, 1), date(2023, 12, 31)

    top_products = sorted(df_raw["product"].value_counts().head(25).index.tolist())
    if "date_dt" in df_raw.columns and df_raw["date_dt"].notna().any():
        min_dt = df_raw["date_dt"].min().date()
        max_dt = df_raw["date_dt"].max().date()
    else:
        min_dt, max_dt = date(2001, 1, 1), date(2023, 12, 31)
    return top_products, min_dt, max_dt


def apply_corpus_filters(df_raw: pd.DataFrame) -> tuple[pd.DataFrame, bool, dict]:
    """Apply active persisted sidebar filters cleanly to df_raw."""
    filters = get_active_corpus_filters()
    if df_raw is None or df_raw.empty:
        return df_raw, False, filters

    active = has_active_filters(filters)
    if not active:
        return df_raw, False, filters

    d_from, d_to = _unpack_date_range(filters["date_range"])
    filtered = filter_dataset(
        df_raw,
        selected_products=filters["products"],
        selected_ratings=filters["ratings"],
        selected_sentiments=filters["sentiments"],
        verified_only=filters["verified"],
        search_query=filters["search"],
        date_from=d_from,
        date_to=d_to,
    )
    return filtered, len(filtered) != len(df_raw), filters


def render_sidebar_filters():
    """Render the calm Warm Stone sidebar filter card for Historical Pulse."""
    df_raw = load_historical_dataset()
    if df_raw is None or df_raw.empty:
        return

    top_products, min_dt, max_dt = _get_cached_catalog()
    df_filtered, is_filtered, saved = apply_corpus_filters(df_raw)
    active_flag = has_active_filters(saved)

    total_n = len(df_raw)
    matched_n = len(df_filtered)
    if active_flag and matched_n == 0:
        count_color = SEMANTIC_NEG
        count_txt = f"0 / {total_n:,}"
    elif active_flag:
        count_color = SEMANTIC_POS
        count_txt = f"{matched_n:,} / {total_n:,}"
    else:
        count_color = TEXT_CAPTION
        count_txt = f"{total_n:,} reviews"

    with st.container(border=True, key="sidebar_filter_card"):
        render_html(f"""
        <div style="display:flex;justify-content:space-between;align-items:baseline;gap:8px;padding-bottom:7px;border-bottom:1px solid {DIVIDER_FEED};margin-bottom:2px;">
            <span style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.06em;">
                Filters
            </span>
            <span style="font-size:10.5px;font-weight:600;color:{count_color};font-family:'JetBrains Mono',monospace;font-variant-numeric:tabular-nums;">
                {count_txt}
            </span>
        </div>
        """)

        if "sidebar_f_search" not in st.session_state:
            st.session_state["sidebar_f_search"] = saved["search"]
        if "sidebar_f_sentiments" not in st.session_state:
            st.session_state["sidebar_f_sentiments"] = saved["sentiments"]
        if "sidebar_f_ratings" not in st.session_state:
            st.session_state["sidebar_f_ratings"] = saved["ratings"]
        if "sidebar_f_products" not in st.session_state:
            st.session_state["sidebar_f_products"] = [p for p in saved["products"] if p in top_products]
        if "sidebar_f_date_range" not in st.session_state:
            st.session_state["sidebar_f_date_range"] = saved["date_range"] if saved["date_range"] else ()
        if "sidebar_f_verified" not in st.session_state:
            st.session_state["sidebar_f_verified"] = saved["verified"]

        with st.form("sidebar_filter_form", border=False):
            search_val = st.text_input(
                "Keyword",
                placeholder="broken, rash, hydrating...",
                key="sidebar_f_search",
            )
            sent_val = st.pills(
                "Sentiment",
                options=["Positive", "Neutral", "Negative"],
                selection_mode="multi",
                key="sidebar_f_sentiments",
            )
            rating_val = st.pills(
                "Star rating",
                options=["5★", "4★", "3★", "2★", "1★"],
                selection_mode="multi",
                key="sidebar_f_ratings",
            )
            prod_val = st.multiselect(
                "Product ASIN",
                options=top_products,
                placeholder="All top 25 SKUs",
                key="sidebar_f_products",
            )
            date_val = st.date_input(
                "Date range",
                min_value=min_dt,
                max_value=max_dt,
                key="sidebar_f_date_range",
            )
            verified_val = st.checkbox(
                "Verified buyers only",
                key="sidebar_f_verified",
            )

            col_apply, col_reset = st.columns([1.35, 0.85], gap="small")
            with col_apply:
                apply_clicked = st.form_submit_button(
                    "Apply filters",
                    type="primary",
                    width="stretch",
                )
            with col_reset:
                st.form_submit_button(
                    "Reset",
                    type="secondary",
                    width="stretch",
                    on_click=reset_corpus_filters,
                )

            if apply_clicked:
                if isinstance(date_val, date):
                    norm_dates = (date_val, date_val)
                elif isinstance(date_val, (list, tuple)):
                    norm_dates = tuple(d for d in date_val if d is not None)
                else:
                    norm_dates = ()
                st.session_state[FILTER_STATE_KEY] = {
                    "products": list(prod_val or []),
                    "ratings": list(rating_val or []),
                    "sentiments": list(sent_val or []),
                    "search": str(search_val or ""),
                    "date_range": norm_dates,
                    "verified": bool(verified_val),
                }
                st.rerun()


SKU_STATE_KEY = "product_sku_selector"
_MIN_REVIEW_MAP = {"10+": 10, "50+": 50, "All": 1}
_SKU_SORT_OPTIONS = ["Most Reviewed", "Highest Complaint %", "Lowest Star Rating"]


@st.cache_data(show_spinner=False)
def build_sku_stats_cached(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Precompute vectorized ASIN stats for fast threshold filtering and sorting."""
    if df_raw is None or df_raw.empty or "product" not in df_raw.columns:
        return pd.DataFrame()
    temp = df_raw[["product", "rating", "sentiment"]].copy()
    temp["_is_neg"] = (temp["sentiment"].astype(str).str.lower() == "negative").astype(int)
    agg = (
        temp.groupby("product", sort=False)
        .agg(
            count=("sentiment", "count"),
            neg_count=("_is_neg", "sum"),
            avg_rating=("rating", "mean"),
        )
        .reset_index()
    )
    agg["neg_pct"] = (agg["neg_count"] / agg["count"] * 100).round(1)
    agg["avg_rating"] = agg["avg_rating"].round(2)
    return agg


def get_filtered_sku_catalog(sku_stats: pd.DataFrame, min_reviews: int, sort_by: str):
    """Filter and sort SKU options with readable review count, star average, and negative share."""
    if sku_stats is None or sku_stats.empty:
        return [], {}, 0

    sub = sku_stats[sku_stats["count"] >= min_reviews].copy()
    if sub.empty:
        sub = sku_stats.copy()

    if sort_by == "Highest Complaint %":
        sub = sub.sort_values(by=["neg_pct", "count"], ascending=[False, False])
    elif sort_by == "Lowest Star Rating":
        sub = sub.sort_values(by=["avg_rating", "count"], ascending=[True, False])
    else:
        sub = sub.sort_values(by="count", ascending=False)

    options = []
    lookup = {}
    for _, row in sub.iterrows():
        lbl = f"{row['product']} ({int(row['count']):,})"
        options.append(lbl)
        lookup[lbl] = row["product"]
    return options, lookup, len(sub)


def get_selected_product_asin(df_raw: pd.DataFrame) -> str | None:
    """Return the active Product Insights ASIN, falling back cleanly to the top-reviewed SKU."""
    sku_stats = build_sku_stats_cached(df_raw)
    if sku_stats.empty:
        return None
    saved = st.session_state.get(SKU_STATE_KEY, {})
    tier = saved.get("tier", "10+")
    sort_by = saved.get("sort_by", "Most Reviewed")
    min_rev = _MIN_REVIEW_MAP.get(tier, 10)
    options, lookup, _ = get_filtered_sku_catalog(sku_stats, min_rev, sort_by)
    if not options:
        return None
    asin = saved.get("asin")
    if asin and asin in lookup.values():
        return asin
    return lookup[options[0]]


def render_sidebar_sku_selector():
    """Render Product Insights SKU selector card inside the left navigation sidebar."""
    df_raw = load_historical_dataset()
    sku_stats = build_sku_stats_cached(df_raw)
    if sku_stats.empty:
        return

    if SKU_STATE_KEY not in st.session_state:
        st.session_state[SKU_STATE_KEY] = {
            "tier": "10+",
            "sort_by": "Most Reviewed",
            "asin": None,
        }
    saved = st.session_state[SKU_STATE_KEY]

    if "sidebar_sku_tier" not in st.session_state:
        st.session_state["sidebar_sku_tier"] = saved.get("tier", "10+")
    if "sidebar_sku_sort" not in st.session_state:
        st.session_state["sidebar_sku_sort"] = saved.get("sort_by", "Most Reviewed")

    tier_val = st.session_state.get("sidebar_sku_tier") or "10+"
    sort_val = st.session_state.get("sidebar_sku_sort") or "Most Reviewed"
    min_reviews = _MIN_REVIEW_MAP.get(tier_val, 10)
    options, lookup, qualifying = get_filtered_sku_catalog(sku_stats, min_reviews, sort_val)
    total_skus = int(df_raw["product"].nunique()) if "product" in df_raw.columns else len(sku_stats)

    if options:
        current_asin = saved.get("asin")
        matching_lbl = next((lbl for lbl, code in lookup.items() if code == current_asin), options[0])
        if st.session_state.get("sidebar_sku_asin") not in lookup:
            st.session_state["sidebar_sku_asin"] = matching_lbl

    with st.container(border=True, key="sidebar_sku_card"):
        render_html(
            f"""
            <div style="display:flex;justify-content:space-between;align-items:baseline;padding-bottom:6px;margin-bottom:2px;border-bottom:1px solid {DIVIDER_FEED};">
                <span style="font-size:10px;font-weight:700;letter-spacing:0.08em;color:{TEXT_MUTED};text-transform:uppercase;">Product SKU</span>
                <span style="font-size:11px;font-weight:600;color:{TEXT_CAPTION};font-variant-numeric:tabular-nums;">{qualifying:,} / {total_skus:,}</span>
            </div>
            """
        )

        selected_tier = st.pills(
            "Min reviews",
            options=["10+", "50+", "All"],
            selection_mode="single",
            key="sidebar_sku_tier",
        ) or "10+"

        selected_sort = st.selectbox(
            "Sort SKUs by",
            options=_SKU_SORT_OPTIONS,
            key="sidebar_sku_sort",
        )

        # Recompute catalog immediately if tier or sort changed on this rerun
        min_rev_now = _MIN_REVIEW_MAP.get(selected_tier, 10)
        options_now, lookup_now, _ = get_filtered_sku_catalog(sku_stats, min_rev_now, selected_sort)
        if options_now:
            cur_label = st.session_state.get("sidebar_sku_asin")
            if cur_label not in lookup_now:
                saved_asin = saved.get("asin")
                st.session_state["sidebar_sku_asin"] = next(
                    (lbl for lbl, code in lookup_now.items() if code == saved_asin),
                    options_now[0],
                )
            selected_lbl = st.selectbox(
                "Select ASIN",
                options=options_now,
                key="sidebar_sku_asin",
            )
            chosen_asin = lookup_now.get(selected_lbl)
        else:
            chosen_asin = None

        st.session_state[SKU_STATE_KEY] = {
            "tier": selected_tier,
            "sort_by": selected_sort,
            "asin": chosen_asin,
        }

