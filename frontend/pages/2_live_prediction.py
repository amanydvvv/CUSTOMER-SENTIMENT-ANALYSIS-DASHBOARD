"""
2_live_prediction.py
────────────────────
Real-Time Customer Review Inference & Attribution Transparency.
Inputs and configuration logically precede execution CTA.
"""

import os
import html
import time
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from frontend.ui_utils import render_html, render_page_header, render_chart_card_header, render_section_heading
from frontend.api_client import get_api_client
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
    SEMANTIC_POS,
    SEMANTIC_POS_SOFT,
    SEMANTIC_POS_BORDER,
    SEMANTIC_NEU,
    SEMANTIC_NEG,
    SEMANTIC_NEG_SOFT,
    SEMANTIC_NEG_BORDER,
    sentiment_style,
    priority_style,
)

try:
    from backend.app.ml.keywords import explain_text
except ImportError:
    from app.ml.keywords import explain_text

MODELS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "backend",
    "models",
)

SAMPLE_PRESETS = {
    "Broken pump + soothing formula": (
        "The moisturizer arrived with a broken pump and leaked inside the box, "
        "but the texture itself is very soothing on sensitive skin.",
        5,
    ),
    "Glowing results": (
        "Lightweight serum absorbed quickly without feeling sticky and left my skin glowing all week. Great value!",
        5,
    ),
    "Allergic reaction & delay": (
        "Delivery arrived two weeks late with an unsealed cap, and the cream caused redness and itching after first use.",
        1,
    ),
    "Mixed texture review": (
        "Decent hydration for winter days and pleasant scent, though the jar feels small for the price.",
        3,
    ),
}


def _apply_preset_selection():
    """Update textarea and rating cleanly before widgets re-instantiate."""
    selected = st.session_state.get("live_preset_pills")
    if selected in SAMPLE_PRESETS:
        text, rating = SAMPLE_PRESETS[selected]
        st.session_state["live_text_input"] = text
        st.session_state["live_rating_input"] = rating


def _render_probability_breakdown(class_probs: dict | None, model_used: str) -> str:
    """Render calibrated 3-class probability bars when available."""
    if not class_probs:
        return f"""
        <div style="margin-bottom:14px;font-size:12px;color:{TEXT_CAPTION};">
            Max-margin decision hyperplane via <code>{html.escape(model_used)}</code> (uncalibrated probabilities).
        </div>
        """

    p_pos = float(class_probs.get("positive", 0.0)) * 100
    p_neu = float(class_probs.get("neutral", 0.0)) * 100
    p_neg = float(class_probs.get("negative", 0.0)) * 100

    return f"""
    <div style="background:{BG_SOFT_FILL};border-radius:8px;padding:12px 14px;margin-bottom:14px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;font-size:11px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.04em;">
            <span>Calibrated 3-class probabilities</span>
            <span style="font-family:'JetBrains Mono',monospace;font-weight:600;color:{TEXT_SECONDARY};">Pos {p_pos:.1f}% · Neu {p_neu:.1f}% · Neg {p_neg:.1f}%</span>
        </div>
        <div style="display:flex;width:100%;height:7px;gap:2px;margin-bottom:6px;">
            <div style="width:{p_pos:.2f}%;background:{SEMANTIC_POS};border-radius:4px;" title="Positive {p_pos:.1f}%"></div>
            <div style="width:{p_neu:.2f}%;background:{SEMANTIC_NEU};border-radius:4px;" title="Neutral {p_neu:.1f}%"></div>
            <div style="width:{p_neg:.2f}%;background:{SEMANTIC_NEG};border-radius:4px;" title="Negative {p_neg:.1f}%"></div>
        </div>
        <div style="display:flex;gap:14px;font-size:11.5px;color:{TEXT_MUTED};font-variant-numeric:tabular-nums;">
            <span><span style="color:{SEMANTIC_POS};">●</span> Positive <b style="color:{TEXT_PRIMARY};">{p_pos:.1f}%</b></span>
            <span><span style="color:{SEMANTIC_NEU};">●</span> Neutral <b style="color:{TEXT_PRIMARY};">{p_neu:.1f}%</b></span>
            <span><span style="color:{SEMANTIC_NEG};">●</span> Negative <b style="color:{TEXT_PRIMARY};">{p_neg:.1f}%</b></span>
        </div>
    </div>
    """


def render():
    render_page_header(
        title="Live review inference",
        subtitle="Real-time sentiment inference, 3-class probability breakdown, aspect extraction, and TF-IDF feature attribution",
        badge_text="Active pipeline",
    )

    if "analysis_history" not in st.session_state:
        st.session_state["analysis_history"] = []
    if "live_text_input" not in st.session_state:
        st.session_state["live_text_input"] = SAMPLE_PRESETS["Broken pump + soothing formula"][0]
    if "live_rating_input" not in st.session_state:
        st.session_state["live_rating_input"] = 5

    client = get_api_client()

    tab_single, tab_batch = st.tabs(["01 · Single review analyzer", "02 · Batch review tester"])

    with tab_single:
        st.pills(
            "Sample presets",
            options=list(SAMPLE_PRESETS.keys()),
            default="Broken pump + soothing formula",
            key="live_preset_pills",
            on_change=_apply_preset_selection,
        )

        review_text = st.text_area(
            "Customer review text",
            placeholder="Enter customer review text to evaluate...",
            height=110,
            key="live_text_input",
        )

        col_m, col_r = st.columns([2, 1], gap="medium")
        with col_m:
            model_choice = st.selectbox(
                "Inference engine",
                ["balanced_logistic_regression", "distilbert", "linearsvc", "logistic_regression"],
                index=0,
                format_func=lambda x: {
                    "balanced_logistic_regression": "Balanced Logistic Regression (Handles Class Imbalance)",
                    "distilbert": "DistilBERT Transformer (Deep Sequence Classifier)",
                    "linearsvc": "LinearSVC (Max-Margin Support Vector Machine)",
                    "logistic_regression": "Standard Logistic Regression",
                }.get(x, x),
                key="live_model_select",
            )
        with col_r:
            input_rating = st.select_slider(
                "Customer star rating (for mismatch check)",
                options=[1, 2, 3, 4, 5],
                key="live_rating_input",
            )

        analyze_clicked = st.button(
            "Analyze Customer Sentiment",
            type="primary",
            icon=":material/bolt:",
            width="stretch",
        )

        if analyze_clicked:
            if not review_text.strip():
                st.warning("Please enter review text to analyze.")
                return

            t0 = time.perf_counter()
            with st.spinner("Running inference and aspect extraction..."):
                response = client.predict(review_text, model=model_choice)
                latency_ms = (time.perf_counter() - t0) * 1000
                explanation = explain_text(review_text, MODELS_DIR, model_name=model_choice)

            if response:
                sentiment = response.get("sentiment", "neutral").upper()
                confidence = response.get("confidence")
                class_probs = response.get("class_probabilities")
                model_used = response.get("model_used", model_choice)

                intel = extract_aspects_and_issues(
                    review_text, sentiment=sentiment.lower(), rating=input_rating
                )

                is_mismatch = (
                    (input_rating >= 4 and sentiment == "NEGATIVE")
                    or (input_rating <= 2 and sentiment == "POSITIVE")
                )

                c_badge_text, c_badge_bg, c_badge_bdr = sentiment_style(sentiment)
                p_color, _, _ = priority_style(intel["priority"])
                conf_pct = round(confidence * 100, 1) if confidence is not None else None
                conf_str = f"{conf_pct:.1f}%" if conf_pct is not None else "N/A (LinearSVC)"
                proba_block = _render_probability_breakdown(class_probs, model_used)

                mismatch_banner = ""
                if is_mismatch:
                    mismatch_banner = f"""
                    <div style="background:{SEMANTIC_NEG_SOFT};border:1px solid {SEMANTIC_NEG_BORDER};border-radius:8px;padding:10px 14px;margin-bottom:14px;color:{TEXT_PRIMARY};font-size:12.5px;font-weight:600;">
                        ⚠ Rating–sentiment mismatch: selected rating is {input_rating}★, while NLP classified the text as {sentiment.capitalize()}.
                    </div>
                    """

                if model_choice == "distilbert":
                    attribution_block = f"""
                    <div style="background:{BG_SOFT_FILL};border-radius:8px;padding:16px;">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                            <div style="font-size:11px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.04em;">
                                Contextual sequence evaluation (DistilBERT)
                            </div>
                            <span style="font-size:11px;color:{TEXT_MUTED};font-family:'JetBrains Mono',monospace;">{latency_ms:.1f} ms</span>
                        </div>
                        <div style="color:{TEXT_SECONDARY};font-size:12.5px;line-height:1.5;margin-bottom:12px;">
                            DistilBERT evaluates text holistically via multi-head self-attention rather than independent token coefficients.
                        </div>
                        <div style="display:flex;gap:16px;font-size:11.5px;color:{TEXT_MUTED};">
                            <span>Word tokens: <b style="color:{TEXT_PRIMARY};">{len(review_text.split())}</b></span>
                            <span>Runtime: <b style="color:{TEXT_PRIMARY};">PyTorch Inference</b></span>
                        </div>
                    </div>
                    """
                else:
                    pos_chips = "".join([
                        f'<span style="background:{SEMANTIC_POS_SOFT};color:{SEMANTIC_POS};border:1px solid {SEMANTIC_POS_BORDER};padding:2px 8px;border-radius:5px;font-size:11px;font-weight:600;margin:2px 6px 2px 0;display:inline-block;">{html.escape(w)} (+{s:.2f})</span>'
                        for w, s in explanation.get("top_positive", [])
                    ]) or f'<span style="color:{TEXT_CAPTION};font-size:11px;">None detected</span>'
                    neg_chips = "".join([
                        f'<span style="background:{SEMANTIC_NEG_SOFT};color:{SEMANTIC_NEG};border:1px solid {SEMANTIC_NEG_BORDER};padding:2px 8px;border-radius:5px;font-size:11px;font-weight:600;margin:2px 6px 2px 0;display:inline-block;">{html.escape(w)} (-{s:.2f})</span>'
                        for w, s in explanation.get("top_negative", [])
                    ]) or f'<span style="color:{TEXT_CAPTION};font-size:11px;">None detected</span>'

                    attribution_block = f"""
                    <div style="background:{BG_SOFT_FILL};border-radius:8px;padding:16px;">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                            <div style="font-size:11px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.04em;">
                                Feature attribution (TF-IDF weights)
                            </div>
                            <span style="font-size:11px;color:{TEXT_MUTED};font-family:'JetBrains Mono',monospace;">{latency_ms:.1f} ms</span>
                        </div>
                        <div style="font-size:13.5px;line-height:1.65;color:{TEXT_PRIMARY};background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:8px;padding:12px 14px;margin-bottom:12px;">
                            {explanation.get("highlighted_html", html.escape(review_text))}
                        </div>
                        <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;font-size:12px;">
                            <div>
                                <span style="color:{SEMANTIC_POS};font-weight:600;">Positive drivers</span>
                                <div style="margin-top:4px;">{pos_chips}</div>
                            </div>
                            <div>
                                <span style="color:{SEMANTIC_NEG};font-weight:600;">Negative drivers</span>
                                <div style="margin-top:4px;">{neg_chips}</div>
                            </div>
                        </div>
                    </div>
                    """

                result_card = f"""
                <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:20px;margin-top:16px;">
                    {mismatch_banner}
                    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid {BORDER_SUBTLE};padding-bottom:12px;margin-bottom:14px;flex-wrap:wrap;gap:8px;">
                        <div style="display:flex;align-items:center;gap:10px;">
                            <span style="font-size:11px;color:{TEXT_MUTED};font-weight:600;text-transform:uppercase;letter-spacing:0.04em;">Predicted sentiment</span>
                            <span style="background:{c_badge_bg};color:{c_badge_text};border:1px solid {c_badge_bdr};padding:3px 11px;border-radius:6px;font-size:12.5px;font-weight:700;">
                                {sentiment.capitalize()}
                            </span>
                            <span style="color:{TEXT_MUTED};font-size:11.5px;">via <code>{html.escape(model_used)}</code></span>
                        </div>
                        <div style="font-size:12.5px;color:{TEXT_MUTED};font-variant-numeric:tabular-nums;">
                            Confidence: <b style="color:{TEXT_PRIMARY};">{conf_str}</b>
                        </div>
                    </div>

                    {proba_block}

                    <div style="display:grid;grid-template-columns:repeat(3, 1fr);gap:10px;margin-bottom:14px;">
                        <div style="background:{BG_SOFT_FILL};border-radius:8px;padding:12px 14px;">
                            <div style="font-size:10px;color:{TEXT_MUTED};font-weight:600;text-transform:uppercase;letter-spacing:0.04em;">Primary aspect</div>
                            <div style="font-size:15px;font-weight:600;color:{TEXT_PRIMARY};margin-top:3px;">{intel['primary_aspect']}</div>
                        </div>
                        <div style="background:{BG_SOFT_FILL};border-radius:8px;padding:12px 14px;">
                            <div style="font-size:10px;color:{TEXT_MUTED};font-weight:600;text-transform:uppercase;letter-spacing:0.04em;">Detected issue</div>
                            <div style="font-size:15px;font-weight:600;color:{TEXT_PRIMARY};margin-top:3px;">{intel['issue']}</div>
                        </div>
                        <div style="background:{BG_SOFT_FILL};border-radius:8px;padding:12px 14px;">
                            <div style="font-size:10px;color:{TEXT_MUTED};font-weight:600;text-transform:uppercase;letter-spacing:0.04em;">Action priority</div>
                            <div style="font-size:15px;font-weight:700;color:{p_color};margin-top:3px;">{intel['priority'].capitalize()}</div>
                        </div>
                    </div>

                    <div style="background:{BG_SOFT_FILL};box-shadow:inset 2.5px 0 0 0 {ACCENT_DATA};border-radius:6px;padding:11px 14px;margin-bottom:14px;">
                        <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;margin-bottom:2px;letter-spacing:0.04em;">Suggested intervention</div>
                        <div style="color:{TEXT_PRIMARY};font-size:13px;line-height:1.45;">{intel['suggested_action']}</div>
                    </div>

                    {attribution_block}
                </div>
                """
                render_html(result_card)

                st.session_state["analysis_history"].append({
                    "snippet": (review_text[:70] + "...") if len(review_text) > 70 else review_text,
                    "sentiment": sentiment,
                    "confidence": confidence,
                    "model": model_choice,
                })

        if st.session_state.get("analysis_history"):
            render_section_heading("Session analysis history", "Recent predictions evaluated during this session")
            for entry in reversed(st.session_state["analysis_history"][-8:]):
                conf_txt = f"{entry['confidence']*100:.1f}%" if entry["confidence"] is not None else "N/A"
                badge_col, badge_bg, badge_bdr = sentiment_style(entry["sentiment"])
                render_html(f"""
                <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:8px;padding:10px 14px;margin-bottom:6px;display:flex;justify-content:space-between;align-items:center;">
                    <span style="color:{TEXT_SECONDARY};font-size:12.5px;flex:1;margin-right:12px;">{html.escape(entry['snippet'])}</span>
                    <div style="display:flex;align-items:center;gap:10px;flex-shrink:0;">
                        <span style="background:{badge_bg};border:1px solid {badge_bdr};color:{badge_col};font-size:11px;font-weight:600;padding:2px 8px;border-radius:5px;">{entry['sentiment'].capitalize()}</span>
                        <span style="color:{TEXT_MUTED};font-size:11px;font-family:'JetBrains Mono',monospace;">{conf_txt}</span>
                    </div>
                </div>
                """)
            if st.button("Clear history", key="clear_history_btn"):
                st.session_state["analysis_history"] = []
                st.rerun()

    with tab_batch:
        render_section_heading(
            title="Batch review scoring",
            subtitle="Run high-throughput sentiment classification across pasted lines or uploaded CSV files",
        )

        batch_mode = st.segmented_control(
            "Input mode",
            options=["Paste Text Lines", "Upload CSV File"],
            default="Paste Text Lines",
            key="batch_mode_ctrl",
        ) or "Paste Text Lines"

        batch_model = st.selectbox(
            "Batch model",
            ["balanced_logistic_regression", "distilbert", "linearsvc", "logistic_regression"],
            format_func=lambda x: {
                "balanced_logistic_regression": "Balanced Logistic Regression (Fast TF-IDF Baseline)",
                "distilbert": "DistilBERT Transformer (Deep Sequence Classifier)",
                "linearsvc": "LinearSVC (High Accuracy SVM)",
                "logistic_regression": "Standard Logistic Regression",
            }.get(x, x),
            key="batch_model_select",
        )

        lines_to_process = []

        if batch_mode == "Paste Text Lines":
            batch_input = st.text_area(
                "Batch review lines (one per line)",
                value=(
                    "Great moisturizer, leaves skin soft and hydrated all day.\n"
                    "Arrived damaged and leaking inside the box, very disappointed.\n"
                    "Average product, nothing special for the price point."
                ),
                height=110,
                key="batch_text_input",
            )
            lines_to_process = [line.strip() for line in batch_input.split("\n") if line.strip()]
        else:
            uploaded_file = st.file_uploader("Upload CSV containing reviews", type=["csv"], key="batch_csv_upload")
            if uploaded_file:
                try:
                    user_df = pd.read_csv(uploaded_file)
                    st.caption(f"Uploaded CSV with {len(user_df):,} rows.")
                    text_col = st.selectbox("Select text column", options=list(user_df.columns), index=0)
                    lines_to_process = user_df[text_col].dropna().astype(str).tolist()
                except Exception as e:
                    st.error(f"Error reading CSV: {e}")

        if st.button("Run Batch Inference", type="primary", icon=":material/play_arrow:", width="stretch"):
            if not lines_to_process:
                st.warning("Please provide review text or upload a valid CSV.")
                return

            with st.spinner(f"Analyzing {len(lines_to_process):,} reviews..."):
                results = client.predict_batch(lines_to_process, model=batch_model)

            if results:
                st.success(f"Processed {len(results):,} reviews successfully.")
                df_res = pd.DataFrame(results)
                counts = df_res["sentiment"].value_counts()

                pos_c = int(counts.get("positive", 0))
                neu_c = int(counts.get("neutral", 0))
                neg_c = int(counts.get("negative", 0))

                k_col, chart_col = st.columns([1.8, 1.0], gap="medium")
                with k_col:
                    render_html(f"""
                    <div style="display:grid;grid-template-columns:repeat(3, 1fr);gap:10px;height:100%;">
                        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-top:2px solid {SEMANTIC_POS};border-radius:10px;padding:16px;text-align:center;">
                            <div style="font-size:11px;font-weight:600;color:{SEMANTIC_POS};text-transform:uppercase;">Positive</div>
                            <div style="font-size:26px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0;font-variant-numeric:tabular-nums;">{pos_c:,}</div>
                        </div>
                        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-top:2px solid {SEMANTIC_NEU};border-radius:10px;padding:16px;text-align:center;">
                            <div style="font-size:11px;font-weight:600;color:{SEMANTIC_NEU};text-transform:uppercase;">Neutral</div>
                            <div style="font-size:26px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0;font-variant-numeric:tabular-nums;">{neu_c:,}</div>
                        </div>
                        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-top:2px solid {SEMANTIC_NEG};border-radius:10px;padding:16px;text-align:center;">
                            <div style="font-size:11px;font-weight:600;color:{SEMANTIC_NEG};text-transform:uppercase;">Negative</div>
                            <div style="font-size:26px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0;font-variant-numeric:tabular-nums;">{neg_c:,}</div>
                        </div>
                    </div>
                    """)
                with chart_col:
                    with st.container(border=True, height="stretch", key="chart_card_batch_pie"):
                        render_chart_card_header(title="Batch split")
                        fig_b = go.Figure(data=[go.Pie(
                            labels=["Positive", "Neutral", "Negative"],
                            values=[pos_c, neu_c, neg_c],
                            hole=0.68,
                            marker=dict(colors=[SEMANTIC_POS, SEMANTIC_NEU, SEMANTIC_NEG], line=dict(color=BG_CARD, width=2)),
                            textinfo="percent",
                        )])
                        fig_b.update_layout(
                            height=135, margin=dict(l=4, r=4, t=4, b=4),
                            paper_bgcolor="rgba(0,0,0,0)", showlegend=False
                        )
                        st.plotly_chart(fig_b, width="stretch", config={"displayModeBar": False})

                st.dataframe(df_res[["text", "sentiment", "confidence", "model_used"]], width="stretch")

                csv_data = df_res.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="Download scored batch CSV",
                    data=csv_data,
                    file_name="sentiment_batch_results.csv",
                    mime="text/csv",
                    width="stretch",
                )


if __name__ == "__main__":
    render()
