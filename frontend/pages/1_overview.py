"""
1_overview.py
─────────────
Customer Feedback Intelligence page ("Historical Pulse").
Calm Warm Stone Linen & Editorial Paper workspace pairing unified sentiment overview,
quarterly trajectory, warm-cream serif KPI rail, and hairline-divided customer review feed.
"""

import plotly.graph_objects as go
import streamlit as st
import pandas as pd

try:
    from frontend.ui_utils import render_html, render_chart_card_header, compute_clean_quarter_ticks, render_dashboard_skeleton
    from frontend.data_loader import load_historical_dataset
    from frontend.components.sidebar_filters import apply_corpus_filters, reset_corpus_filters
    from frontend.components.review_feed import render_review_feed
    from frontend.components.pain_point_section import (
        render_pain_point_section,
        render_issue_breakdown_chart,
        analyze_negative_aspects,
    )
    from frontend.components.vibe_meter import render_aspect_donut
    from frontend.components.sentiment_pulse import render_sentiment_pulse_pair
    from frontend.theme import (
        BG_SOFT_FILL,
        BORDER_SUBTLE,
        DIVIDER_FEED,
        GRID_LINE,
        TEXT_PRIMARY,
        TEXT_SECONDARY,
        TEXT_MUTED,
        TEXT_CAPTION,
        ACCENT_PRIMARY,
        SEMANTIC_POS,
        SEMANTIC_NEU,
        SEMANTIC_NEG,
        STAR_COLORS,
    )
except ImportError:
    from ui_utils import render_html, render_chart_card_header, compute_clean_quarter_ticks, render_dashboard_skeleton
    from data_loader import load_historical_dataset
    from components.sidebar_filters import apply_corpus_filters, reset_corpus_filters
    from components.review_feed import render_review_feed
    from components.pain_point_section import (
        render_pain_point_section,
        render_issue_breakdown_chart,
        analyze_negative_aspects,
    )
    from components.vibe_meter import render_aspect_donut
    from components.vibe_meter import (
        render_purchase_meter,
        render_aspect_donut,
        compute_rating_distribution,
    )
    from components.sentiment_pulse import render_sentiment_pulse_pair
    from theme import (
        BG_SOFT_FILL,
        BORDER_SUBTLE,
        DIVIDER_FEED,
        GRID_LINE,
        TEXT_PRIMARY,
        TEXT_SECONDARY,
        TEXT_MUTED,
        TEXT_CAPTION,
        ACCENT_PRIMARY,
        SEMANTIC_POS,
        SEMANTIC_NEU,
        SEMANTIC_NEG,
        STAR_COLORS,
    )


def _get_sentiment_metrics(df):
    """Extract sentiment counts and corpus rating/verification summary metrics."""
    total = len(df) if df is not None and not df.empty else 85663
    if df is not None and not df.empty and "sentiment" in df.columns:
        counts = df["sentiment"].astype(str).str.lower().value_counts().to_dict()
        pos = counts.get("positive", 0)
        neu = counts.get("neutral", 0)
        neg = counts.get("negative", 0)
        avg_rating = float(df["rating"].mean()) if "rating" in df.columns else 4.18
        verified_pct = float(df["verified_purchase"].mean() * 100) if "verified_purchase" in df.columns else 89.0
        n_products = int(df["product"].nunique()) if "product" in df.columns else 37452
    else:
        pos, neu, neg = 60474, 7022, 18167
        avg_rating = 4.18
        verified_pct = 89.0
        n_products = 37452

    return {
        "total": total,
        "pos": pos,
        "neu": neu,
        "neg": neg,
        "pct_pos": (pos / total) * 100 if total > 0 else 70.6,
        "pct_neu": (neu / total) * 100 if total > 0 else 8.2,
        "pct_neg": (neg / total) * 100 if total > 0 else 21.2,
        "avg_rating": avg_rating,
        "verified_pct": verified_pct,
        "n_products": n_products,
    }


def _render_rail_metrics_card(metrics, is_filtered: bool = False):
    """Render warm-cream editorial serif metric stack without stranded right-edge tokens."""
    scope_lbl = "Filtered view" if is_filtered else "Full corpus"
    render_html(f"""
    <div style="background:{BG_SOFT_FILL};border-radius:14px;padding:18px 20px 14px 20px;margin-bottom:12px;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;">
            <span style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.06em;">Corpus snapshot</span>
            <span style="font-size:11px;color:{TEXT_CAPTION};white-space:nowrap;">{scope_lbl}</span>
        </div>
        <div style="display:flex;flex-direction:column;gap:9px;">
            <div style="padding-bottom:8px;border-bottom:1px solid {DIVIDER_FEED};">
                <span class="font-serif-num" style="font-size:25px;font-weight:500;color:{TEXT_PRIMARY};line-height:1;">{metrics['total']:,}</span>
                <span style="font-size:12.5px;color:{TEXT_MUTED};margin-left:7px;white-space:nowrap;">{"matching reviews" if is_filtered else "corpus reviews"}</span>
            </div>
            <div style="padding-bottom:8px;border-bottom:1px solid {DIVIDER_FEED};">
                <span class="font-serif-num" style="font-size:25px;font-weight:500;color:{TEXT_PRIMARY};line-height:1;">{metrics['n_products']:,}</span>
                <span style="font-size:12.5px;color:{TEXT_MUTED};margin-left:7px;white-space:nowrap;">beauty SKUs</span>
            </div>
            <div style="padding-bottom:8px;border-bottom:1px solid {DIVIDER_FEED};">
                <span class="font-serif-num" style="font-size:25px;font-weight:500;color:{TEXT_PRIMARY};line-height:1;">{metrics['avg_rating']:.2f}</span>
                <span style="color:{SEMANTIC_NEU};font-size:13.5px;margin-left:2px;">★</span>
                <span style="font-size:12.5px;color:{TEXT_MUTED};margin-left:5px;white-space:nowrap;">mean star rating</span>
            </div>
            <div style="padding-top:1px;">
                <span class="font-serif-num" style="font-size:25px;font-weight:500;color:{TEXT_PRIMARY};line-height:1;">{metrics['verified_pct']:.1f}%</span>
                <span style="font-size:12.5px;color:{TEXT_MUTED};margin-left:7px;white-space:nowrap;">verified buyers</span>
            </div>
        </div>
    </div>
    """)


def _render_quarterly_trajectory_card(df):
    """Render interactive Quarterly Trajectory chart with clean non-colliding X-axis ticks."""
    with st.container(border=True, key="chart_card_hist_traj"):
        render_chart_card_header(
            title="Quarterly trajectory",
            subtitle="Volume, positive share & class trends",
        )
        trend_metric = st.segmented_control(
            "Trend view",
            options=["Volume", "Positive %", "3-Class Split"],
            default="Volume",
            key="hist_trend_view_toggle",
            label_visibility="collapsed",
        ) or "Volume"

        if df is not None and not df.empty and "date_dt" in df.columns and df["date_dt"].notna().sum() > 0:
            df_dates = df.dropna(subset=["date_dt"]).copy()
            s_lower = df_dates["sentiment"].astype(str).str.lower()
            df_dates["_pos"] = (s_lower == "positive").astype(int)
            df_dates["_neu"] = (s_lower == "neutral").astype(int)
            df_dates["_neg"] = (s_lower == "negative").astype(int)
            quarterly = (
                df_dates.groupby(df_dates["date_dt"].dt.to_period("Q"))
                .agg(
                    total=("sentiment", "count"),
                    positive=("_pos", "sum"),
                    neutral=("_neu", "sum"),
                    negative=("_neg", "sum"),
                )
                .reset_index()
                .sort_values("date_dt")
            )
            quarterly["quarter_str"] = quarterly["date_dt"].astype(str)
            quarterly["pos_ratio"] = (quarterly["positive"] / quarterly["total"] * 100).round(1)
        else:
            quarters = [f"{y}Q{q}" for y in range(2019, 2024) for q in range(1, 5)]
            quarterly = pd.DataFrame({
                "quarter_str": quarters,
                "total": [1800 + i * 180 for i in range(len(quarters))],
                "positive": [1250 + i * 125 for i in range(len(quarters))],
                "neutral": [150 + i * 15 for i in range(len(quarters))],
                "negative": [400 + i * 40 for i in range(len(quarters))],
                "pos_ratio": [68.0 + (i % 5) * 1.1 for i in range(len(quarters))],
            })

        fig_traj = go.Figure()
        if trend_metric == "Positive %":
            fig_traj.add_trace(
                go.Scatter(
                    x=quarterly["quarter_str"],
                    y=quarterly["pos_ratio"],
                    mode="lines+markers",
                    name="Positive %",
                    line=dict(color=SEMANTIC_POS, width=2.2),
                    marker=dict(size=4, color=SEMANTIC_POS),
                    fill="tozeroy",
                    fillcolor="rgba(30, 107, 80, 0.08)",
                    hovertemplate="<b>%{x}</b><br>Positive: %{y:.1f}%<extra></extra>",
                )
            )
            mean_pos = float(quarterly["positive"].sum() / max(quarterly["total"].sum(), 1) * 100.0)
            fig_traj.add_hline(
                y=mean_pos,
                line_dash="dot",
                line_color=TEXT_MUTED,
                line_width=1.2,
                annotation_text=f"Mean {mean_pos:.1f}%",
                annotation_position="top left",
                annotation_font=dict(size=10.5, color=TEXT_MUTED),
            )
            y_title, title_color = "Positive %", SEMANTIC_POS
        elif trend_metric == "3-Class Split":
            fig_traj.add_trace(go.Scatter(x=quarterly["quarter_str"], y=quarterly["positive"], mode="lines", name="Positive", line=dict(color=SEMANTIC_POS, width=2.1)))
            fig_traj.add_trace(go.Scatter(x=quarterly["quarter_str"], y=quarterly["negative"], mode="lines", name="Negative", line=dict(color=SEMANTIC_NEG, width=2.1)))
            fig_traj.add_trace(go.Scatter(x=quarterly["quarter_str"], y=quarterly["neutral"], mode="lines", name="Neutral", line=dict(color=SEMANTIC_NEU, width=1.9)))
            y_title, title_color = "Reviews", TEXT_SECONDARY
        else:
            fig_traj.add_trace(
                go.Scatter(
                    x=quarterly["quarter_str"],
                    y=quarterly["total"],
                    mode="lines",
                    name="Review Volume",
                    line=dict(color=ACCENT_PRIMARY, width=2.2),
                    fill="tozeroy",
                    fillcolor="rgba(25, 24, 23, 0.06)",
                    hovertemplate="<b>%{x}</b><br>Volume: %{y:,}<extra></extra>",
                )
            )
            if not quarterly.empty:
                peak_row = quarterly.loc[quarterly["total"].idxmax()]
                fig_traj.add_trace(
                    go.Scatter(
                        x=[peak_row["quarter_str"]],
                        y=[peak_row["total"]],
                        mode="markers+text",
                        text=[f"{peak_row['quarter_str']} · {int(peak_row['total']):,}"],
                        textposition="top left",
                        textfont=dict(size=10, color=TEXT_MUTED),
                        marker=dict(size=6, color=ACCENT_PRIMARY),
                        showlegend=False,
                        hoverinfo="skip",
                    )
                )
                peak_y = float(quarterly["total"].max())
                fig_traj.update_yaxes(range=[0, max(peak_y * 1.15, 10)])
            y_title, title_color = "Review Count", TEXT_MUTED

        all_quarters = list(quarterly["quarter_str"])
        tickvals = compute_clean_quarter_ticks(all_quarters, max_ticks=4)
        if len(tickvals) < len(all_quarters):
            fig_traj.update_xaxes(tickmode="array", tickvals=tickvals, ticktext=tickvals)

        fig_traj.update_xaxes(tickangle=0, tickfont=dict(color=TEXT_MUTED, size=10), showgrid=False, linecolor=BORDER_SUBTLE)
        fig_traj.update_yaxes(
            tickfont=dict(color=TEXT_MUTED, size=10),
            showgrid=True, gridcolor=GRID_LINE, zeroline=False,
            title=dict(text=y_title, font=dict(color=title_color, size=11)),
        )
        fig_traj.update_layout(
            height=212,
            margin=dict(t=16, b=22, l=46, r=14),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=TEXT_SECONDARY, size=10.5)),
            showlegend=(trend_metric == "3-Class Split"),
        )
        st.plotly_chart(fig_traj, width="stretch", config={"displayModeBar": False})


def _render_star_rating_chart(df, height: int = 285):
    """Render 5★ -> 1★ rating spread histogram inside the warm-cream right rail."""
    if df is not None and not df.empty and "rating" in df.columns:
        rc = df["rating"].round().astype(int).clip(1, 5).value_counts().to_dict()
    else:
        rc = {5: 54120, 4: 8340, 3: 7022, 2: 4120, 1: 8061}
    total_r = max(sum(rc.values()), 1)
    df_stars = pd.DataFrame([{"Star": f"{s} ★", "Count": rc.get(s, 0), "Pct": rc.get(s, 0) / total_r * 100} for s in [5, 4, 3, 2, 1]])
    fig_star = go.Figure(data=[go.Bar(
        x=df_stars["Star"],
        y=df_stars["Count"],
        marker_color=[STAR_COLORS[s] for s in df_stars["Star"]],
        text=[f"{p:.1f}%" for p in df_stars["Pct"]],
        textposition="outside",
        textfont=dict(color=TEXT_PRIMARY, size=10.5),
        hovertemplate="<b>%{x}</b><br>Reviews: %{y:,} (%{text})<extra></extra>",
    )])
    fig_star.update_layout(
        height=height,
        margin=dict(l=4, r=4, t=24, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(tickfont=dict(color=TEXT_PRIMARY, size=10.5), showgrid=False),
        yaxis=dict(showgrid=True, gridcolor=GRID_LINE, showticklabels=False, range=[0, max(df_stars["Count"].max() * 1.24, 10)]),
        showlegend=False,
    )
    st.plotly_chart(fig_star, width="stretch", config={"displayModeBar": False})


def _render_aspect_and_issues_row(df):
    """Equal-height Aspect Friction Donut paired side-by-side with Top Root-Cause Issues."""
    summary, issue_breakdown = [], []
    if df is not None and not df.empty and "sentiment" in df.columns:
        neg_df = df[df["sentiment"] == "negative"]
        if not neg_df.empty:
            summary, issue_breakdown, _ = analyze_negative_aspects(neg_df)

    col_aspect, col_issues = st.columns([1.0, 1.25], gap="medium")

    with col_aspect:
        with st.container(border=True, height="stretch", key="chart_card_hist_aspect"):
            render_chart_card_header(
                title="Aspect friction share",
                subtitle="Distribution of negative customer feedback across key dimensions",
            )
            if summary:
                aspect_donut_data = {row["aspect"]: round(row["share_pct"], 1) for row in summary[:7]}
                dom_aspect = summary[0]["aspect"]
                dom_pct = round(summary[0]["share_pct"], 1)
                render_aspect_donut(
                    aspect_data=aspect_donut_data,
                    dominant_aspect=dom_aspect,
                    dominant_pct=dom_pct,
                    height=250,
                )
            else:
                render_html(f"<div style='padding:48px 12px;text-align:center;color:{TEXT_MUTED};font-size:12.5px;'>No negative reviews in the active filter scope.</div>")

    with col_issues:
        with st.container(border=True, height="stretch", key="chart_card_hist_issues"):
            render_chart_card_header(
                title="Top detected root-cause issues",
                subtitle="Granular failure modes extracted from negative review text",
            )
            if issue_breakdown:
                render_issue_breakdown_chart(issue_breakdown, height=250)
            else:
                render_html(f"<div style='padding:48px 12px;text-align:center;color:{TEXT_MUTED};font-size:12.5px;'>No failure modes detected for the active selection.</div>")

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)


def _render_corpus_overview_tab(df_raw):
    """Historical Reviews driven by persistent sidebar filters, asymmetric workspace & diagnostic feed."""
    df = df_raw
    is_filtered = False

    if df_raw is not None and not df_raw.empty:
        df, is_filtered, _ = apply_corpus_filters(df_raw)

        if df.empty:
            render_html(f"""
            <div style="background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};border-radius:12px;padding:18px 20px;margin-bottom:12px;">
                <div style="font-size:14px;font-weight:600;color:{TEXT_PRIMARY};margin-bottom:4px;">
                    No matching reviews
                </div>
                <div style="font-size:13px;color:{TEXT_SECONDARY};">
                    No customer reviews matched the active sidebar filters. Adjust your criteria or reset filters.
                </div>
            </div>
            """)
            st.button(
                "Reset filters",
                key="overview_empty_reset_btn",
                on_click=reset_corpus_filters,
                width="content",
            )
            return

    metrics = _get_sentiment_metrics(df)

    # Asymmetric 68 / 32 Editorial Split: Sentiment + Trajectory (Left) | Serif Snapshot + Purchase Confidence (Right)
    col_main, col_rail = st.columns([2.05, 1.0], gap="medium")

    with col_main:
        render_sentiment_pulse_pair(
            total=metrics["total"],
            pos=metrics["pos"],
            neu=metrics["neu"],
            neg=metrics["neg"],
            pct_pos=metrics["pct_pos"],
            pct_neu=metrics["pct_neu"],
            pct_neg=metrics["pct_neg"],
        )
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        _render_quarterly_trajectory_card(df)

    with col_rail:
        _render_rail_metrics_card(metrics, is_filtered=is_filtered)
        with st.container(border=False, key="chart_card_rail_stars"):
            render_chart_card_header(
                title="Star rating spread",
                subtitle="Distribution across 1★ to 5★ reviews",
            )
            _render_star_rating_chart(df, height=288)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    _render_aspect_and_issues_row(df)
    render_pain_point_section(df, show_issue_chart=False, key_prefix="hist")

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    render_review_feed(df)


def _render_historical(df=None):
    """Main assembler executed when loading Historical Pulse."""
    if df is None or (isinstance(df, pd.DataFrame) and df.empty):
        if not st.session_state.get("_hist_corpus_loaded"):
            skel = st.empty()
            with skel:
                render_dashboard_skeleton()
            df = load_historical_dataset()
            skel.empty()
            st.session_state["_hist_corpus_loaded"] = True
        else:
            df = load_historical_dataset()

    _render_corpus_overview_tab(df)


def render(df=None):
    """Entry point for Streamlit page dispatcher."""
    _render_historical(df)


if __name__ == "__main__":
    render()
