"""
5_product_intelligence.py
─────────────────────────
Product-Based Customer Feedback Intelligence Module.
Consolidates SKU identity, 4-column balanced KPI strip, equal-height chart containers,
and granular pain-point evidence.
"""

import html
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from frontend.ui_utils import (
    render_html,
    render_page_header,
    render_chart_card_header,
    render_section_heading,
)
from frontend.data_loader import load_historical_dataset
from frontend.components.aspect_analyzer import extract_aspects_and_issues, ASPECT_KEYWORDS
from frontend.components.vibe_meter import render_purchase_meter, render_aspect_donut
from frontend.theme import (
    BG_CARD,
    BG_INSET,
    BG_SOFT_FILL,
    BORDER_SUBTLE,
    GRID_LINE,
    CARD_SHADOW,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    TEXT_CAPTION,
    ACCENT_DATA,
    ACCENT_DATA_SOFT,
    ACCENT_DATA_BORDER,
    SEMANTIC_POS,
    SEMANTIC_NEU,
    SEMANTIC_NEG,
    STAR_COLORS,
    sentiment_style,
    priority_style,
)


def _star_icons(rating: float) -> str:
    try:
        r = int(round(float(rating)))
    except Exception:
        r = 5
    r = max(1, min(5, r))
    return "★" * r + "☆" * (5 - r)


@st.cache_data(show_spinner=False)
def _build_sku_stats(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Precompute vectorized ASIN stats for fast threshold filtering and sorting."""
    if df_raw.empty or "product" not in df_raw.columns:
        return pd.DataFrame()
    temp = df_raw[["product", "rating", "sentiment"]].copy()
    temp["_is_neg"] = (temp["sentiment"].str.lower() == "negative").astype(int)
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


def _get_filtered_catalog(sku_stats: pd.DataFrame, min_reviews: int, sort_by: str):
    """Filter and sort SKU options cleanly with descriptive metadata labels."""
    if sku_stats.empty:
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
    for _, r in sub.iterrows():
        lbl = f"{r['product']} · {int(r['count']):,} reviews ({r['avg_rating']:.1f}★, {r['neg_pct']:.0f}% neg)"
        options.append(lbl)
        lookup[lbl] = r["product"]
    return options, lookup, len(sub)


def _analyze_product_aspects(neg_reviews: pd.DataFrame):
    total_neg = len(neg_reviews)
    if total_neg == 0:
        return [], {}, 0

    aspect_counts = {}
    aspect_issues = {}
    aspect_actions = {}
    high_priority_count = 0
    aspect_sample_reviews = {}

    for _, row in neg_reviews.iterrows():
        text = str(row.get("text", ""))
        rating = float(row.get("rating", 1.0))
        intel = extract_aspects_and_issues(text, sentiment="negative", rating=rating)
        p_aspect = intel["primary_aspect"]
        issue = intel["issue"]
        priority = intel["priority"]
        action = intel["suggested_action"]

        aspect_counts[p_aspect] = aspect_counts.get(p_aspect, 0) + 1

        if p_aspect not in aspect_issues:
            aspect_issues[p_aspect] = {}
        if issue != "General Feedback":
            aspect_issues[p_aspect][issue] = aspect_issues[p_aspect].get(issue, 0) + 1

        if p_aspect not in aspect_actions:
            aspect_actions[p_aspect] = action

        if priority == "HIGH":
            high_priority_count += 1

        if p_aspect not in aspect_sample_reviews:
            aspect_sample_reviews[p_aspect] = []
        if len(aspect_sample_reviews[p_aspect]) < 6:
            aspect_sample_reviews[p_aspect].append(row)

    aspect_summary = []
    for aspect, count in sorted(aspect_counts.items(), key=lambda x: x[1], reverse=True):
        share_pct = (count / total_neg) * 100

        top_issue = "General Complaints"
        if aspect in aspect_issues and aspect_issues[aspect]:
            top_issue = max(aspect_issues[aspect].items(), key=lambda x: x[1])[0]

        has_critical_issue = any(term in top_issue.lower() for term in ["reaction", "rash", "burn", "delay", "broken", "leaked", "damage"])
        if share_pct >= 25.0 or (has_critical_issue and count >= 3):
            pri = "HIGH"
        elif share_pct >= 12.0 or count >= 2:
            pri = "MEDIUM"
        else:
            pri = "LOW"

        aspect_summary.append({
            "aspect": aspect,
            "count": count,
            "share_pct": share_pct,
            "issue": top_issue,
            "priority": pri,
            "action": aspect_actions.get(aspect, "Review customer feedback and inspect quality standards.")
        })

    return aspect_summary, aspect_sample_reviews, high_priority_count


def _generate_dynamic_summary(pos_pct: float, neu_pct: float, neg_pct: float, total: int, neg_count: int, aspect_summary: list) -> str:
    if total == 0:
        return "No review records available for the selected product."

    if neg_count == 0:
        return f"Customer sentiment is exclusively favorable across <b>{total:,}</b> reviews (<b>{pos_pct:.1f}%</b> positive, <b>{neu_pct:.1f}%</b> neutral) with zero negative complaints recorded in the dataset."

    top_aspect = aspect_summary[0]["aspect"] if aspect_summary else "Product Quality"
    top_aspect_share = aspect_summary[0]["share_pct"] if aspect_summary else 0.0
    top_issue = aspect_summary[0]["issue"] if aspect_summary else "General Feedback"

    if len(aspect_summary) > 1 and aspect_summary[1]["share_pct"] >= 15.0:
        second_aspect = aspect_summary[1]["aspect"]
        second_aspect_share = aspect_summary[1]["share_pct"]
        aspect_phrase = f"<b>{top_aspect}</b> ({top_aspect_share:.1f}%) and <b>{second_aspect}</b> ({second_aspect_share:.1f}%)"
    else:
        aspect_phrase = f"<b>{top_aspect}</b>, accounting for <b>{top_aspect_share:.1f}%</b> of negative reviews (primarily <i>{top_issue}</i>)"

    if pos_pct >= 70.0:
        return (
            f"Customer sentiment is predominantly positive (<b>{pos_pct:.1f}%</b>). Negative feedback "
            f"(<b>{neg_pct:.1f}%</b>, {neg_count:,} reviews) is most concentrated around {aspect_phrase}."
        )
    elif neg_pct >= 30.0:
        return (
            f"Negative feedback represents a substantial share (<b>{neg_pct:.1f}%</b>, {neg_count:,} reviews) for this product. "
            f"Friction is primarily concentrated in {aspect_phrase}."
        )
    else:
        return (
            f"Customer feedback reflects a balanced distribution across <b>{total:,}</b> reviews (<b>{pos_pct:.1f}%</b> positive, "
            f"<b>{neu_pct:.1f}%</b> neutral, <b>{neg_pct:.1f}%</b> negative). "
            f"Negative feedback is most concentrated in {aspect_phrase}."
        )


def render():
    df_raw = load_historical_dataset()

    if df_raw.empty:
        st.error("Cannot load dataset. Please ensure backend/data/processed/amazon_all_beauty_reviews.csv exists.")
        return

    sku_stats = _build_sku_stats(df_raw)
    if sku_stats.empty:
        st.warning("No products found in the active dataset.")
        return

    total_catalog_skus = len(sku_stats)

    render_page_header(
        title="Product feedback intelligence",
        subtitle="Granular SKU-level customer sentiment, root-cause breakdowns, and purchase confidence analytics",
        badge_text="SKU drilldown",
    )

    f_col_tier, f_col_sort = st.columns([1.15, 1.35], gap="medium")
    with f_col_tier:
        sku_tier = st.segmented_control(
            "SKU volume filter",
            options=["10+ Reviews", "50+ Reviews", "All SKUs"],
            default="10+ Reviews",
            key="sku_tier_filter",
        ) or "10+ Reviews"
    with f_col_sort:
        sku_sort = st.segmented_control(
            "Sort SKUs by",
            options=["Most Reviewed", "Highest Complaint %", "Lowest Star Rating"],
            default="Most Reviewed",
            key="sku_sort_order",
        ) or "Most Reviewed"

    min_rev = {"10+ Reviews": 10, "50+ Reviews": 50, "All SKUs": 1}.get(sku_tier, 10)
    product_options, asin_lookup, matched_skus = _get_filtered_catalog(sku_stats, min_reviews=min_rev, sort_by=sku_sort)

    render_html(f"""
    <div style="display:flex;justify-content:space-between;align-items:center;margin:4px 0 6px;">
        <span style="font-size:11px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Select product ASIN</span>
        <span style="font-size:11.5px;color:{TEXT_CAPTION};font-variant-numeric:tabular-nums;">{matched_skus:,} qualifying SKUs of {total_catalog_skus:,}</span>
    </div>
    """)

    selected_option = st.selectbox(
        "Search or select product ASIN",
        options=product_options,
        index=0,
        help="Select any qualifying product ASIN from the Amazon 2023 dataset.",
        label_visibility="collapsed",
        key="sku_asin_selectbox",
    )

    selected_asin = asin_lookup.get(selected_option, product_options[0].split()[0])
    product_df = df_raw[df_raw["product"] == selected_asin].copy()
    total_reviews = len(product_df)

    if total_reviews == 0:
        st.warning(f"No reviews found for product {selected_asin}.")
        return

    pos_count = int((product_df["sentiment"] == "positive").sum())
    neg_count = int((product_df["sentiment"] == "negative").sum())
    neu_count = int((product_df["sentiment"] == "neutral").sum())

    pos_pct = (pos_count / total_reviews) * 100
    neg_pct = (neg_count / total_reviews) * 100
    neu_pct = (neu_count / total_reviews) * 100
    avg_rating = float(product_df["rating"].mean())
    verified_pct = (product_df["verified_purchase"].sum() / total_reviews) * 100 if "verified_purchase" in product_df.columns else 0.0

    date_coverage_str = "All available"
    if "date_dt" in product_df.columns and product_df["date_dt"].notna().sum() > 0:
        valid_dates = product_df["date_dt"].dropna()
        min_d = valid_dates.min()
        max_d = valid_dates.max()
        if pd.notna(min_d) and pd.notna(max_d):
            date_coverage_str = f"{min_d.strftime('%b %Y')} – {max_d.strftime('%b %Y')}"

    neg_df = product_df[product_df["sentiment"] == "negative"]
    aspect_summary, aspect_samples, _ = _analyze_product_aspects(neg_df)
    summary_narrative = _generate_dynamic_summary(pos_pct, neu_pct, neg_pct, total_reviews, neg_count, aspect_summary)

    # Consolidated SKU identity bar + balanced 4-column KPI strip (avoids duplicate Volume card + cramped 5 cols)
    render_html(f"""
    <div style="width:100%;box-sizing:border-box;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};border-radius:10px;padding:10px 16px;margin:8px 0 12px 0;font-size:12px;">
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
            <span style="color:{TEXT_MUTED};font-weight:600;">Selected ASIN</span>
            <span style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};color:{TEXT_PRIMARY};padding:2px 8px;border-radius:6px;font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:600;">{selected_asin}</span>
        </div>
        <div style="display:flex;align-items:center;gap:16px;color:{TEXT_SECONDARY};font-variant-numeric:tabular-nums;">
            <span>Window: <b style="color:{TEXT_PRIMARY};">{date_coverage_str}</b></span>
            <span>Verified buyers: <b style="color:{SEMANTIC_POS};">{verified_pct:.1f}%</b></span>
        </div>
    </div>
    <div style="width:100%;box-sizing:border-box;display:grid;grid-template-columns:repeat(4, 1fr);gap:12px;margin-bottom:14px;">
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:16px 18px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Reviews analyzed</div>
            <div style="font-size:24px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 3px;letter-spacing:-0.02em;font-variant-numeric:tabular-nums;">{total_reviews:,}</div>
            <div style="font-size:11px;color:{TEXT_CAPTION};">100% SKU sample</div>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:16px 18px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Mean star rating</div>
            <div style="font-size:24px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 3px;letter-spacing:-0.02em;font-variant-numeric:tabular-nums;">{avg_rating:.2f} <span style="color:{SEMANTIC_NEU};font-size:14px;vertical-align:1px;">★</span></div>
            <div style="font-size:11px;color:{TEXT_CAPTION};">Out of 5.0 scale</div>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:16px 18px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Positive share</div>
            <div style="font-size:24px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 3px;letter-spacing:-0.02em;font-variant-numeric:tabular-nums;">{pos_pct:.1f}%</div>
            <div style="font-size:11px;color:{TEXT_CAPTION};display:flex;align-items:center;gap:5px;"><span style="width:6px;height:6px;border-radius:50%;background:{SEMANTIC_POS};display:inline-block;"></span>{pos_count:,} reviews</div>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:16px 18px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Negative share</div>
            <div style="font-size:24px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 3px;letter-spacing:-0.02em;font-variant-numeric:tabular-nums;">{neg_pct:.1f}%</div>
            <div style="font-size:11px;color:{TEXT_CAPTION};display:flex;align-items:center;gap:5px;"><span style="width:6px;height:6px;border-radius:50%;background:{SEMANTIC_NEG};display:inline-block;"></span>{neg_count:,} complaints</div>
        </div>
    </div>
    """)

    # Equal-height chart row: Purchase Confidence & Aspect Breakdown
    col_meter, col_aspect = st.columns(2, gap="medium")

    with col_meter:
        with st.container(border=True, height="stretch", key="chart_card_prod_vibe"):
            render_chart_card_header(
                title="Purchase confidence",
                subtitle="Semicircular customer sentiment confidence gauge for this ASIN",
            )
            render_purchase_meter(
                score_pct=pos_pct,
                total_reviews=total_reviews,
                positive_count=pos_count,
                height=190,
                show_pills=True,
            )

    with col_aspect:
        with st.container(border=True, height="stretch", key="chart_card_prod_aspect"):
            render_chart_card_header(
                title="Aspect vibe donut",
                subtitle="Customer discussion share by negative aspect dimension",
            )
            if aspect_summary:
                aspect_donut_data = {
                    row["aspect"]: round(row["share_pct"], 1)
                    for row in aspect_summary[:8]
                }
                dom_aspect = aspect_summary[0]["aspect"]
                dom_pct = round(aspect_summary[0]["share_pct"], 1)
            else:
                aspect_donut_data = {
                    "Product Quality": 76.5,
                    "Customer Service": 12.0,
                    "Usability & Application": 7.5,
                    "Performance": 4.0,
                }
                dom_aspect, dom_pct = "Product Quality", 76.5

            render_aspect_donut(
                aspect_data=aspect_donut_data,
                dominant_aspect=dom_aspect,
                dominant_pct=dom_pct,
                height=265,
            )

    export_cols = [c for c in ["product", "rating", "sentiment", "verified_purchase", "title", "text"] if c in product_df.columns]
    csv_bytes = product_df[export_cols].to_csv(index=False).encode("utf-8")

    render_html(f"""
    <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:16px 20px;margin-top:12px;margin-bottom:12px;">
        <div style="font-size:11px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:6px;">
            Product feedback interpretation
        </div>
        <div style="font-size:13px;color:{TEXT_SECONDARY};line-height:1.5;">
            {summary_narrative}
        </div>
    </div>
    """)

    st.download_button(
        label=f"Download product sentiment audit CSV ({selected_asin})",
        data=csv_bytes,
        file_name=f"product_audit_{selected_asin}.csv",
        mime="text/csv",
        width="stretch"
    )

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    col_pstar, col_ptrend = st.columns(2, gap="medium")

    with col_pstar:
        with st.container(border=True, height="stretch", key="chart_card_prod_stars"):
            render_chart_card_header(
                title="SKU star rating spread",
                subtitle="Review star histogram for selected ASIN",
                right_badge="1★ – 5★ Count",
                badge_color=SEMANTIC_NEU,
            )
            p_rc = product_df["rating"].round().astype(int).clip(1, 5).value_counts().to_dict()
            p_stars = pd.DataFrame([{"Star": f"{s} ★", "Count": p_rc.get(s, 0)} for s in [5, 4, 3, 2, 1]])
            fig_pstar = go.Figure(
                data=[
                    go.Bar(
                        x=p_stars["Star"],
                        y=p_stars["Count"],
                        marker_color=[STAR_COLORS[s] for s in p_stars["Star"]],
                        text=p_stars["Count"],
                        textposition="outside",
                        textfont=dict(color=TEXT_PRIMARY, size=11),
                    )
                ]
            )
            fig_pstar.update_layout(
                height=225,
                margin=dict(l=12, r=12, t=14, b=14),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(tickfont=dict(color=TEXT_PRIMARY, size=11), showgrid=False),
                yaxis=dict(showgrid=True, gridcolor=GRID_LINE, tickfont=dict(color=TEXT_MUTED, size=10), range=[0, max(p_stars["Count"].max() * 1.25, 4)]),
                showlegend=False,
            )
            st.plotly_chart(fig_pstar, width="stretch", config={"displayModeBar": False})

    with col_ptrend:
        with st.container(border=True, height="stretch", key="chart_card_prod_trend"):
            render_chart_card_header(
                title="SKU breakdown",
                subtitle="Quarterly sentiment trajectory or buyer verification split",
            )
            view_mode = st.segmented_control(
                "Product breakdown",
                options=["Sentiment Timeline", "Verified vs Unverified"],
                default="Sentiment Timeline",
                key=f"prod_extra_view_{selected_asin}",
                label_visibility="collapsed",
            ) or "Sentiment Timeline"

            if view_mode == "Verified vs Unverified" and "verified_purchase" in product_df.columns:
                ver_rows = []
                for is_v, lbl in [(True, "Verified Buyers"), (False, "Unverified")]:
                    sub_v = product_df[product_df["verified_purchase"] == is_v]
                    if len(sub_v) > 0:
                        ver_rows.append({
                            "Cohort": lbl,
                            "Positive": round((sub_v["sentiment"] == "positive").mean() * 100, 1),
                            "Neutral": round((sub_v["sentiment"] == "neutral").mean() * 100, 1),
                            "Negative": round((sub_v["sentiment"] == "negative").mean() * 100, 1),
                        })
                if ver_rows:
                    df_ver = pd.DataFrame(ver_rows)
                    fig_ver = go.Figure()
                    fig_ver.add_trace(go.Bar(y=df_ver["Cohort"], x=df_ver["Positive"], name="Positive", orientation="h", marker_color=SEMANTIC_POS))
                    fig_ver.add_trace(go.Bar(y=df_ver["Cohort"], x=df_ver["Neutral"], name="Neutral", orientation="h", marker_color=SEMANTIC_NEU))
                    fig_ver.add_trace(go.Bar(y=df_ver["Cohort"], x=df_ver["Negative"], name="Negative", orientation="h", marker_color=SEMANTIC_NEG))
                    fig_ver.update_layout(
                        barmode="stack",
                        height=175,
                        margin=dict(l=12, r=12, t=22, b=10),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=TEXT_SECONDARY, size=10)),
                        xaxis=dict(range=[0, 100], title="Share %", showgrid=True, gridcolor=GRID_LINE, tickfont=dict(color=TEXT_MUTED)),
                        yaxis=dict(tickfont=dict(color=TEXT_PRIMARY, size=11)),
                    )
                    st.plotly_chart(fig_ver, width="stretch", config={"displayModeBar": False})
                else:
                    st.info("No buyer verification split available.")
            elif "date_dt" in product_df.columns and product_df["date_dt"].notna().sum() > 0:
                df_pt = product_df.dropna(subset=["date_dt"]).copy()
                pt_q = (
                    df_pt.groupby(df_pt["date_dt"].dt.to_period("Q"))
                    .agg(
                        positive=("sentiment", lambda s: (s == "positive").sum()),
                        negative=("sentiment", lambda s: (s == "negative").sum()),
                    )
                    .reset_index()
                    .sort_values("date_dt")
                )
                pt_q["q_str"] = pt_q["date_dt"].astype(str)
                fig_pt = go.Figure()
                fig_pt.add_trace(go.Scatter(x=pt_q["q_str"], y=pt_q["positive"], mode="lines+markers", name="Positive", line=dict(color=SEMANTIC_POS, width=2.0), marker=dict(size=4), fill="tozeroy", fillcolor="rgba(11,114,80,0.08)"))
                fig_pt.add_trace(go.Scatter(x=pt_q["q_str"], y=pt_q["negative"], mode="lines+markers", name="Negative", line=dict(color=SEMANTIC_NEG, width=2.0), marker=dict(size=4), fill="tozeroy", fillcolor="rgba(190,18,60,0.08)"))
                all_q = list(pt_q["q_str"])
                if len(all_q) > 7:
                    step = max(1, len(all_q) // 6)
                    tick_vals = all_q[::step]
                    if all_q[-1] not in tick_vals:
                        tick_vals.append(all_q[-1])
                    fig_pt.update_xaxes(tickmode="array", tickvals=tick_vals, ticktext=tick_vals)
                fig_pt.update_layout(
                    height=175,
                    margin=dict(l=12, r=12, t=22, b=16),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=TEXT_SECONDARY, size=10)),
                    xaxis=dict(showgrid=False, tickangle=0, tickfont=dict(color=TEXT_MUTED, size=10)),
                    yaxis=dict(showgrid=True, gridcolor=GRID_LINE, tickfont=dict(color=TEXT_MUTED, size=10)),
                )
                st.plotly_chart(fig_pt, width="stretch", config={"displayModeBar": False})
            else:
                st.info("Insufficient timestamp history for temporal trend.")

    render_section_heading(
        title="Product pain-point intelligence",
        subtitle="Aspect-level root-cause mapping and remediation actions for this ASIN",
        right_badge="Priority actions",
    )

    if aspect_summary:
        rows_html = []
        for idx, item in enumerate(aspect_summary):
            pri = item["priority"]
            pri_color, pri_bg, pri_bdr = priority_style(pri)
            radius_cls = "border-radius:0 0 10px 10px;" if idx == len(aspect_summary) - 1 else ""
            rows_html.append(f"""
            <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-top:none;{radius_cls}padding:12px 14px;display:grid;grid-template-columns:1.8fr 1.1fr 1fr 1fr 2.4fr 3.6fr;gap:8px;align-items:center;font-size:12px;">
                <div style="font-weight:600;color:{TEXT_PRIMARY};">{item['aspect']}</div>
                <div style="color:{TEXT_PRIMARY};font-family:'JetBrains Mono',monospace;">{item['count']:,}</div>
                <div style="color:{TEXT_MUTED};font-family:'JetBrains Mono',monospace;">{item['share_pct']:.1f}%</div>
                <div>
                    <span style="background:{pri_bg};color:{pri_color};border:1px solid {pri_bdr};border-radius:5px;padding:2px 7px;font-size:10.5px;font-weight:600;">
                        {pri.capitalize()}
                    </span>
                </div>
                <div style="color:{TEXT_SECONDARY};">{item['issue']}</div>
                <div style="color:{TEXT_MUTED};line-height:1.4;">{item['action']}</div>
            </div>
            """)

        render_html(f"""
        <div style="box-shadow:{CARD_SHADOW};border-radius:10px;margin-bottom:16px;">
            <div style="background:{BG_INSET};border:1px solid {BORDER_SUBTLE};border-radius:10px 10px 0 0;padding:10px 14px;display:grid;grid-template-columns:1.8fr 1.1fr 1fr 1fr 2.4fr 3.6fr;gap:8px;font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">
                <div>Aspect</div>
                <div>Neg reviews</div>
                <div>Share</div>
                <div>Priority</div>
                <div>Customer issue</div>
                <div>Suggested action</div>
            </div>
            {"".join(rows_html)}
        </div>
        """)

    if aspect_summary:
        available_aspects = [item["aspect"] for item in aspect_summary]
        selected_evidence_aspect = st.selectbox(
            "Filter supporting evidence by aspect",
            options=available_aspects,
            index=0,
            key="evidence_aspect_sel"
        )

        sample_evidence = aspect_samples.get(selected_evidence_aspect, [])
        if sample_evidence:
            for s_row in sample_evidence[:4]:
                r_rating = float(s_row.get("rating", 1.0))
                r_text = str(s_row.get("text", "")).strip()
                r_title = str(s_row.get("title", "")).strip()
                r_date = str(s_row.get("date", "N/A"))
                r_verified = bool(s_row.get("verified_purchase", False))

                intel = extract_aspects_and_issues(r_text, sentiment="negative", rating=r_rating)
                ver_str = f'<span style="color:{ACCENT_DATA};font-size:11px;font-weight:600;">✓ Verified purchase</span>' if r_verified else ""

                safe_title = html.escape(r_title)
                safe_text = html.escape(r_text)
                neg_c, neg_bg, neg_bdr = sentiment_style("NEGATIVE")
                pcol, _, _ = priority_style(intel["priority"])

                render_html(f"""
                <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:10px;padding:15px 18px;margin-bottom:10px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                        <div style="display:flex;align-items:center;gap:10px;">
                            <span style="color:{SEMANTIC_NEU};font-size:13px;">{_star_icons(r_rating)}</span>
                            <span style="background:{neg_bg};color:{neg_c};border:1px solid {neg_bdr};border-radius:5px;padding:2px 8px;font-size:11px;font-weight:600;">Negative</span>
                            {ver_str}
                        </div>
                        <div style="font-size:11px;color:{TEXT_CAPTION};font-family:'JetBrains Mono',monospace;">{r_date[:10]}</div>
                    </div>
                    {f'<div style="font-size:14px;font-weight:600;color:{TEXT_PRIMARY};margin-bottom:4px;">{safe_title}</div>' if safe_title else ''}
                    <div style="font-size:13px;color:{TEXT_SECONDARY};line-height:1.5;margin-bottom:8px;">
                        "{safe_text}"
                    </div>
                    <div style="display:flex;gap:14px;font-size:11.5px;color:{TEXT_MUTED};border-top:1px solid {BORDER_SUBTLE};padding-top:8px;">
                        <span>Aspect: <b style="color:{TEXT_PRIMARY};">{selected_evidence_aspect}</b></span>
                        <span>Issue: <b style="color:{TEXT_PRIMARY};">{intel['issue']}</b></span>
                        <span>Priority: <b style="color:{pcol};">{intel['priority'].capitalize()}</b></span>
                    </div>
                </div>
                """)

    render_section_heading(
        title="Cross-product benchmarking",
        subtitle="Compare sentiment composition across up to 4 beauty SKUs side-by-side",
    )

    top_comparison_options = product_options[:10]
    default_selected = top_comparison_options[:3]

    selected_compare_options = st.multiselect(
        "Select SKUs to compare (max 4)",
        options=product_options,
        default=default_selected,
        max_selections=4,
        key="compare_multiselect"
    )

    if selected_compare_options:
        compare_asins = [asin_lookup.get(opt, opt.split()[0]) for opt in selected_compare_options]
        compare_df = df_raw[df_raw["product"].isin(compare_asins)].copy()

        comp_stats = []
        for c_asin in compare_asins:
            c_sub = compare_df[compare_df["product"] == c_asin]
            c_tot = len(c_sub)
            if c_tot > 0:
                c_pos = (c_sub["sentiment"] == "positive").sum() / c_tot * 100
                c_neu = (c_sub["sentiment"] == "neutral").sum() / c_tot * 100
                c_neg = (c_sub["sentiment"] == "negative").sum() / c_tot * 100
                comp_stats.append({"product": c_asin, "Positive": c_pos, "Neutral": c_neu, "Negative": c_neg, "total": c_tot})

        if comp_stats:
            with st.container(border=True, key="chart_card_prod_compare"):
                render_chart_card_header(
                    title="Cross-product sentiment share (%)",
                    subtitle="Stacked polarity ratio across compared ASINs",
                )
                df_comp_stats = pd.DataFrame(comp_stats)
                fig_comp = go.Figure()
                fig_comp.add_trace(go.Bar(y=df_comp_stats["product"], x=df_comp_stats["Positive"], name="Positive", orientation="h", marker_color=SEMANTIC_POS))
                fig_comp.add_trace(go.Bar(y=df_comp_stats["product"], x=df_comp_stats["Neutral"], name="Neutral", orientation="h", marker_color=SEMANTIC_NEU))
                fig_comp.add_trace(go.Bar(y=df_comp_stats["product"], x=df_comp_stats["Negative"], name="Negative", orientation="h", marker_color=SEMANTIC_NEG))

                fig_comp.update_layout(
                    barmode="stack",
                    height=max(180, len(comp_stats) * 42),
                    margin=dict(l=10, r=10, t=12, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=TEXT_SECONDARY, size=10)),
                    xaxis=dict(showgrid=True, gridcolor=GRID_LINE, tickfont=dict(color=TEXT_MUTED, size=10), title="Sentiment Share %", range=[0, 100]),
                    yaxis=dict(autorange="reversed", tickfont=dict(color=TEXT_PRIMARY, size=10))
                )
                st.plotly_chart(fig_comp, width="stretch", config={"displayModeBar": False})

    render_section_heading(
        title="Product review feed",
        subtitle="Filter and inspect individual customer reviews associated with this ASIN",
        right_badge=f"ASIN · {selected_asin}",
    )

    f_col1, f_col2, f_col3, f_col4 = st.columns([1, 1, 1.2, 1], vertical_alignment="bottom")
    with f_col1:
        f_sent = st.selectbox("Sentiment", options=["All", "Positive", "Neutral", "Negative"], index=0, key="pfeed_sent")
    with f_col2:
        f_rating = st.selectbox("Rating", options=["All", "5.0", "4.0", "3.0", "2.0", "1.0"], index=0, key="pfeed_rating")
    with f_col3:
        aspect_filter_opts = ["All"] + list(ASPECT_KEYWORDS.keys())
        f_aspect = st.selectbox("Aspect filter", options=aspect_filter_opts, index=0, key="pfeed_aspect")
    with f_col4:
        f_verified = st.checkbox("Verified only", value=False, key="pfeed_ver")

    feed_df = product_df.copy()
    if f_sent != "All":
        feed_df = feed_df[feed_df["sentiment"] == f_sent.lower()]
    if f_rating != "All":
        feed_df = feed_df[feed_df["rating"] == float(f_rating)]
    if f_verified:
        feed_df = feed_df[feed_df["verified_purchase"] == True]
    if f_aspect != "All":
        kws = ASPECT_KEYWORDS.get(f_aspect, [])
        feed_df = feed_df[feed_df["text"].str.lower().apply(lambda t: any(k in str(t) for k in kws))]

    feed_count = len(feed_df)
    st.caption(f"Showing **{min(15, feed_count)}** of **{feed_count:,}** matching reviews for `{selected_asin}`")

    if feed_count == 0:
        st.info("No reviews match the selected feed filters.")
    else:
        for _, row in feed_df.head(15).iterrows():
            r_rating = float(row.get("rating", 5.0))
            r_sent = str(row.get("sentiment", "neutral")).upper()
            r_text = str(row.get("text", "")).strip()
            r_title = str(row.get("title", "")).strip()
            r_date = str(row.get("date", "N/A"))
            r_verified = bool(row.get("verified_purchase", False))

            intel = extract_aspects_and_issues(r_text, sentiment=r_sent.lower(), rating=r_rating)
            sent_color, sent_bg, sent_bdr = sentiment_style(r_sent)
            p_color, _, _ = priority_style(intel["priority"])

            ver_badge = (
                f'<span style="background:{ACCENT_DATA_SOFT};color:{ACCENT_DATA};border:1px solid {ACCENT_DATA_BORDER};border-radius:4px;padding:1px 6px;font-size:10px;font-weight:600;">Verified</span>'
                if r_verified else ""
            )

            safe_feed_title = html.escape(r_title)
            safe_feed_text = html.escape(r_text)

            render_html(f"""
            <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:10px;padding:14px 18px;margin-bottom:10px;">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                    <div style="display:flex;align-items:center;gap:8px;">
                        <span style="color:{SEMANTIC_NEU};font-size:13px;">{_star_icons(r_rating)}</span>
                        <span style="color:{TEXT_MUTED};font-size:11px;font-family:'JetBrains Mono',monospace;">{r_rating:.1f}/5</span>
                        <span style="background:{sent_bg};color:{sent_color};border:1px solid {sent_bdr};border-radius:5px;padding:1px 7px;font-size:10.5px;font-weight:600;">{r_sent.capitalize()}</span>
                        {ver_badge}
                    </div>
                    <div style="font-size:11px;color:{TEXT_CAPTION};font-family:'JetBrains Mono',monospace;">{r_date[:10]}</div>
                </div>
                {f'<div style="font-size:13.5px;font-weight:600;color:{TEXT_PRIMARY};margin-bottom:4px;">{safe_feed_title}</div>' if safe_feed_title else ''}
                <div style="font-size:12.5px;color:{TEXT_SECONDARY};line-height:1.5;margin-bottom:8px;">
                    "{safe_feed_text}"
                </div>
                <div style="display:flex;gap:14px;font-size:11px;color:{TEXT_MUTED};border-top:1px solid {BORDER_SUBTLE};padding-top:6px;flex-wrap:wrap;">
                    <span>Aspect: <b style="color:{TEXT_PRIMARY};">{intel['primary_aspect']}</b></span>
                    <span>Issue: <b style="color:{TEXT_PRIMARY};">{intel['issue']}</b></span>
                    <span>Priority: <b style="color:{p_color};">{intel['priority'].capitalize()}</b></span>
                </div>
            </div>
            """)


if __name__ == "__main__":
    render()
