"""
4_model_comparison.py
─────────────────────
Model Performance & Comparison page ("Benchmark Zoo").
Two tabs styled with unified Alabaster & Editorial Cobalt chart cards:
  01 · Benchmark Metrics  — Multi-metric charts, recall-normalized confusion matrices
  02 · Sample Inspector   — Live inference on held-out test split
"""

import html
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from frontend.ui_utils import render_html, render_page_header, render_chart_card_header, render_section_heading
from frontend.api_client import load_model_metrics
from frontend.data_loader import load_eval_results
from frontend.unseen_review_loader import load_unseen_reviews
from frontend.components.aspect_analyzer import extract_aspects_and_issues
from frontend.theme import (
    BG_CARD,
    BG_SOFT_FILL,
    BORDER_SUBTLE,
    GRID_LINE,
    CARD_SHADOW,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    TEXT_CAPTION,
    ACCENT_DATA,
    SEMANTIC_POS,
    SEMANTIC_POS_SOFT,
    SEMANTIC_POS_BORDER,
    SEMANTIC_NEU,
    SEMANTIC_NEU_SOFT,
    SEMANTIC_NEU_BORDER,
    SEMANTIC_NEG,
    BENCHMARK_METRIC_COLORS,
    CONFUSION_COLORSCALE,
    sentiment_style,
    priority_style,
)


def _render_benchmark_tab(eval_data):
    """Tab 01 · Benchmark Metrics: cards, charts, recall-normalized confusion matrices."""
    CARD_META = {
        "logistic_regression": ("Standard Logistic Regression", TEXT_MUTED, "Baseline", False),
        "balanced_logistic_regression": ("Balanced Logistic Regression", SEMANTIC_POS, "Production", True),
        "linearsvc": ("Linear Support Vector Classifier", TEXT_MUTED, "Max-margin SVM", False),
    }

    cards_html = []
    for item in eval_data:
        raw_name = item["model_name"]
        m_name, accent, tag, is_prod = CARD_META.get(raw_name, (raw_name, TEXT_MUTED, "Evaluated", False))
        card_border = (
            f"border:1px solid {SEMANTIC_POS_BORDER};box-shadow:inset 0 2.5px 0 0 {SEMANTIC_POS}, {CARD_SHADOW};"
            if is_prod else f"border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};"
        )
        tag_style = (
            f"background:{SEMANTIC_POS_SOFT};border:1px solid {SEMANTIC_POS_BORDER};color:{SEMANTIC_POS};"
            if is_prod else f"background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};color:{TEXT_SECONDARY};"
        )

        cards_html.append(f"""
        <div style="background:{BG_CARD};{card_border}border-radius:12px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:14px;gap:8px;">
                <span style="font-size:13px;font-weight:600;color:{TEXT_PRIMARY};letter-spacing:-0.01em;line-height:1.3;">
                    {m_name}
                </span>
                <span style="{tag_style}font-size:10.5px;font-weight:600;padding:2px 8px;border-radius:5px;white-space:nowrap;flex-shrink:0;">
                    {tag}
                </span>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
                <div style="background:{BG_SOFT_FILL};padding:11px 12px;border-radius:8px;">
                    <div style="font-size:10px;color:{TEXT_MUTED};text-transform:uppercase;font-weight:600;letter-spacing:0.04em;">Accuracy</div>
                    <div style="font-size:21px;font-weight:700;color:{TEXT_PRIMARY};font-variant-numeric:tabular-nums;margin-top:2px;">{item['accuracy'] * 100:.2f}%</div>
                </div>
                <div style="background:{BG_SOFT_FILL};padding:11px 12px;border-radius:8px;">
                    <div style="font-size:10px;color:{accent if is_prod else TEXT_MUTED};text-transform:uppercase;font-weight:700;letter-spacing:0.04em;">Macro Recall</div>
                    <div style="font-size:21px;font-weight:700;color:{TEXT_PRIMARY};font-variant-numeric:tabular-nums;margin-top:2px;">{item.get('macro_recall', item.get('recall', 0.0)) * 100:.2f}%</div>
                </div>
            </div>
        </div>
        """)

    render_html(f"""
    <div style="width:100%;box-sizing:border-box;display:grid;grid-template-columns:repeat({len(eval_data)}, 1fr);gap:12px;align-items:stretch;margin-bottom:12px;">
        {"".join(cards_html)}
    </div>
    """)

    render_html(f"""
    <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:10px;padding:14px 18px;margin:2px 0 14px;">
        <div style="font-size:11px;font-weight:600;color:{SEMANTIC_POS};margin-bottom:4px;text-transform:uppercase;letter-spacing:0.05em;">
            Evaluation rationale · Macro vs. weighted metrics
        </div>
        <div style="font-size:13px;color:{TEXT_SECONDARY};line-height:1.55;">
            Because positive reviews make up ~70% of the corpus, <b style="color:{TEXT_PRIMARY};">Macro Recall</b> weights all three sentiment classes equally. Balanced Logistic Regression reaches <b style="color:{SEMANTIC_POS};">70.84% Macro Recall</b> (vs. 61.89% baseline) and 0.6677 Macro F1, preventing minority neutral and negative complaints from disappearing.
        </div>
    </div>
    """)

    df_metrics = pd.DataFrame([
        {
            "Model": CARD_META.get(item["model_name"], (item["model_name"],))[0],
            "Accuracy": f"{item['accuracy'] * 100:.2f}%",
            "Macro Recall": f"{item.get('macro_recall', item.get('recall', 0.0)) * 100:.2f}%",
            "Macro Precision": f"{item.get('macro_precision', item.get('precision', 0.0)) * 100:.2f}%",
            "Macro F1": f"{item.get('macro_f1', item.get('f1', 0.0)):.4f}",
            "Weighted F1": f"{item.get('weighted_f1', 0.0):.4f}",
            "Batch Latency": f"{item.get('latency', 0.0) * 1000:.3f} ms/sample",
        }
        for item in eval_data
    ])
    st.dataframe(df_metrics, width="stretch", hide_index=True)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    col_multi, col_lat = st.columns([1.65, 1.0], gap="medium")

    df_chart = pd.DataFrame([
        {
            "Model": item["model_name"].replace("_", " ").title().replace("Linearsvc", "LinearSVC"),
            "raw_name": item["model_name"],
            "Accuracy": item["accuracy"] * 100,
            "Macro Recall": item.get("macro_recall", item.get("recall", 0.0)) * 100,
            "Macro Precision": item.get("macro_precision", item.get("precision", 0.0)) * 100,
            "Macro F1 (%)": item.get("macro_f1", item.get("f1", 0.0)) * 100,
            "Weighted F1 (%)": item.get("weighted_f1", 0.0) * 100,
            "Latency (ms)": item.get("latency", 0.0) * 1000,
        }
        for item in eval_data
    ])

    with col_multi:
        with st.container(border=True, height="stretch", key="chart_card_bz_multi"):
            render_chart_card_header(
                title="Multi-metric benchmark profile (%)",
                subtitle="Side-by-side comparison emphasizing Macro Recall across classifiers",
            )
            metric_cols = ["Accuracy", "Macro Recall", "Macro Precision", "Macro F1 (%)", "Weighted F1 (%)"]
            fig_multi = go.Figure()
            for m_col, m_hex in zip(metric_cols, BENCHMARK_METRIC_COLORS):
                fig_multi.add_trace(go.Bar(
                    name=m_col,
                    x=df_chart["Model"],
                    y=df_chart[m_col],
                    marker_color=m_hex,
                    text=df_chart[m_col].apply(lambda v: f"{v:.1f}%"),
                    textposition="outside",
                    textfont=dict(size=9.5, color=TEXT_SECONDARY),
                ))
            fig_multi.update_layout(
                barmode="group",
                height=280,
                margin=dict(l=12, r=12, t=28, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, font=dict(color=TEXT_SECONDARY, size=10)),
                yaxis=dict(range=[0, 102], showgrid=True, gridcolor=GRID_LINE, tickfont=dict(color=TEXT_MUTED)),
                xaxis=dict(tickfont=dict(color=TEXT_PRIMARY, size=11)),
            )
            st.plotly_chart(fig_multi, width="stretch", config={"displayModeBar": False})

    with col_lat:
        with st.container(border=True, height="stretch", key="chart_card_bz_lat"):
            render_chart_card_header(
                title="Inference latency (ms / review)",
                subtitle="Lower values indicate higher throughput",
            )
            lat_colors = [
                SEMANTIC_POS if r_name == "balanced_logistic_regression" else ACCENT_DATA
                for r_name in df_chart["raw_name"]
            ]
            fig_lat = go.Figure(data=[go.Bar(
                y=df_chart["Model"],
                x=df_chart["Latency (ms)"],
                orientation="h",
                marker_color=lat_colors,
                text=df_chart["Latency (ms)"].apply(lambda v: f"{v:.3f} ms"),
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=10.5),
            )])
            fig_lat.update_layout(
                height=280,
                margin=dict(l=10, r=55, t=28, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(autorange="reversed", tickfont=dict(color=TEXT_PRIMARY, size=10.5)),
                xaxis=dict(showgrid=True, gridcolor=GRID_LINE, tickfont=dict(color=TEXT_MUTED), range=[0, max(df_chart["Latency (ms)"].max() * 1.35, 0.25)]),
            )
            st.plotly_chart(fig_lat, width="stretch", config={"displayModeBar": False})

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
    cm_hdr, cm_ctrl = st.columns([1.75, 1.25], vertical_alignment="bottom")
    with cm_hdr:
        render_section_heading(
            title="Confusion Matrices on held-out test set (16,336 reviews)",
            subtitle="True vs. predicted sentiment — compare class sensitivity by recall %",
        )
    with cm_ctrl:
        cm_mode = st.segmented_control(
            "Matrix scale",
            options=["Recall % per True Class", "Raw Counts"],
            default="Recall % per True Class",
            key="cm_scale_toggle",
            label_visibility="collapsed",
        ) or "Recall % per True Class"

    cm_cols = st.columns(len(eval_data), gap="medium")
    labels = ["Negative", "Neutral", "Positive"]

    for i, item in enumerate(eval_data):
        with cm_cols[i]:
            m_name = item["model_name"].replace("_", " ").title().replace("Linearsvc", "LinearSVC")
            cm = item.get("confusion_matrix", [])
            if cm:
                cm_arr = np.array(cm, dtype=float)
                if cm_mode == "Recall % per True Class":
                    row_sums = np.maximum(cm_arr.sum(axis=1, keepdims=True), 1.0)
                    z_vals = np.round((cm_arr / row_sums) * 100.0, 1)
                    text_vals = [[f"{v:.1f}%" for v in row] for row in z_vals]
                    range_kw = {"range_color": [0, 100]}
                    color_lbl = "Recall %"
                else:
                    z_vals = cm_arr
                    text_vals = [[f"{int(v):,}" for v in row] for row in cm_arr]
                    range_kw = {}
                    color_lbl = "Count"

                with st.container(border=True, height="stretch", key=f"chart_card_bz_cm_{i}"):
                    render_chart_card_header(title=m_name)
                    fig_cm = px.imshow(
                        z_vals,
                        labels=dict(x="Predicted", y="True Label", color=color_lbl),
                        x=labels,
                        y=labels,
                        color_continuous_scale=CONFUSION_COLORSCALE,
                        **range_kw,
                    )
                    fig_cm.update_traces(
                        text=text_vals,
                        texttemplate="%{text}",
                        textfont=dict(color=TEXT_PRIMARY, size=12),
                    )
                    fig_cm.update_layout(
                        height=245,
                        margin=dict(l=8, r=8, t=8, b=8),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font=dict(color=TEXT_PRIMARY),
                        coloraxis_showscale=False,
                    )
                    st.plotly_chart(fig_cm, width="stretch", config={"displayModeBar": False})


def _render_sample_inspector_tab():
    """Tab 02 · Sample Inspector: live inference on held-out test split."""
    render_section_heading(
        title="Model validation on held-out split (20%)",
        subtitle="Stratified unseen partition (random_state=42) withheld from training — audit label agreement and discrepancies",
    )

    col_m, col_n = st.columns([2, 1], gap="medium")
    with col_m:
        model_choice = st.selectbox(
            "Evaluation model",
            ["balanced_logistic_regression", "logistic_regression", "linearsvc"],
            format_func=lambda x: {
                "balanced_logistic_regression": "Balanced Logistic Regression (Handles Class Imbalance)",
                "logistic_regression": "Standard Logistic Regression",
                "linearsvc": "LinearSVC (High Accuracy)",
            }.get(x, x),
            key="unseen_model_select_bz",
        )
    with col_n:
        n_samples = st.selectbox("Sample size", [50, 100, 200], index=1, key="unseen_n_samples_bz")

    with st.spinner("Running inference on held-out test split..."):
        df_unseen = load_unseen_reviews(n_samples=n_samples, model_name=model_choice)

    if df_unseen.empty:
        st.error("Could not load held-out reviews. Ensure model artifacts exist in backend/models/.")
        return

    total_u = len(df_unseen)
    pos_u = int((df_unseen["sentiment"] == "positive").sum())
    neu_u = int((df_unseen["sentiment"] == "neutral").sum())
    neg_u = int((df_unseen["sentiment"] == "negative").sum())
    mism_u = int(df_unseen["is_mismatch"].sum())
    agreement = (df_unseen["sentiment"] == df_unseen["label_sentiment"]).sum() / total_u * 100

    render_html(f"""
    <div style="width:100%;box-sizing:border-box;display:grid;grid-template-columns:repeat(4, 1fr);gap:12px;margin-bottom:14px;">
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:10px;padding:14px 16px;">
            <div style="font-size:10px;color:{TEXT_MUTED};font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Evaluated sample</div>
            <div style="font-size:22px;font-weight:700;color:{TEXT_PRIMARY};font-variant-numeric:tabular-nums;margin:3px 0 2px;">{total_u:,}</div>
            <div style="font-size:11px;color:{TEXT_CAPTION};">Held-out test records</div>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:10px;padding:14px 16px;">
            <div style="font-size:10px;color:{ACCENT_DATA};font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Star agreement</div>
            <div style="font-size:22px;font-weight:700;color:{TEXT_PRIMARY};font-variant-numeric:tabular-nums;margin:3px 0 2px;">{agreement:.1f}%</div>
            <div style="font-size:11px;color:{TEXT_CAPTION};">{mism_u:,} rating mismatches</div>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:10px;padding:14px 16px;">
            <div style="font-size:10px;color:{SEMANTIC_POS};font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Positive / neutral</div>
            <div style="font-size:22px;font-weight:700;color:{TEXT_PRIMARY};font-variant-numeric:tabular-nums;margin:3px 0 2px;">{pos_u / total_u * 100:.1f}% <span style="font-size:13px;color:{SEMANTIC_NEU};font-weight:600;">· {neu_u / total_u * 100:.1f}%</span></div>
            <div style="font-size:11px;color:{TEXT_CAPTION};">{pos_u} pos · {neu_u} neu</div>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:10px;padding:14px 16px;">
            <div style="font-size:10px;color:{SEMANTIC_NEG};font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Negative rate</div>
            <div style="font-size:22px;font-weight:700;color:{TEXT_PRIMARY};font-variant-numeric:tabular-nums;margin:3px 0 2px;">{neg_u / total_u * 100:.1f}%</div>
            <div style="font-size:11px;color:{TEXT_CAPTION};">{neg_u:,} flagged complaints</div>
        </div>
    </div>
    """)

    with st.container(border=True, key="chart_card_bz_inspector"):
        render_chart_card_header(
            title="True star labels vs. model predictions",
            subtitle="Distribution alignment across sampled held-out reviews",
        )
        gt_counts = df_unseen["label_sentiment"].value_counts()
        pred_counts = df_unseen["sentiment"].value_counts()
        classes_order = ["positive", "neutral", "negative"]
        fig_val = go.Figure(data=[
            go.Bar(name="True Star Label", x=[c.capitalize() for c in classes_order],
                   y=[int(gt_counts.get(c, 0)) for c in classes_order], marker_color=ACCENT_DATA),
            go.Bar(name="Model Prediction", x=[c.capitalize() for c in classes_order],
                   y=[int(pred_counts.get(c, 0)) for c in classes_order], marker_color=[SEMANTIC_POS, SEMANTIC_NEU, SEMANTIC_NEG]),
        ])
        fig_val.update_layout(
            barmode="group", height=205, margin=dict(l=12, r=12, t=22, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color=TEXT_SECONDARY)),
            yaxis=dict(showgrid=True, gridcolor=GRID_LINE, tickfont=dict(color=TEXT_MUTED)),
            xaxis=dict(tickfont=dict(color=TEXT_PRIMARY, size=11)),
        )
        st.plotly_chart(fig_val, width="stretch", config={"displayModeBar": False})

    col_f1, col_f2 = st.columns(2, vertical_alignment="bottom")
    with col_f1:
        sent_filter = st.selectbox("Filter by prediction", ["All", "positive", "negative", "neutral"], key="unseen_sent_filter_bz")
    with col_f2:
        mismatch_filter = st.checkbox("Show mismatch cases only", key="unseen_mismatch_filter_bz")

    df_show = df_unseen.copy()
    if sent_filter != "All":
        df_show = df_show[df_show["sentiment"] == sent_filter]
    if mismatch_filter:
        df_show = df_show[df_show["is_mismatch"]]

    st.caption(f"Displaying {min(30, len(df_show))} of {len(df_show):,} held-out reviews")

    for _, row in df_show.head(30).iterrows():
        intel = extract_aspects_and_issues(str(row["text"]), sentiment=str(row["sentiment"]), rating=float(row.get("rating", 3.0)))
        sent = str(row["sentiment"]).upper()
        badge_col, badge_bg, badge_bdr = sentiment_style(sent)
        pcol, _, _ = priority_style(intel["priority"])
        conf = row.get("confidence")
        conf_str = f"{conf * 100:.1f}%" if pd.notna(conf) and conf is not None else "N/A (LinearSVC)"
        mismatch_badge = (
            f'<span style="background:{SEMANTIC_NEU_SOFT};color:{SEMANTIC_NEU};border:1px solid {SEMANTIC_NEU_BORDER};'
            f'padding:2px 7px;border-radius:4px;font-size:10px;font-weight:600;">Mismatch</span>'
            if row.get("is_mismatch") else ""
        )
        safe_txt = html.escape(str(row["text"])[:320])
        render_html(f"""
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:10px;padding:15px 18px;margin-bottom:10px;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;flex-wrap:wrap;gap:8px;">
                <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                    <span style="color:{SEMANTIC_NEU};font-weight:700;font-size:12px;">{float(row.get('rating', 5)):.1f} ★</span>
                    <span style="background:{badge_bg};color:{badge_col};border:1px solid {badge_bdr};padding:2px 8px;border-radius:5px;font-size:11px;font-weight:600;">{sent.capitalize()}</span>
                    <span style="color:{TEXT_MUTED};font-size:11px;font-variant-numeric:tabular-nums;">Conf: <b style="color:{TEXT_PRIMARY};">{conf_str}</b></span>
                    {mismatch_badge}
                </div>
                <span style="color:{TEXT_CAPTION};font-size:11px;font-family:'JetBrains Mono',monospace;">ASIN: {row.get('product', 'N/A')}</span>
            </div>
            <div style="color:{TEXT_SECONDARY};font-size:13px;line-height:1.5;margin-bottom:10px;">"{safe_txt}{'…' if len(str(row['text'])) > 320 else ''}"</div>
            <div style="display:flex;gap:12px;flex-wrap:wrap;font-size:11.5px;color:{TEXT_MUTED};border-top:1px solid {BORDER_SUBTLE};padding-top:8px;">
                <span>Aspect: <b style="color:{TEXT_PRIMARY};">{intel['primary_aspect']}</b></span>
                <span>Issue: <b style="color:{TEXT_PRIMARY};">{intel['issue']}</b></span>
                <span>Priority: <b style="color:{pcol};">{intel['priority'].capitalize()}</b></span>
                <span style="color:{TEXT_SECONDARY};">{intel['suggested_action']}</span>
            </div>
        </div>
        """)


def render():
    eval_data = load_eval_results()
    if not eval_data:
        metrics_from_api = load_model_metrics()
        if metrics_from_api:
            eval_data = metrics_from_api

    n_models = len(eval_data) if eval_data else 3
    render_page_header(
        title="Model benchmark & evaluation",
        subtitle="Empirical evaluation across classical and transformer sentiment classifiers on 16,336 held-out reviews",
        badge_text=f"{n_models} benchmarked models",
    )

    if not eval_data:
        st.error("No model evaluation metrics found. Please verify backend/models/evaluation_results.json.")
        return

    tab_bench, tab_inspector = st.tabs(["01 · Benchmark Metrics", "02 · Sample Inspector"])

    with tab_bench:
        _render_benchmark_tab(eval_data)

    with tab_inspector:
        _render_sample_inspector_tab()


if __name__ == "__main__":
    render()
