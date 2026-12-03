"""
4_model_comparison.py
─────────────────────
Model Performance & Comparison page ("Benchmark Zoo").
Multi-metric benchmark cards, latency profile, and recall-normalized confusion matrices
styled with unified Warm Stone Linen & Editorial Espresso chart cards.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from frontend.ui_utils import (
    render_html,
    render_chart_card_header,
    render_section_heading,
)
from frontend.api_client import load_model_metrics
from frontend.data_loader import load_eval_results
from frontend.theme import (
    BG_CARD,
    BG_SOFT_FILL,
    BORDER_SUBTLE,
    GRID_LINE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    TEXT_CAPTION,
    SEMANTIC_POS,
    SEMANTIC_POS_SOFT,
    SEMANTIC_POS_BORDER,
    BENCHMARK_METRIC_COLORS,
    CONFUSION_COLORSCALE,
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
            f"border:1px solid {SEMANTIC_POS_BORDER};"
            if is_prod else f"border:1px solid {BORDER_SUBTLE};"
        )
        tag_html = (
            f'<span style="background:{SEMANTIC_POS_SOFT};color:{SEMANTIC_POS};font-size:10.5px;font-weight:600;padding:2px 8px;border-radius:5px;white-space:nowrap;flex-shrink:0;">{tag}</span>'
            if is_prod
            else f'<span style="color:{TEXT_CAPTION};font-size:11px;font-weight:500;white-space:nowrap;flex-shrink:0;">{tag}</span>'
        )

        cards_html.append(f"""
        <div style="background:{BG_CARD};{card_border}border-radius:14px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:14px;gap:8px;">
                <span style="font-size:13px;font-weight:600;color:{TEXT_PRIMARY};letter-spacing:-0.01em;line-height:1.3;">
                    {m_name}
                </span>
                {tag_html}
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
                <div style="background:{BG_SOFT_FILL};padding:11px 12px;border-radius:10px;">
                    <div style="font-size:10px;color:{TEXT_MUTED};text-transform:uppercase;font-weight:600;letter-spacing:0.04em;">Accuracy</div>
                    <div class="font-serif-num" style="font-size:23px;font-weight:500;color:{TEXT_PRIMARY};margin-top:2px;">{item['accuracy'] * 100:.2f}%</div>
                </div>
                <div style="background:{BG_SOFT_FILL};padding:11px 12px;border-radius:10px;">
                    <div style="font-size:10px;color:{accent if is_prod else TEXT_MUTED};text-transform:uppercase;font-weight:700;letter-spacing:0.04em;">Macro Recall</div>
                    <div class="font-serif-num" style="font-size:23px;font-weight:500;color:{TEXT_PRIMARY};margin-top:2px;">{item.get('macro_recall', item.get('recall', 0.0)) * 100:.2f}%</div>
                </div>
            </div>
        </div>
        """)

    render_html(f"""
    <div class="bench-grid-3">
        {"".join(cards_html)}
    </div>
    """)

    render_html(f"""
    <div style="background:{BG_SOFT_FILL};border-radius:12px;padding:14px 18px;margin:2px 0 14px;">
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
            "Batch Latency": f"{item.get('latency', 0.0) * 1000:.3f} µs/sample",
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
            "Latency (µs)": item.get("latency", 0.0) * 1000,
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
                    hovertemplate="<b>%{x}</b><br>%{fullData.name}: %{y:.2f}%<extra></extra>",
                ))
            fig_multi.update_layout(
                barmode="group",
                height=270,
                margin=dict(l=12, r=12, t=34, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, font=dict(color=TEXT_SECONDARY, size=10)),
                yaxis=dict(range=[0, 100], showgrid=True, gridcolor=GRID_LINE, tickfont=dict(color=TEXT_MUTED)),
                xaxis=dict(tickfont=dict(color=TEXT_PRIMARY, size=11)),
            )
            st.plotly_chart(fig_multi, width="stretch", config={"displayModeBar": False})

    with col_lat:
        with st.container(border=True, height="stretch", key="chart_card_bz_lat"):
            render_chart_card_header(
                title="Inference latency (µs / review)",
                subtitle="Lower values indicate higher throughput",
            )
            lat_colors = [
                SEMANTIC_POS if r_name == "balanced_logistic_regression" else "#9E978D"
                for r_name in df_chart["raw_name"]
            ]
            fig_lat = go.Figure(data=[go.Bar(
                y=df_chart["Model"],
                x=df_chart["Latency (µs)"],
                orientation="h",
                marker_color=lat_colors,
                text=df_chart["Latency (µs)"].apply(lambda v: f"{v:.3f} µs"),
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=10.5),
            )])
            fig_lat.update_layout(
                height=270,
                margin=dict(l=10, r=24, t=34, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(autorange="reversed", tickfont=dict(color=TEXT_PRIMARY, size=10.5)),
                xaxis=dict(showgrid=True, gridcolor=GRID_LINE, tickfont=dict(color=TEXT_MUTED), range=[0, max(df_chart["Latency (µs)"].max() * 1.65, 0.32)]),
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


def render():
    eval_data = load_eval_results()
    if not eval_data:
        metrics_from_api = load_model_metrics()
        if metrics_from_api:
            eval_data = metrics_from_api

    if not eval_data:
        st.error("No model evaluation metrics found. Please verify backend/models/evaluation_results.json.")
        return

    _render_benchmark_tab(eval_data)


if __name__ == "__main__":
    render()
