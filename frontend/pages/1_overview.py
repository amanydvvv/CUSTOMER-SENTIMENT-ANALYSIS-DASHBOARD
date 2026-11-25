"""
1_overview.py
─────────────
Customer Feedback Intelligence page ("Historical Pulse").
Single-view executive analytics inside unified Alabaster & Editorial Cobalt cards.
"""

import plotly.graph_objects as go
import streamlit as st
import pandas as pd

try:
    from frontend.ui_utils import render_html, render_page_header, render_chart_card_header
    from frontend.data_loader import load_historical_dataset, filter_dataset
    from frontend.components.review_feed import render_review_feed
    from frontend.components.pain_point_section import render_pain_point_section, analyze_negative_aspects
    from frontend.components.vibe_meter import render_purchase_meter, render_aspect_donut
    from frontend.components.mismatch_section import render_mismatch_section
    from frontend.components.sentiment_pulse import render_sentiment_pulse_pair
    from frontend.theme import (
        BG_CARD,
        BORDER_SUBTLE,
        GRID_LINE,
        CARD_SHADOW,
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
    from ui_utils import render_html, render_page_header, render_chart_card_header
    from data_loader import load_historical_dataset, filter_dataset
    from components.review_feed import render_review_feed
    from components.pain_point_section import render_pain_point_section, analyze_negative_aspects
    from components.vibe_meter import render_purchase_meter, render_aspect_donut
    from components.mismatch_section import render_mismatch_section
    from components.sentiment_pulse import render_sentiment_pulse_pair
    from theme import (
        BG_CARD,
        BORDER_SUBTLE,
        GRID_LINE,
        CARD_SHADOW,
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
    """Extract sentiment counts & non-duplicate rating/mismatch stats."""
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


def _render_kpi_strip(metrics, is_filtered=False):
    """Clean 4-metric executive strip with uniform typography and tabular alignment."""
    scope_label = "Filtered selection" if is_filtered else "Amazon All Beauty 2023"
    render_html(f"""
    <div style="width:100%;box-sizing:border-box;display:grid;grid-template-columns:repeat(4, 1fr);gap:12px;margin-bottom:14px;">
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:16px 18px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Reviews in scope</div>
            <div style="font-size:25px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 3px;letter-spacing:-0.025em;line-height:1.1;font-variant-numeric:tabular-nums;">{metrics['total']:,}</div>
            <div style="font-size:11.5px;color:{TEXT_CAPTION};">{scope_label}</div>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:16px 18px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Unique products</div>
            <div style="font-size:25px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 3px;letter-spacing:-0.025em;line-height:1.1;font-variant-numeric:tabular-nums;">{metrics['n_products']:,}</div>
            <div style="font-size:11.5px;color:{TEXT_CAPTION};">Tracked beauty ASINs</div>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:16px 18px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Mean star rating</div>
            <div style="font-size:25px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 3px;letter-spacing:-0.025em;line-height:1.1;font-variant-numeric:tabular-nums;">{metrics['avg_rating']:.2f} <span style="color:{SEMANTIC_NEU};font-size:15px;vertical-align:1px;">★</span> <span style="font-size:12.5px;font-weight:500;color:{TEXT_CAPTION};">/ 5.0</span></div>
            <div style="font-size:11.5px;color:{TEXT_CAPTION};">Corpus rating mean</div>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:16px 18px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Verified buyers</div>
            <div style="font-size:25px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 3px;letter-spacing:-0.025em;line-height:1.1;font-variant-numeric:tabular-nums;">{metrics['verified_pct']:.1f}%</div>
            <div style="font-size:11.5px;color:{TEXT_CAPTION};display:flex;align-items:center;gap:5px;"><span style="width:6px;height:6px;border-radius:50%;background:{SEMANTIC_POS};display:inline-block;"></span>Authenticated orders</div>
        </div>
    </div>
    """)


def _render_hero_centerpiece(metrics):
    """Render equal-height Sentiment Pulse + Composition pair."""
    render_sentiment_pulse_pair(
        total=metrics["total"],
        pos=metrics["pos"],
        neu=metrics["neu"],
        neg=metrics["neg"],
        pct_pos=metrics["pct_pos"],
        pct_neu=metrics["pct_neu"],
        pct_neg=metrics["pct_neg"],
    )


def _render_vibe_analytics(df, metrics):
    """Equal-height bordered chart cards for Purchase Confidence & Aspect Vibe Donut."""
    col_meter, col_aspect = st.columns(2, gap="medium")

    with col_meter:
        with st.container(border=True, height="stretch", key="chart_card_hist_vibe"):
            render_chart_card_header(
                title="Purchase confidence",
                subtitle="Semicircular vibe gauge across Avoid, Mixed, Buy & Top tier",
            )
            render_purchase_meter(
                score_pct=metrics["pct_pos"],
                total_reviews=metrics["total"],
                positive_count=metrics["pos"],
                height=215,
                show_pills=True,
            )

    with col_aspect:
        aspect_donut_data = {
            "Product Quality": 71.0,
            "Price & Value": 7.1,
            "Delivery": 7.1,
            "Packaging": 4.9,
            "Customer Service": 4.8,
            "Usability & Application": 3.2,
            "Performance": 1.9,
        }
        dom_aspect, dom_pct = "Product Quality", 71.0

        if df is not None and not df.empty and "sentiment" in df.columns:
            neg_df = df[df["sentiment"] == "negative"]
            if not neg_df.empty:
                summary, _, _ = analyze_negative_aspects(neg_df)
                if summary:
                    aspect_donut_data = {row["aspect"]: round(row["share_pct"], 1) for row in summary[:7]}
                    dom_aspect = summary[0]["aspect"]
                    dom_pct = round(summary[0]["share_pct"], 1)

        with st.container(border=True, height="stretch", key="chart_card_hist_aspect"):
            render_chart_card_header(
                title="Aspect friction share",
                subtitle="Distribution of negative customer feedback across key dimensions",
            )
            render_aspect_donut(
                aspect_data=aspect_donut_data,
                dominant_aspect=dom_aspect,
                dominant_pct=dom_pct,
                height=265,
            )

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)


def _render_trajectory_and_ratings(df):
    """Quarterly Trajectory and Star Rating Distribution inside equal-height cards."""
    col_traj, col_star = st.columns([1.45, 1.0], gap="medium")

    with col_traj:
        with st.container(border=True, height="stretch", key="chart_card_hist_traj"):
            header_col, toggle_col = st.columns([0.95, 1.65], vertical_alignment="center")
            with header_col:
                render_chart_card_header(
                    title="Quarterly trajectory",
                    subtitle="Volume, positive share & class trends",
                )
            with toggle_col:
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
                        fillcolor="rgba(11, 114, 80, 0.08)",
                        hovertemplate="<b>%{x}</b><br>Positive: %{y:.1f}%<extra></extra>",
                    )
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
                        fillcolor="rgba(29, 78, 216, 0.08)",
                        hovertemplate="<b>%{x}</b><br>Volume: %{y:,}<extra></extra>",
                    )
                )
                y_title, title_color = "Review Count", TEXT_MUTED

            all_quarters = list(quarterly["quarter_str"])
            if len(all_quarters) > 9:
                step = max(1, len(all_quarters) // 8)
                tickvals = all_quarters[::step]
                if all_quarters[-1] not in tickvals:
                    tickvals.append(all_quarters[-1])
                fig_traj.update_xaxes(tickmode="array", tickvals=tickvals, ticktext=tickvals)

            fig_traj.update_xaxes(tickangle=0, tickfont=dict(color=TEXT_MUTED, size=10), showgrid=False, linecolor=BORDER_SUBTLE)
            fig_traj.update_yaxes(
                tickfont=dict(color=TEXT_MUTED, size=10),
                showgrid=True, gridcolor=GRID_LINE, zeroline=False,
                title=dict(text=y_title, font=dict(color=title_color, size=11)),
            )
            fig_traj.update_layout(
                height=230,
                margin=dict(t=10, b=20, l=46, r=12),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=TEXT_SECONDARY, size=10.5)),
                showlegend=(trend_metric == "3-Class Split"),
            )
            st.plotly_chart(fig_traj, width="stretch", config={"displayModeBar": False})

    with col_star:
        with st.container(border=True, height="stretch", key="chart_card_hist_stars"):
            render_chart_card_header(
                title="Star rating spread",
                subtitle="Distribution across 1★ to 5★ reviews",
            )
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
                textfont=dict(color=TEXT_PRIMARY, size=11),
                hovertemplate="<b>%{x}</b><br>Reviews: %{y:,}<extra></extra>",
            )])
            fig_star.update_layout(
                height=230,
                margin=dict(l=12, r=12, t=18, b=14),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(tickfont=dict(color=TEXT_PRIMARY, size=11), showgrid=False),
                yaxis=dict(showgrid=True, gridcolor=GRID_LINE, tickfont=dict(color=TEXT_MUTED, size=10), range=[0, max(df_stars["Count"].max() * 1.22, 10)]),
                showlegend=False,
            )
            st.plotly_chart(fig_star, width="stretch", config={"displayModeBar": False})

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)


def _render_corpus_overview_tab(df_raw):
    """Historical Reviews with optional filter bar and core dashboard charts."""
    df = df_raw
    is_filtered = False

    if df_raw is not None and not df_raw.empty:
        with st.expander("Filter reviews", expanded=False, icon=":material/tune:"):
            f_c1, f_c2, f_c3 = st.columns(3)
            with f_c1:
                top_products = ["All"] + sorted(df_raw["product"].value_counts().head(25).index.tolist())
                selected_prods = st.multiselect(
                    "Product ASIN", options=top_products,
                    default=st.session_state.get("filter_products", ["All"]),
                    key="filter_products"
                )
                selected_sentiments = st.multiselect(
                    "Sentiment class", options=["All", "Positive", "Neutral", "Negative"],
                    default=st.session_state.get("filter_sentiments", ["All"]),
                    key="filter_sentiments"
                )
            with f_c2:
                selected_ratings = st.multiselect(
                    "Star rating", options=["All", "5.0", "4.0", "3.0", "2.0", "1.0"],
                    default=st.session_state.get("filter_ratings", ["All"]),
                    key="filter_ratings"
                )
                search_query = st.text_input(
                    "Keyword search",
                    value=st.session_state.get("filter_search", ""),
                    placeholder="e.g. broken, rash, hydrating...",
                    key="filter_search"
                )
            with f_c3:
                _dcol1, _dcol2 = st.columns(2)
                with _dcol1:
                    date_from = st.date_input("From", value=None, key="filter_date_from")
                with _dcol2:
                    date_to = st.date_input("To", value=None, key="filter_date_to")
                verified_only = st.checkbox(
                    "Verified purchases only",
                    value=st.session_state.get("filter_verified", False),
                    key="filter_verified"
                )
                if st.button("Reset filters", key="reset_corpus_filters", width="stretch"):
                    for k in ["filter_products", "filter_ratings", "filter_sentiments",
                              "filter_verified", "filter_search", "filter_date_from", "filter_date_to"]:
                        st.session_state.pop(k, None)
                    st.rerun()

            has_active_filter = (
                bool(selected_prods and "All" not in selected_prods)
                or bool(selected_ratings and "All" not in selected_ratings)
                or bool(selected_sentiments and "All" not in selected_sentiments)
                or bool(verified_only)
                or bool(search_query and search_query.strip())
                or date_from is not None
                or date_to is not None
            )

            if has_active_filter:
                df = filter_dataset(
                    df_raw,
                    selected_products=selected_prods,
                    selected_ratings=selected_ratings,
                    selected_sentiments=selected_sentiments,
                    verified_only=verified_only,
                    search_query=search_query,
                )
                if date_from and date_to and date_from > date_to:
                    st.warning("Start date must be before end date. Date filter skipped.")
                elif "date_dt" in df.columns:
                    if date_from:
                        df = df[df["date_dt"] >= pd.Timestamp(date_from)]
                    if date_to:
                        df = df[df["date_dt"] <= pd.Timestamp(date_to)]
                is_filtered = len(df) != len(df_raw)

        if df.empty:
            st.warning("No reviews match the current filters. Adjust or reset filters above.")
            return

    metrics = _get_sentiment_metrics(df)

    _render_kpi_strip(metrics, is_filtered=is_filtered)
    _render_hero_centerpiece(metrics)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    _render_vibe_analytics(df, metrics)
    _render_trajectory_and_ratings(df)
    render_mismatch_section(df)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    render_pain_point_section(df, key_prefix="hist")

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    render_review_feed(df)


def _render_historical(df=None):
    """Main assembler executed when loading Historical Pulse."""
    if df is None or (isinstance(df, pd.DataFrame) and df.empty):
        df = load_historical_dataset()

    total_loaded = len(df) if df is not None and not df.empty else 85663
    render_page_header(
        title="Historical sentiment pulse",
        subtitle="Macro customer sentiment, temporal trajectory, vibe analytics, aspect concerns, and review diagnostics",
        badge_text=f"Historical corpus · {total_loaded:,}",
    )

    _render_corpus_overview_tab(df)


def render(df=None):
    """Entry point for Streamlit page dispatcher."""
    _render_historical(df)


if __name__ == "__main__":
    render()
