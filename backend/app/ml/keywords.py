import os
import re
import html
import numpy as np

try:
    from app.ml.preprocessing import clean_text
    from app.ml.registry import get_tfidf_artifacts
except ImportError:
    from backend.app.ml.preprocessing import clean_text
    from backend.app.ml.registry import get_tfidf_artifacts

_FEAT_INDEX_CACHE = {}


def _get_artifacts(model_dir, model_name="balanced_logistic_regression"):
    """Reuse shared registry cache so TF-IDF and models load only once in memory."""
    resolved = os.path.abspath(model_dir)
    cache_key = (resolved, model_name)
    if cache_key not in _FEAT_INDEX_CACHE:
        try:
            vectorizer, loaded_models = get_tfidf_artifacts(resolved)
        except Exception:
            return None, None, None, None
        model = loaded_models.get(model_name)
        if model is None:
            return None, None, None, None
        feature_names = np.array(vectorizer.get_feature_names_out())
        feat_to_idx = {f: i for i, f in enumerate(feature_names)}
        _FEAT_INDEX_CACHE[cache_key] = (vectorizer, model, feature_names, feat_to_idx)
    return _FEAT_INDEX_CACHE[cache_key]


def extract_keywords(model_dir, top_n=10):
    """Extract top predictive N-grams per sentiment class."""
    _, model, feature_names, _ = _get_artifacts(model_dir, "logistic_regression")
    if model is None:
        return {}

    keywords = {}
    for i, class_label in enumerate(model.classes_):
        top_indices = np.argsort(model.coef_[i])[-top_n:]
        keywords[class_label] = feature_names[top_indices].tolist()

    return keywords


def _span_badge_html(raw_span: str, polarity: str, score: float) -> str:
    """Format a compact inline token/phrase attribution badge using Warm Stone palette."""
    escaped = html.escape(raw_span)
    if polarity == "positive":
        return (
            f'<span style="background:#EDF6F2;color:#1E6B50;border:1px solid #B7DEC9;'
            f'padding:0 4px;border-radius:4px;font-weight:600;" '
            f'title="Positive (+{score:.2f})">{escaped}</span>'
        )
    if polarity == "negative":
        return (
            f'<span style="background:#FCF0F0;color:#B23333;border:1px solid #F2C2C2;'
            f'padding:0 4px;border-radius:4px;font-weight:600;" '
            f'title="Negative (-{abs(score):.2f})">{escaped}</span>'
        )
    return (
        f'<span style="background:#FBF6EC;color:#8C5A00;border:1px solid #EBD7A7;'
        f'padding:0 4px;border-radius:4px;font-weight:600;" '
        f'title="Neutral / Hedging ({score:.2f})">{escaped}</span>'
    )


def explain_text(text: str, model_dir: str, model_name: str = "balanced_logistic_regression"):
    """
    Compute 3-class token and bigram attribution honestly and return:
      - highlighted_html: HTML string spotlighting high-signal positive / neutral / negative spans
      - top_positive: list of (term, score)
      - top_negative: list of (term, score)
      - top_neutral: list of (term, score)
    """
    effective_model = "balanced_logistic_regression" if model_name in ("distilbert", "transformer") else model_name
    vectorizer, model, feature_names, feat_to_idx = _get_artifacts(model_dir, effective_model)
    if not model or not hasattr(model, "coef_"):
        return {
            "highlighted_html": html.escape(text),
            "top_positive": [],
            "top_negative": [],
            "top_neutral": [],
        }

    classes = [str(c).lower() for c in model.classes_]
    pos_idx = classes.index("positive") if "positive" in classes else 2
    neg_idx = classes.index("negative") if "negative" in classes else 0
    neu_idx = classes.index("neutral") if "neutral" in classes else None

    def _classify_term(term: str, is_bigram: bool = False):
        """Determine honest dominant 3-class direction so neutral hedges never invert."""
        idx = feat_to_idx.get(term)
        if idx is None:
            return None, 0.0
        p = float(model.coef_[pos_idx][idx])
        n = float(model.coef_[neg_idx][idx])
        u = float(model.coef_[neu_idx][idx]) if neu_idx is not None else -99.0

        neu_edge = u - max(p, n)
        if neu_idx is not None and neu_edge > (0.65 if is_bigram else 0.90):
            return "neutral", round(neu_edge, 2)

        # Positive only when positive beats negative AND is not outweighed by neutral weight
        pos_edge = p - max(n, u * 0.85 if neu_idx is not None else n)
        if p > 0.35 and (p - n) > (0.65 if is_bigram else 1.25) and p >= u:
            return "positive", round(p - n, 2)

        # Negative when negative dominates positive substantially (and beats neutral or ties neg/neu anti-pos)
        if (n - p) > (0.75 if is_bigram else 1.35) and n > 0.45 and neu_edge < 0.45:
            return "negative", round(n - p, 2)

        return None, 0.0

    # Extract ordered word spans preserving exact original punctuation & spacing
    word_matches = list(re.finditer(r"[A-Za-z0-9']+", text))
    highlighted_parts = []
    cursor = 0
    i = 0
    while i < len(word_matches):
        m = word_matches[i]
        if m.start() > cursor:
            highlighted_parts.append(html.escape(text[cursor:m.start()]))

        clean_curr = clean_text(m.group(0))
        matched_bigram = False
        if i + 1 < len(word_matches):
            m_next = word_matches[i + 1]
            between = text[m.end():m_next.start()]
            if between.strip() == "":
                clean_next = clean_text(m_next.group(0))
                if clean_curr and clean_next:
                    bigram_key = f"{clean_curr.split()[-1]} {clean_next.split()[0]}"
                    pol, sc = _classify_term(bigram_key, is_bigram=True)
                    if pol is not None:
                        highlighted_parts.append(_span_badge_html(text[m.start():m_next.end()], pol, sc))
                        cursor = m_next.end()
                        i += 2
                        matched_bigram = True
        if matched_bigram:
            continue

        pol, sc = (None, 0.0)
        for sub_tok in (clean_curr.split() if clean_curr else [m.group(0).lower()]):
            cand_pol, cand_sc = _classify_term(sub_tok, is_bigram=False)
            if cand_pol is not None:
                pol, sc = cand_pol, cand_sc
                break

        if pol is not None:
            highlighted_parts.append(_span_badge_html(m.group(0), pol, sc))
        else:
            highlighted_parts.append(html.escape(m.group(0)))

        cursor = m.end()
        i += 1

    if cursor < len(text):
        highlighted_parts.append(html.escape(text[cursor:]))

    # Rank active unigrams + bigrams honestly using 3-class dominance
    cleaned_full = clean_text(text)
    top_pos, top_neg, top_neu = [], [], []
    if cleaned_full.strip():
        x_row = vectorizer.transform([cleaned_full])
        nz_indices = x_row.nonzero()[1]
        pos_cands, neg_cands, neu_cands = [], [], []
        for idx in nz_indices:
            term = str(feature_names[idx])
            is_bi = " " in term
            pol, sc = _classify_term(term, is_bigram=is_bi)
            if pol == "positive":
                pos_cands.append((term, sc))
            elif pol == "negative":
                neg_cands.append((term, sc))
            elif pol == "neutral":
                neu_cands.append((term, sc))

        top_pos = sorted(pos_cands, key=lambda x: x[1], reverse=True)[:5]
        top_neg = sorted(neg_cands, key=lambda x: x[1], reverse=True)[:5]
        top_neu = sorted(neu_cands, key=lambda x: x[1], reverse=True)[:4]

    return {
        "highlighted_html": "".join(highlighted_parts),
        "top_positive": top_pos,
        "top_negative": top_neg,
        "top_neutral": top_neu,
    }
