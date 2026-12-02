"""
2_live_prediction.py
────────────────────
Live Review Diagnostic Workbench & Batch Triage Queue.
Compact un-zoomed workbench card fits cleanly above the fold alongside
real-time model consensus, bigram attribution, and Warm Stone skeleton loaders.
"""

import os
import html
import time
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from frontend.ui_utils import (
    render_html,
    render_chart_card_header,
    render_section_heading,
    render_eyebrow_bar,
    format_latency_ms,
    render_diagnostic_skeleton,
    render_batch_skeleton,
)
from frontend.api_client import get_api_client
from frontend.components.aspect_analyzer import extract_aspects_and_issues
from frontend.unseen_review_loader import load_unseen_reviews, pick_heldout_sample
from frontend.theme import (
    BG_CARD,
    BG_SOFT_FILL,
    BORDER_SUBTLE,
    BORDER_STRONG,
    DIVIDER_FEED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    TEXT_CAPTION,
    SEMANTIC_POS,
    SEMANTIC_POS_SOFT,
    SEMANTIC_POS_BORDER,
    SEMANTIC_NEU,
    SEMANTIC_NEU_SOFT,
    SEMANTIC_NEU_BORDER,
    SEMANTIC_NEG,
    SEMANTIC_NEG_SOFT,
    SEMANTIC_NEG_BORDER,
    sentiment_style,
    priority_style,
)

try:
    from backend.app.ml.keywords import explain_text
    from backend.app.ml.preprocessing import clean_text
    from backend.app.ml.registry import get_tfidf_artifacts
except ImportError:
    from app.ml.keywords import explain_text
    from app.ml.preprocessing import clean_text
    from app.ml.registry import get_tfidf_artifacts

MODELS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "backend",
    "models",
)

SAMPLE_PRESETS = {
    "Broken pump": (
        "The moisturizer arrived with a broken pump and leaked inside the box, "
        "but the texture itself is very soothing on sensitive skin.",
        5,
    ),
    "Glowing serum": (
        "Lightweight serum absorbed quickly without feeling sticky and left my skin glowing all week. Great value!",
        5,
    ),
    "Allergic reaction": (
        "Delivery arrived two weeks late with an unsealed cap, and the cream caused redness and itching after first use.",
        1,
    ),
    "Mixed texture": (
        "Decent hydration for winter days and pleasant scent, though the jar feels small for the price.",
        3,
    ),
}

_CLASSICAL_SPECS = [
    ("balanced_logistic_regression", "Balanced LR", "production"),
    ("logistic_regression", "Standard LR", "baseline"),
    ("linearsvc", "LinearSVC", "svm"),
]


@st.cache_resource(show_spinner=False)
def _get_cached_classical_artifacts():
    """Keep TF-IDF vectorizer and classical classifiers warm in-process (<1ms per review)."""
    return get_tfidf_artifacts(MODELS_DIR)


@st.cache_data(ttl=20, show_spinner=False)
def _get_backend_health() -> dict:
    """Poll FastAPI /health quietly at most every 20s."""
    return get_api_client().get_health() or {}


def _compare_classical_inprocess(text: str) -> dict | None:
    """Run all 3 classical models directly on cached TF-IDF artifacts without HTTP loopback lag."""
    try:
        vectorizer, loaded_models = _get_cached_classical_artifacts()
    except Exception:
        return None

    t0 = time.perf_counter()
    cleaned = clean_text(text)
    features = vectorizer.transform([cleaned]) if cleaned.strip() else None
    models_out = []
    for key, display_name, role in _CLASSICAL_SPECS:
        clf = loaded_models.get(key)
        if clf is None:
            continue
        if features is None:
            pred, conf, proba = "neutral", None, None
        else:
            pred = str(clf.predict(features)[0])
            conf, proba = None, None
            if hasattr(clf, "predict_proba"):
                probs = clf.predict_proba(features)[0]
                proba = {str(c).lower(): round(float(p), 4) for c, p in zip(clf.classes_, probs)}
                conf = round(float(max(probs)), 4)
        models_out.append({
            "model_name": key,
            "display_name": display_name,
            "sentiment": pred,
            "confidence": conf,
            "class_probabilities": proba,
            "role": role,
            "available": True,
            "error": None,
        })

    if not models_out:
        return None

    primary = next((m for m in models_out if m["model_name"] == "balanced_logistic_regression"), models_out[0])
    std = next((m for m in models_out if m["model_name"] == "logistic_regression"), None)
    preds = {m["sentiment"].lower() for m in models_out}
    return {
        "review_id": None,
        "primary_model": primary["model_name"],
        "primary_sentiment": primary["sentiment"],
        "primary_confidence": primary["confidence"],
        "class_probabilities": primary["class_probabilities"],
        "consensus_count": sum(1 for m in models_out if m["sentiment"].lower() == primary["sentiment"].lower()),
        "total_compared": len(models_out),
        "models_diverged": len(preds) > 1,
        "imbalance_catch": bool(std and std["sentiment"].lower() != primary["sentiment"].lower()),
        "clean_text": cleaned,
        "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        "models": models_out,
    }


def _run_diagnostic(review_text: str, include_distilbert: bool, rating: int, add_to_history: bool = True) -> dict | None:
    """Evaluate text locally (<1ms classical) or via FastAPI when DistilBERT is included."""
    cleaned_input = str(review_text or "").strip()
    if not cleaned_input:
        return None

    comp = None
    if include_distilbert:
        if _get_backend_health():
            comp = get_api_client().predict_compare(cleaned_input, include_distilbert=True, persist=False)
    if comp is None:
        comp = _compare_classical_inprocess(cleaned_input)
    if comp is None and _get_backend_health():
        comp = get_api_client().predict_compare(cleaned_input, include_distilbert=include_distilbert, persist=False)
    if comp is None:
        return None

    primary_sent = str(comp.get("primary_sentiment", "neutral")).lower()
    primary_conf = comp.get("primary_confidence")
    explanation = explain_text(cleaned_input, MODELS_DIR, model_name="balanced_logistic_regression")
    intel = extract_aspects_and_issues(cleaned_input, sentiment=primary_sent, rating=rating)

    payload = {
        "text": cleaned_input,
        "rating": int(rating),
        "compare": comp,
        "explanation": explanation,
        "intel": intel,
    }
    st.session_state["live_last_result"] = payload

    if add_to_history:
        history = st.session_state.setdefault("analysis_history", [])
        is_dup = bool(history and history[-1].get("full_text") == cleaned_input and history[-1].get("rating") == int(rating))
        if not is_dup:
            history.append({
                "snippet": (cleaned_input[:78] + "...") if len(cleaned_input) > 78 else cleaned_input,
                "full_text": cleaned_input,
                "rating": int(rating),
                "sentiment": primary_sent.upper(),
                "confidence": primary_conf,
                "ground_truth": st.session_state.get("live_ground_truth_meta"),
            })
    return payload


def _apply_preset_selection():
    """Update textarea and trigger instant re-evaluation when a preset chip changes."""
    selected = st.session_state.get("live_preset_pills")
    if selected in SAMPLE_PRESETS:
        text, rating = SAMPLE_PRESETS[selected]
        st.session_state["live_text_input"] = text
        st.session_state["live_rating_input"] = f"{int(rating)}★"
        st.session_state["live_ground_truth_meta"] = None
        st.session_state["live_autorun_pending"] = True


def _apply_unseen_sample():
    """Load the next stratified 20% held-out test review safely in an on_click callback."""
    step = int(st.session_state.get("live_unseen_step", 0))
    sample = pick_heldout_sample(step)
    st.session_state["live_unseen_step"] = step + 1
    if sample:
        st.session_state["live_text_input"] = sample["text"]
        st.session_state["live_rating_input"] = f"{sample['rating']}★"
        st.session_state["live_ground_truth_meta"] = sample
        st.session_state["live_preset_pills"] = None
        st.session_state["live_autorun_pending"] = True


def _apply_history_entry(entry: dict):
    """Restore a previously evaluated review into the editor safely via on_click."""
    st.session_state["live_text_input"] = entry["full_text"]
    st.session_state["live_rating_input"] = f"{entry['rating']}★"
    st.session_state["live_ground_truth_meta"] = entry.get("ground_truth")
    st.session_state["live_preset_pills"] = None
    st.session_state["live_autorun_pending"] = True


def _render_probability_bar(class_probs: dict | None) -> str:
    """Render stacked calibrated 3-class probability bar."""
    if not class_probs:
        return ""
    p_pos = float(class_probs.get("positive", 0.0)) * 100
    p_neu = float(class_probs.get("neutral", 0.0)) * 100
    p_neg = float(class_probs.get("negative", 0.0)) * 100
    return f"""
    <div style="background:{BG_SOFT_FILL};border-radius:9px;padding:10px 13px;margin-bottom:10px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.04em;">
            <span>Calibrated probability split</span>
            <span style="font-family:'JetBrains Mono',monospace;color:{TEXT_SECONDARY};">Pos {p_pos:.1f}% · Neu {p_neu:.1f}% · Neg {p_neg:.1f}%</span>
        </div>
        <div style="display:flex;width:100%;height:7px;gap:2px;margin-bottom:6px;">
            <div style="width:{p_pos:.2f}%;background:{SEMANTIC_POS};border-radius:4px;" title="Positive {p_pos:.1f}%"></div>
            <div style="width:{p_neu:.2f}%;background:{SEMANTIC_NEU};border-radius:4px;" title="Neutral {p_neu:.1f}%"></div>
            <div style="width:{p_neg:.2f}%;background:{SEMANTIC_NEG};border-radius:4px;" title="Negative {p_neg:.1f}%"></div>
        </div>
        <div style="display:flex;gap:14px;flex-wrap:wrap;font-size:11.5px;color:{TEXT_MUTED};font-variant-numeric:tabular-nums;">
            <span><span style="color:{SEMANTIC_POS};">●</span> Positive <b style="color:{TEXT_PRIMARY};">{p_pos:.1f}%</b></span>
            <span><span style="color:{SEMANTIC_NEU};">●</span> Neutral <b style="color:{TEXT_PRIMARY};">{p_neu:.1f}%</b></span>
            <span><span style="color:{SEMANTIC_NEG};">●</span> Negative <b style="color:{TEXT_PRIMARY};">{p_neg:.1f}%</b></span>
        </div>
    </div>
    """


def _render_consensus_grid(comp: dict) -> str:
    """Render all evaluated models in one calm compact horizontal comparison strip."""
    models = comp.get("models", [])
    chips = []
    for item in models:
        is_prod = item.get("role") == "production"
        avail = bool(item.get("available", True))
        name = html.escape(str(item.get("display_name", "")))
        if not avail:
            chips.append(
                f'<span style="color:{TEXT_CAPTION};font-size:11.5px;"><b>{name}:</b> unavailable</span>'
            )
            continue
        sent = str(item.get("sentiment", "neutral")).upper()
        s_col, s_bg, s_bdr = sentiment_style(sent)
        conf = item.get("confidence")
        conf_lbl = f" {float(conf) * 100:.0f}%" if conf is not None else ""
        tag = f' <span style="color:{TEXT_CAPTION};font-size:10px;">(prod)</span>' if is_prod else ""
        chips.append(
            f'<span style="display:inline-flex;align-items:center;gap:5px;font-size:11.5px;color:{TEXT_SECONDARY};white-space:nowrap;">'
            f'<b style="color:{TEXT_PRIMARY};">{name}</b>{tag}: '
            f'<span style="background:{s_bg};color:{s_col};border:1px solid {s_bdr};border-radius:4px;padding:0 6px;font-weight:700;font-size:11px;">'
            f'{sent.capitalize()}{conf_lbl}</span></span>'
        )

    bal_item = next((m for m in models if m.get("model_name") == "balanced_logistic_regression"), None)
    std_item = next((m for m in models if m.get("model_name") == "logistic_regression"), None)
    catch_pill = ""
    if comp.get("imbalance_catch") and bal_item and std_item:
        catch_pill = (
            f'<span style="background:{SEMANTIC_NEU_SOFT};color:{SEMANTIC_NEU};border:1px solid {SEMANTIC_NEU_BORDER};'
            f'border-radius:5px;padding:1px 7px;font-size:11px;font-weight:600;white-space:nowrap;">'
            f'Imbalance catch: {str(bal_item["sentiment"]).capitalize()} vs {str(std_item["sentiment"]).capitalize()} baseline</span>'
        )

    sep = f'<span style="color:{BORDER_STRONG};">·</span>'
    return f"""
    <div style="background:{BG_SOFT_FILL};border-radius:8px;padding:7px 11px;margin-bottom:10px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
        <div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px;">
            {sep.join(chips)}
        </div>
        {catch_pill}
    </div>
    """


def _render_driver_chips(terms: list, polarity: str) -> str:
    """Format driver chips for positive, neutral, or negative terms."""
    if not terms:
        return f'<span style="color:{TEXT_CAPTION};font-size:11px;">None detected</span>'
    if polarity == "positive":
        bg, fg, bdr, prefix = SEMANTIC_POS_SOFT, SEMANTIC_POS, SEMANTIC_POS_BORDER, "+"
    elif polarity == "negative":
        bg, fg, bdr, prefix = SEMANTIC_NEG_SOFT, SEMANTIC_NEG, SEMANTIC_NEG_BORDER, "-"
    else:
        bg, fg, bdr, prefix = SEMANTIC_NEU_SOFT, SEMANTIC_NEU, SEMANTIC_NEU_BORDER, "~"
    return "".join([
        f'<span style="background:{bg};color:{fg};border:1px solid {bdr};padding:2px 7px;border-radius:5px;font-size:11px;font-weight:600;margin:2px 5px 2px 0;display:inline-block;">{html.escape(str(term))} ({prefix}{score:.2f})</span>'
        for term, score in terms
    ])


def _render_diagnostic_card(result: dict, input_rating: int, review_text: str):
    """Render the complete Warm Stone diagnostic bento below the compact workbench."""
    comp = result["compare"]
    explanation = result["explanation"]
    primary_sent = str(comp.get("primary_sentiment", "neutral")).upper()
    primary_conf = comp.get("primary_confidence")

    intel = extract_aspects_and_issues(review_text, sentiment=primary_sent.lower(), rating=input_rating)
    is_mismatch = (
        (input_rating >= 4 and primary_sent == "NEGATIVE")
        or (input_rating <= 2 and primary_sent == "POSITIVE")
    )
    silent_defect = (input_rating >= 4 and intel["priority"] == "HIGH" and not is_mismatch)

    c_text, c_bg, c_bdr = sentiment_style(primary_sent)
    p_color, _, _ = priority_style(intel["priority"])
    conf_pct = round(float(primary_conf) * 100, 1) if primary_conf is not None else None
    conf_str = f"{conf_pct:.1f}%" if conf_pct is not None else "N/A"
    latency_str = format_latency_ms(comp.get("latency_ms"))

    cons_n = int(comp.get("consensus_count", 1))
    tot_n = int(comp.get("total_compared", 1))
    agreement_str = (
        f"{cons_n}/{tot_n} models agree"
        if not comp.get("models_diverged")
        else f"{cons_n}/{tot_n} agree · models diverged"
    )

    gt_badge = ""
    gt_meta = st.session_state.get("live_ground_truth_meta")
    if gt_meta and gt_meta.get("text") == review_text.strip():
        gt_sent = str(gt_meta.get("sentiment", "")).upper()
        if gt_sent == primary_sent:
            gt_badge = (
                f'<span style="background:{SEMANTIC_POS_SOFT};color:{SEMANTIC_POS};border:1px solid {SEMANTIC_POS_BORDER};'
                f'padding:2px 8px;border-radius:5px;font-size:11px;font-weight:600;">✓ Matches 20% label</span>'
            )
        else:
            gt_badge = (
                f'<span style="background:{SEMANTIC_NEU_SOFT};color:{SEMANTIC_NEU};border:1px solid {SEMANTIC_NEU_BORDER};'
                f'padding:2px 8px;border-radius:5px;font-size:11px;font-weight:600;">Holdout label: {gt_sent.capitalize()}</span>'
            )

    alerts_html = ""
    if is_mismatch:
        alerts_html += f"""
        <div style="background:{SEMANTIC_NEG_SOFT};border:1px solid {SEMANTIC_NEG_BORDER};border-radius:8px;padding:7px 11px;margin-bottom:8px;color:{TEXT_PRIMARY};font-size:12px;font-weight:600;">
            ⚠ Rating–sentiment mismatch: rated {input_rating}★ while text reads {primary_sent.capitalize()} (silent defect signal).
        </div>
        """
    elif silent_defect:
        alerts_html += f"""
        <div style="background:{SEMANTIC_NEU_SOFT};border:1px solid {SEMANTIC_NEU_BORDER};border-radius:8px;padding:7px 11px;margin-bottom:8px;color:{TEXT_PRIMARY};font-size:12px;font-weight:600;">
            ⚠ Silent defect risk: rated {input_rating}★ yet review contains a high-severity {html.escape(intel['primary_aspect'])} complaint ({html.escape(intel['issue'])}).
        </div>
        """
    if conf_pct is not None and conf_pct < 50.0:
        alerts_html += f"""
        <div style="background:{SEMANTIC_NEU_SOFT};border:1px solid {SEMANTIC_NEU_BORDER};border-radius:8px;padding:7px 11px;margin-bottom:8px;color:{TEXT_SECONDARY};font-size:12px;">
            Borderline confidence ({conf_pct:.1f}% &lt; 50%) — inspect class probabilities and highlighted phrases.
        </div>
        """

    consensus_html = _render_consensus_grid(comp)
    proba_html = _render_probability_bar(comp.get("class_probabilities"))

    pos_chips = _render_driver_chips(explanation.get("top_positive", []), "positive")
    neu_chips = _render_driver_chips(explanation.get("top_neutral", []), "neutral")
    neg_chips = _render_driver_chips(explanation.get("top_negative", []), "negative")
    neu_block = (
        f'<div style="margin-top:6px;"><span style="color:{SEMANTIC_NEU};font-weight:600;font-size:11.5px;">Neutral / hedging signals</span><div style="margin-top:2px;">{neu_chips}</div></div>'
        if explanation.get("top_neutral")
        else ""
    )

    pri_border = (
        SEMANTIC_NEG if intel["priority"] == "HIGH"
        else SEMANTIC_NEU if intel["priority"] == "MEDIUM"
        else SEMANTIC_POS
    )
    if is_mismatch:
        mismatch_pill = f'<span style="color:{SEMANTIC_NEG};font-weight:700;">Mismatch ({input_rating}★)</span>'
    elif silent_defect:
        mismatch_pill = f'<span style="color:{SEMANTIC_NEU};font-weight:700;">Silent risk ({input_rating}★)</span>'
    else:
        mismatch_pill = f'<span style="color:{SEMANTIC_POS};font-weight:600;">Aligned ({input_rating}★)</span>'

    card_html = f"""
    <div class="live-result-enter" style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;padding:13px 16px;margin-top:4px;">
        {alerts_html}
        <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid {DIVIDER_FEED};padding-bottom:8px;margin-bottom:9px;flex-wrap:wrap;gap:10px;">
            <div style="display:flex;align-items:center;gap:9px;flex-wrap:wrap;">
                <span style="font-size:10.5px;color:{TEXT_MUTED};font-weight:600;text-transform:uppercase;letter-spacing:0.04em;">Predicted sentiment</span>
                <span style="background:{c_bg};color:{c_text};border:1px solid {c_bdr};padding:2px 10px;border-radius:6px;font-size:12px;font-weight:700;">
                    {primary_sent.capitalize()}
                </span>
                <span style="color:{TEXT_MUTED};font-size:11.5px;">{agreement_str}</span>
                {gt_badge}
            </div>
            <div style="display:flex;align-items:center;gap:12px;font-size:12px;color:{TEXT_MUTED};font-variant-numeric:tabular-nums;">
                <span>Confidence: <b class="font-serif-num" style="color:{TEXT_PRIMARY};font-size:16px;font-weight:500;">{conf_str}</b></span>
                <span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:{TEXT_CAPTION};">{latency_str}</span>
            </div>
        </div>

        {consensus_html}

        <div class="diag-split-grid">
            <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:12px 13px;">
                {proba_html}
                <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.04em;margin-bottom:5px;">
                    Phrase &amp; token attribution (Balanced LR weights)
                </div>
                <div style="font-size:12.5px;line-height:1.6;color:{TEXT_PRIMARY};background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:8px;padding:10px 12px;margin-bottom:9px;">
                    {explanation.get("highlighted_html", html.escape(review_text))}
                </div>
                <div class="attribution-grid-2">
                    <div>
                        <span style="color:{SEMANTIC_POS};font-weight:600;">Positive drivers</span>
                        <div style="margin-top:3px;">{pos_chips}</div>
                    </div>
                    <div>
                        <span style="color:{SEMANTIC_NEG};font-weight:600;">Negative drivers</span>
                        <div style="margin-top:3px;">{neg_chips}</div>
                    </div>
                </div>
                {neu_block}
            </div>

            <div style="display:flex;flex-direction:column;gap:9px;">
                <div class="attribution-grid-2">
                    <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:10px 12px;">
                        <div style="font-size:10px;color:{TEXT_MUTED};font-weight:600;text-transform:uppercase;letter-spacing:0.04em;">Primary aspect</div>
                        <div style="font-size:14px;font-weight:600;color:{TEXT_PRIMARY};margin-top:2px;">{html.escape(intel['primary_aspect'])}</div>
                    </div>
                    <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:10px 12px;">
                        <div style="font-size:10px;color:{TEXT_MUTED};font-weight:600;text-transform:uppercase;letter-spacing:0.04em;">Action priority</div>
                        <div style="font-size:14px;font-weight:700;color:{p_color};margin-top:2px;">● {intel['priority'].capitalize()}</div>
                    </div>
                    <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:10px 12px;">
                        <div style="font-size:10px;color:{TEXT_MUTED};font-weight:600;text-transform:uppercase;letter-spacing:0.04em;">Detected issue</div>
                        <div style="font-size:13px;font-weight:600;color:{TEXT_PRIMARY};margin-top:2px;">{html.escape(intel['issue'])}</div>
                    </div>
                    <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:10px 12px;">
                        <div style="font-size:10px;color:{TEXT_MUTED};font-weight:600;text-transform:uppercase;letter-spacing:0.04em;">Star alignment</div>
                        <div style="font-size:13px;margin-top:2px;">{mismatch_pill}</div>
                    </div>
                </div>

                <div style="background:{BG_SOFT_FILL};border-radius:10px;border-left:3px solid {pri_border};padding:11px 13px;">
                    <div style="font-size:10px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.04em;margin-bottom:3px;">
                        Suggested intervention
                    </div>
                    <div style="color:{TEXT_PRIMARY};font-size:12.5px;line-height:1.48;">
                        {html.escape(intel['suggested_action'])}
                    </div>
                </div>
            </div>
        </div>
    </div>
    """
    render_html(card_html)


def _render_tab_single():
    """Single Review Diagnostic: compact workbench + Warm Stone skeleton + live consensus."""
    if "analysis_history" not in st.session_state:
        st.session_state["analysis_history"] = []
    if "live_text_input" not in st.session_state:
        st.session_state["live_text_input"] = SAMPLE_PRESETS["Broken pump"][0]
    if st.session_state.get("live_rating_input") not in ["1★", "2★", "3★", "4★", "5★"]:
        st.session_state["live_rating_input"] = "5★"
    if "live_ground_truth_meta" not in st.session_state:
        st.session_state["live_ground_truth_meta"] = None
    if "live_preset_pills" not in st.session_state:
        st.session_state["live_preset_pills"] = "Broken pump"
    if "live_unseen_step" not in st.session_state:
        st.session_state["live_unseen_step"] = 0

    health = _get_backend_health()
    bert_cached = bool((health.get("distilbert") or {}).get("cached_locally", False))

    with st.container(border=True, key="live_workbench_card"):
        src_col, rnd_col = st.columns([3.0, 0.95], gap="small", vertical_alignment="center")
        with src_col:
            st.pills(
                "Sample presets",
                options=list(SAMPLE_PRESETS.keys()),
                key="live_preset_pills",
                on_change=_apply_preset_selection,
                label_visibility="collapsed",
            )
        with rnd_col:
            st.button(
                "Unseen 20%",
                key="next_unseen_sample_btn",
                icon=":material/shuffle:",
                width="stretch",
                on_click=_apply_unseen_sample,
                help="Load a stratified review from the 20% held-out test split (0% training overlap)",
            )

        gt_meta = st.session_state.get("live_ground_truth_meta")
        if gt_meta and gt_meta.get("text") == str(st.session_state.get("live_text_input", "")).strip():
            gt_sent = str(gt_meta.get("sentiment", "neutral")).capitalize()
            gt_rate = gt_meta.get("rating", "?")
            gt_prod = html.escape(str(gt_meta.get("product", "")))
            render_html(f"""
            <div style="background:{BG_SOFT_FILL};border-radius:7px;padding:5px 10px;font-size:11.5px;color:{TEXT_SECONDARY};display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;">
                <span><b>Held-out 20% split</b> · ASIN <code>{gt_prod}</code></span>
                <span>Ground truth label: <b style="color:{TEXT_PRIMARY};">{gt_sent} ({gt_rate}★)</b></span>
            </div>
            """)

        review_text = st.text_area(
            "Customer review text",
            placeholder="Paste or type a customer review to diagnose sentiment, model agreement, and failure modes...",
            height=68,
            key="live_text_input",
            label_visibility="collapsed",
        )

        col_rate, col_bert, col_cta = st.columns([1.45, 1.05, 0.85], gap="small", vertical_alignment="center")
        with col_rate:
            rating_choice = st.segmented_control(
                "Star rating",
                options=["1★", "2★", "3★", "4★", "5★"],
                key="live_rating_input",
                label_visibility="collapsed",
            ) or "5★"
            input_rating = int(str(rating_choice).replace("★", "").strip())
        with col_bert:
            include_distilbert = st.checkbox(
                "Compare DistilBERT",
                value=False,
                disabled=not bert_cached,
                key="live_include_distilbert",
                help=(
                    "Include pre-warmed DistilBERT transformer (~150ms)"
                    if bert_cached
                    else "DistilBERT weights are not cached locally offline"
                ),
            )
        with col_cta:
            analyze_clicked = st.button(
                "Analyze",
                type="primary",
                icon=":material/bolt:",
                width="stretch",
                key="run_live_diagnostic_btn",
            )

    result_slot = st.empty()
    autorun_pending = bool(st.session_state.pop("live_autorun_pending", False))
    last_res = st.session_state.get("live_last_result")
    need_initial = last_res is None

    if analyze_clicked:
        if not review_text.strip():
            st.warning("Please enter review text to analyze.")
        else:
            with result_slot:
                render_diagnostic_skeleton()
            last_res = _run_diagnostic(review_text, include_distilbert, input_rating, add_to_history=True)
    elif autorun_pending and review_text.strip():
        with result_slot:
            render_diagnostic_skeleton()
        last_res = _run_diagnostic(review_text, include_distilbert, input_rating, add_to_history=True)
    elif need_initial and review_text.strip():
        with result_slot:
            render_diagnostic_skeleton()
        last_res = _run_diagnostic(review_text, include_distilbert, input_rating, add_to_history=False)

    if last_res is not None:
        with result_slot:
            _render_diagnostic_card(last_res, input_rating=input_rating, review_text=last_res["text"])

    history = st.session_state.get("analysis_history", [])
    if len(history) >= 1:
        hdr_c, clr_c = st.columns([4.8, 1.0], vertical_alignment="center")
        with hdr_c:
            render_eyebrow_bar("Session analysis history", f"{len(history):,} recent check(s)")
        with clr_c:
            if st.button("Clear", key="clear_history_btn", width="stretch"):
                st.session_state["analysis_history"] = []
                st.rerun()

        recent = list(reversed(history[-5:]))
        for idx, entry in enumerate(recent):
            conf_txt = f"{entry['confidence']*100:.1f}%" if entry["confidence"] is not None else "N/A"
            b_col, b_bg, b_bdr = sentiment_style(entry["sentiment"])
            row_l, row_r = st.columns([4.8, 0.85], gap="small", vertical_alignment="center")
            with row_l:
                render_html(f"""
                <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:10px;padding:8px 13px;display:flex;justify-content:space-between;align-items:center;gap:10px;">
                    <span style="color:{TEXT_SECONDARY};font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{html.escape(entry['snippet'])}</span>
                    <div style="display:flex;align-items:center;gap:8px;flex-shrink:0;">
                        <span style="font-size:11px;color:{TEXT_CAPTION};">{entry['rating']}★</span>
                        <span style="background:{b_bg};border:1px solid {b_bdr};color:{b_col};font-size:10.5px;font-weight:600;padding:1px 7px;border-radius:5px;">{entry['sentiment'].capitalize()}</span>
                        <span style="color:{TEXT_MUTED};font-size:11px;font-family:'JetBrains Mono',monospace;">{conf_txt}</span>
                    </div>
                </div>
                """)
            with row_r:
                st.button(
                    "Load",
                    key=f"hist_reload_{idx}",
                    width="stretch",
                    on_click=_apply_history_entry,
                    args=(entry,),
                )


def _render_tab_batch():
    """Batch Triage Queue: fast scoring, skeleton loader, discrepancy sorting, CSV export."""
    health = _get_backend_health()
    bert_cached = bool((health.get("distilbert") or {}).get("cached_locally", False))
    batch_models = ["balanced_logistic_regression", "linearsvc", "logistic_regression"]
    if bert_cached:
        batch_models.insert(1, "distilbert")

    with st.container(border=True, key="live_batch_workbench_card"):
        m_col, mod_col, cta_col = st.columns([2.15, 1.25, 0.85], gap="medium", vertical_alignment="bottom")
        with m_col:
            batch_mode = st.segmented_control(
                "Input mode",
                options=["Paste Text Lines", "Sample 25 Unseen Reviews", "Upload CSV File"],
                default="Paste Text Lines",
                key="batch_mode_ctrl",
            ) or "Paste Text Lines"
        with mod_col:
            batch_model = st.selectbox(
                "Batch model",
                batch_models,
                format_func=lambda x: {
                    "balanced_logistic_regression": "Balanced LR (Production)",
                    "distilbert": "DistilBERT (Local Transformer)",
                    "linearsvc": "LinearSVC (SVM)",
                    "logistic_regression": "Standard LR (Baseline)",
                }.get(x, x),
                key="batch_model_select",
            )
        with cta_col:
            run_batch_clicked = st.button(
                "Run Batch Triage",
                type="primary",
                icon=":material/play_arrow:",
                width="stretch",
                key="run_batch_triage_btn",
            )

    lines_to_process: list[str] = []
    ratings_meta: list[float | None] = []
    products_meta: list[str | None] = []

    if batch_mode == "Paste Text Lines":
        batch_input = st.text_area(
            "Batch review lines (one per line)",
            value=(
                "Great moisturizer, leaves skin soft and hydrated all day.\n"
                "Arrived damaged and leaking inside the box, very disappointed.\n"
                "Average product, nothing special for the price point."
            ),
            height=84,
            key="batch_text_input",
        )
        lines_to_process = [line.strip() for line in batch_input.split("\n") if line.strip()]
        ratings_meta = [None] * len(lines_to_process)
        products_meta = [None] * len(lines_to_process)
    elif batch_mode == "Sample 25 Unseen Reviews":
        sample_seed = st.session_state.get("batch_unseen_seed", 42)
        s_col1, s_col2 = st.columns([3.5, 1.0], vertical_alignment="center")
        unseen_sample_df = load_unseen_reviews(
            n_samples=25,
            model_name=batch_model if batch_model != "distilbert" else "balanced_logistic_regression",
            random_state=sample_seed,
        )
        with s_col1:
            st.caption(
                f"Loaded {len(unseen_sample_df):,} held-out test reviews (seed {sample_seed}, 0% training overlap) with real star ratings and ASINs."
            )
        with s_col2:
            if st.button("Reshuffle sample", key="reshuffle_unseen_batch_btn", width="stretch"):
                st.session_state["batch_unseen_seed"] = sample_seed + 7
                st.rerun()
        if not unseen_sample_df.empty:
            lines_to_process = unseen_sample_df["text"].astype(str).tolist()
            ratings_meta = [
                float(r) if pd.notna(r) else None for r in unseen_sample_df.get("rating", [])
            ]
            products_meta = [
                str(p) if pd.notna(p) else None for p in unseen_sample_df.get("product", [])
            ]
    else:
        uploaded_file = st.file_uploader("Upload CSV containing reviews", type=["csv"], key="batch_csv_upload")
        if uploaded_file:
            try:
                user_df = pd.read_csv(uploaded_file)
                st.caption(f"Uploaded CSV with {len(user_df):,} rows.")
                c_txt, c_rat = st.columns(2, gap="medium")
                with c_txt:
                    text_col = st.selectbox("Select text column", options=list(user_df.columns), index=0)
                with c_rat:
                    rat_col = st.selectbox(
                        "Optional rating column (mismatch check)",
                        options=["(None)"] + list(user_df.columns),
                        index=0,
                    )
                valid_df = user_df.dropna(subset=[text_col]).copy()
                lines_to_process = valid_df[text_col].astype(str).tolist()
                if rat_col != "(None)":
                    parsed_r = pd.to_numeric(valid_df[rat_col], errors="coerce")
                    ratings_meta = [float(r) if pd.notna(r) else None for r in parsed_r]
                else:
                    ratings_meta = [None] * len(lines_to_process)
                products_meta = (
                    valid_df["product"].astype(str).tolist()
                    if "product" in valid_df.columns
                    else [None] * len(lines_to_process)
                )
            except Exception as e:
                st.error(f"Error reading CSV: {e}")

    batch_slot = st.empty()
    if run_batch_clicked:
        if not lines_to_process:
            st.warning("Please provide review text, pick the unseen sample, or upload a valid CSV.")
        else:
            with batch_slot:
                render_batch_skeleton()
            results = get_api_client().predict_batch(lines_to_process, model=batch_model, persist=False)

            if results:
                df_res = pd.DataFrame(results)
                if len(ratings_meta) == len(df_res):
                    df_res["rating"] = ratings_meta
                if len(products_meta) == len(df_res):
                    df_res["product"] = products_meta

                aspect_meta = [
                    extract_aspects_and_issues(
                        str(r.get("text", "")),
                        sentiment=str(r.get("sentiment", "neutral")),
                        rating=r.get("rating") if "rating" in r and pd.notna(r.get("rating")) else 3.0,
                    )
                    for _, r in df_res.iterrows()
                ]
                df_res["primary_aspect"] = [m["primary_aspect"] for m in aspect_meta]
                df_res["issue"] = [m["issue"] for m in aspect_meta]
                df_res["priority"] = [m["priority"] for m in aspect_meta]
                df_res["suggested_action"] = [m["suggested_action"] for m in aspect_meta]
                df_res["confidence_pct"] = pd.to_numeric(df_res["confidence"], errors="coerce").mul(100).round(0)

                if "rating" in df_res.columns and df_res["rating"].notna().any():
                    df_res["mismatch"] = [
                        bool(
                            pd.notna(rat) and (
                                (float(rat) >= 4 and (str(sent).lower() == "negative" or str(pri).upper() == "HIGH"))
                                or (float(rat) <= 2 and str(sent).lower() == "positive")
                            )
                        )
                        for rat, sent, pri in zip(df_res["rating"], df_res["sentiment"], df_res["priority"])
                    ]
                else:
                    df_res["mismatch"] = False

                pri_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
                df_res["_sort_pri"] = df_res["priority"].map(pri_order).fillna(2)
                df_res["_sort_mis"] = (~df_res["mismatch"]).astype(int)
                df_res["_sort_conf"] = pd.to_numeric(df_res["confidence"], errors="coerce")
                df_res = df_res.sort_values(by=["_sort_pri", "_sort_mis", "_sort_conf"], ascending=[True, True, False], na_position="last")
                df_res = df_res.drop(columns=["_sort_pri", "_sort_mis", "_sort_conf"]).reset_index(drop=True)

                st.session_state["batch_triage_df"] = df_res
                st.session_state["batch_triage_requested_model"] = batch_model

    df_triage = st.session_state.get("batch_triage_df")
    req_model = st.session_state.get("batch_triage_requested_model", batch_model)
    if isinstance(df_triage, pd.DataFrame) and not df_triage.empty:
        with batch_slot.container():
            used_models = set(df_triage["model_used"].astype(str).unique()) if "model_used" in df_triage.columns else set()
            if req_model and used_models and req_model not in used_models:
                st.warning(f"Requested batch model `{req_model}` fell back to `{', '.join(sorted(used_models))}`.")

            counts = df_triage["sentiment"].astype(str).str.lower().value_counts()
            pos_c = int(counts.get("positive", 0))
            neu_c = int(counts.get("neutral", 0))
            neg_c = int(counts.get("negative", 0))
            alerts_c = int(((df_triage["priority"] == "HIGH") | df_triage["mismatch"]).sum())

            k_col, chart_col = st.columns([2.0, 1.0], gap="medium", vertical_alignment="center")
            with k_col:
                render_html(f"""
                <div class="kpi-grid-4" style="margin-bottom:0;">
                    <div style="background:{BG_SOFT_FILL};border-radius:12px;padding:18px 12px;text-align:center;min-height:142px;display:flex;flex-direction:column;justify-content:center;">
                        <div style="font-size:11px;font-weight:600;color:{SEMANTIC_POS};text-transform:uppercase;">● Positive</div>
                        <div class="font-serif-num" style="font-size:27px;font-weight:500;color:{TEXT_PRIMARY};margin:4px 0 0;">{pos_c:,}</div>
                    </div>
                    <div style="background:{BG_SOFT_FILL};border-radius:12px;padding:18px 12px;text-align:center;min-height:142px;display:flex;flex-direction:column;justify-content:center;">
                        <div style="font-size:11px;font-weight:600;color:{SEMANTIC_NEU};text-transform:uppercase;">● Neutral</div>
                        <div class="font-serif-num" style="font-size:27px;font-weight:500;color:{TEXT_PRIMARY};margin:4px 0 0;">{neu_c:,}</div>
                    </div>
                    <div style="background:{BG_SOFT_FILL};border-radius:12px;padding:18px 12px;text-align:center;min-height:142px;display:flex;flex-direction:column;justify-content:center;">
                        <div style="font-size:11px;font-weight:600;color:{SEMANTIC_NEG};text-transform:uppercase;">● Negative</div>
                        <div class="font-serif-num" style="font-size:27px;font-weight:500;color:{TEXT_PRIMARY};margin:4px 0 0;">{neg_c:,}</div>
                    </div>
                    <div style="background:{SEMANTIC_NEG_SOFT};border:1px solid {SEMANTIC_NEG_BORDER};border-radius:12px;padding:18px 12px;text-align:center;min-height:142px;display:flex;flex-direction:column;justify-content:center;">
                        <div style="font-size:11px;font-weight:600;color:{SEMANTIC_NEG};text-transform:uppercase;">Action alerts</div>
                        <div class="font-serif-num" style="font-size:27px;font-weight:500;color:{TEXT_PRIMARY};margin:4px 0 0;">{alerts_c:,}</div>
                    </div>
                </div>
                """)
            with chart_col:
                with st.container(border=True, height="stretch", key="chart_card_batch_pie"):
                    render_chart_card_header(title="Batch split")
                    fig_b = go.Figure(data=[go.Pie(
                        labels=["Positive", "Neutral", "Negative"],
                        values=[pos_c, neu_c, neg_c],
                        hole=0.66,
                        marker=dict(colors=[SEMANTIC_POS, SEMANTIC_NEU, SEMANTIC_NEG], line=dict(color=BG_CARD, width=2)),
                        textinfo="percent",
                        textposition="auto",
                        textfont=dict(size=10.5),
                    )])
                    fig_b.update_layout(
                        height=106, margin=dict(l=14, r=14, t=8, b=8),
                        paper_bgcolor="rgba(0,0,0,0)", showlegend=False
                    )
                    st.plotly_chart(fig_b, width="stretch", config={"displayModeBar": False})

            only_actionable = st.checkbox(
                "Show high priority defects & rating mismatches only",
                value=False,
                key="batch_triage_alerts_only",
            )
            display_df = (
                df_triage[(df_triage["priority"] == "HIGH") | df_triage["mismatch"]]
                if only_actionable
                else df_triage
            )

            ordered_cols = [
                c
                for c in [
                    "product",
                    "rating",
                    "sentiment",
                    "mismatch",
                    "priority",
                    "primary_aspect",
                    "issue",
                    "confidence_pct",
                    "suggested_action",
                    "text",
                    "model_used",
                ]
                if c in df_triage.columns and df_triage[c].notna().any()
            ]
            if display_df.empty:
                st.info("No high priority defects or rating mismatches found in this batch.")
            else:
                st.dataframe(
                    display_df[ordered_cols],
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "product": st.column_config.TextColumn("ASIN"),
                        "rating": st.column_config.NumberColumn("Stars", format="%.0f★"),
                        "sentiment": st.column_config.TextColumn("Sentiment"),
                        "mismatch": st.column_config.CheckboxColumn("Mismatch"),
                        "priority": st.column_config.TextColumn("Priority"),
                        "primary_aspect": st.column_config.TextColumn("Aspect"),
                        "issue": st.column_config.TextColumn("Root Cause"),
                        "confidence_pct": st.column_config.ProgressColumn("Confidence", min_value=0, max_value=100, format="%d%%"),
                        "suggested_action": st.column_config.TextColumn("Intervention", width="medium"),
                        "text": st.column_config.TextColumn("Review", width="large"),
                        "model_used": st.column_config.TextColumn("Engine"),
                    },
                )

            csv_data = df_triage.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Download prioritized triage queue CSV",
                data=csv_data,
                file_name="sentiment_batch_triage.csv",
                mime="text/csv",
                width="stretch",
            )


def render():
    tab_single, tab_batch = st.tabs(["Single review", "Batch triage"])
    with tab_single:
        _render_tab_single()
    with tab_batch:
        _render_tab_batch()


if __name__ == "__main__":
    render()
