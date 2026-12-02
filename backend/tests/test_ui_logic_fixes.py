import os
import sys
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from frontend.components.aspect_analyzer import (
    extract_aspects_and_issues,
    extract_top_negative_phrases,
)
from frontend.components.pain_point_section import analyze_negative_aspects
from frontend.components.sidebar_filters import (
    build_sku_stats_cached,
    get_filtered_sku_catalog,
)
from frontend.components.vibe_meter import compute_rating_distribution
from frontend.data_loader import filter_dataset
from frontend.ui_utils import compute_clean_quarter_ticks
from frontend.unseen_review_loader import load_true_heldout_corpus


def test_critical_defect_escalates_even_on_neutral_or_high_rating():
    text = (
        "The moisturizer arrived with a broken pump and leaked inside the box, "
        "but the texture itself is very soothing on sensitive skin."
    )
    res = extract_aspects_and_issues(text, sentiment="neutral", rating=5.0)
    assert res["primary_aspect"] == "Packaging"
    assert res["issue"] == "Defective Pump / Dispenser"
    assert res["priority"] == "HIGH"
    assert "sealing integrity" in res["suggested_action"].lower()


def test_word_boundary_and_negation_prevent_false_positives():
    cap_res = extract_aspects_and_issues(
        "The salon stylist was very capable and gave soft shiny curls.",
        sentiment="positive",
        rating=5.0,
    )
    assert "Packaging" not in cap_res["all_aspects"]

    negated_res = extract_aspects_and_issues(
        "No burning, no allergic reaction, and it never leaked during travel. Absorbs smoothly.",
        sentiment="positive",
        rating=5.0,
    )
    assert negated_res["issue"] != "Adverse Skin Reaction"
    assert negated_res["issue"] != "Leaking / Broken Seal"
    assert negated_res["priority"] == "LOW"


def test_usability_and_performance_have_specific_rules_and_actions():
    usability = extract_aspects_and_issues(
        "Way too greasy and sticky cream, hard to apply evenly.",
        sentiment="negative",
        rating=1.0,
    )
    assert usability["primary_aspect"] == "Usability & Application"
    assert usability["issue"] == "Application & Texture Friction"
    assert "texture absorption" in usability["suggested_action"].lower()

    perf = extract_aspects_and_issues(
        "Great shade at first but it faded quickly and didn't last two hours.",
        sentiment="negative",
        rating=2.0,
    )
    assert perf["primary_aspect"] == "Performance"
    assert perf["issue"] == "Low Efficacy / Longevity"
    assert "longevity" in perf["suggested_action"].lower()


def test_packaging_leaks_receive_high_priority_in_pain_point_summary():
    df_neg = pd.DataFrame([
        {"text": "Bottle leaked everywhere and seal was broken.", "rating": 1.0},
        {"text": "Unsealed cap spilled half the lotion.", "rating": 1.0},
        {"text": "Awful smell and terrible watery cream.", "rating": 1.0},
        {"text": "Awful quality cream.", "rating": 1.0},
        {"text": "Expired lotion with bad quality.", "rating": 1.0},
        {"text": "Terrible quality product.", "rating": 1.0},
        {"text": "Product did not work at all.", "rating": 1.0},
        {"text": "Poor quality serum.", "rating": 1.0},
        {"text": "Cheap watery lotion.", "rating": 1.0},
        {"text": "Terrible formula.", "rating": 1.0},
        {"text": "Awful texture and expired formula.", "rating": 1.0},
    ])
    summary, _, _ = analyze_negative_aspects.__wrapped__(df_neg)
    pkg = next(item for item in summary if item["aspect"] == "Packaging")
    assert pkg["priority"] == "HIGH"
    assert "Leaking" in pkg["issue"]


def test_compute_clean_quarter_ticks_avoids_final_tick_crowding():
    quarters = [f"{y}Q{q}" for y in range(2012, 2024) for q in range(1, 5)][:40]
    ticks = compute_clean_quarter_ticks(quarters, max_ticks=4)
    indices = [quarters.index(t) for t in ticks]
    assert indices[0] == 0
    assert indices[-1] == len(quarters) - 1
    assert all(b - a >= 7 for a, b in zip(indices, indices[1:]))


def test_compute_rating_distribution_matches_star_buckets():
    df = pd.DataFrame({"rating": [5.0, 5.0, 5.0, 4.0, 3.0, 1.0]})
    dist = compute_rating_distribution(df)
    assert dist == {"avoid": 16.7, "mixed": 16.7, "buy": 16.7, "toptier": 50.0}


def test_filter_dataset_literal_search_star_pills_and_dates():
    df = pd.DataFrame([
        {
            "product": "B001",
            "rating": 1.0,
            "sentiment": "negative",
            "verified_purchase": True,
            "title": "Pump (broken)",
            "text": "The pump (broken) leaked inside package?",
            "date_dt": pd.Timestamp("2020-05-01"),
        },
        {
            "product": "B002",
            "rating": 5.0,
            "sentiment": "positive",
            "verified_purchase": False,
            "title": "Soft cream?",
            "text": "Leaves skin soft",
            "date_dt": pd.Timestamp("2022-06-15"),
        },
    ])
    res_lit = filter_dataset(df, search_query="pump (broken", selected_ratings=["1★"])
    assert len(res_lit) == 1 and res_lit.iloc[0]["product"] == "B001"

    res_date = filter_dataset(df, date_from="2021-01-01", date_to="2023-01-01")
    assert len(res_date) == 1 and res_date.iloc[0]["product"] == "B002"


def test_beauty_failure_rules_and_phrase_extraction():
    odor = extract_aspects_and_issues("Has an overpowering chemical smell that lingers.", sentiment="negative", rating=1.0)
    texture = extract_aspects_and_issues("Pad felt super scratchy and coarse on cheeks.", sentiment="negative", rating=1.0)
    durable = extract_aspects_and_issues("Handle fell apart and ripped after three uses.", sentiment="negative", rating=2.0)
    mismatch = extract_aspects_and_issues("Wrong shade, completely not as described in photos.", sentiment="negative", rating=2.0)

    assert odor["issue"] == "Unpleasant / Chemical Odor"
    assert texture["issue"] == "Harsh / Rough Texture"
    assert durable["issue"] == "Weak Durability / Fragile"
    assert mismatch["issue"] == "Not as Described / Mismatch"

    terms = extract_top_negative_phrases(
        [
            "Super scratchy coarse towel, scratchy seams.",
            "Way too scratchy and harsh texture on skin.",
        ],
        top_k=3,
    )
    assert "scratchy" in terms


def test_sidebar_sku_catalog_filtering_and_sorting():
    df_raw = pd.DataFrame([
        {"product": "B_HIGH_NEG", "rating": 2.0, "sentiment": "negative"} for _ in range(12)
    ] + [
        {"product": "B_POPULAR", "rating": 5.0, "sentiment": "positive"} for _ in range(55)
    ] + [
        {"product": "B_SMALL", "rating": 1.0, "sentiment": "negative"} for _ in range(4)
    ])
    stats = build_sku_stats_cached.__wrapped__(df_raw)
    opts_10, lookup_10, count_10 = get_filtered_sku_catalog(stats, min_reviews=10, sort_by="Highest Complaint %")
    assert count_10 == 2
    assert lookup_10[opts_10[0]] == "B_HIGH_NEG"

    opts_50, lookup_50, count_50 = get_filtered_sku_catalog(stats, min_reviews=50, sort_by="Most Reviewed")
    assert count_50 == 1
    assert lookup_50[opts_50[0]] == "B_POPULAR"


def test_heldout_loader_has_zero_training_overlap():
    from sklearn.model_selection import train_test_split
    from backend.app.ml.preprocessing import preprocess_df

    raw_csv = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "data",
            "processed",
            "amazon_all_beauty_reviews.csv",
        )
    )
    assert os.path.exists(raw_csv)
    test_df = load_true_heldout_corpus()
    df_full = pd.read_csv(
        raw_csv,
        dtype={
            "review_id": str, "text": str, "title": str,
            "product": str, "category": str, "price": str,
            "date": str, "clean_text": str, "source": str,
        },
    )
    df_full["text"] = df_full["text"].fillna("")
    df_full["sentiment"] = df_full["sentiment"].fillna("neutral").str.lower()
    full_clean = preprocess_df(df_full)
    train_df, expected_test_df = train_test_split(
        full_clean,
        test_size=0.2,
        random_state=42,
        stratify=full_clean["sentiment"],
    )
    assert len(test_df) == len(expected_test_df)
    assert set(expected_test_df.index).isdisjoint(set(train_df.index))
    assert test_df["clean_text"].tolist() == expected_test_df["clean_text"].tolist()


def test_distilbert_topk_none_and_honest_api_fallback():
    from fastapi.testclient import TestClient
    from unittest.mock import patch
    from app.main import app
    from app.ml.distilbert_model import predict_distilbert

    def _fake_pipe(text):
        return [
            [
                {"label": "label_0", "score": 0.15},
                {"label": "label_1", "score": 0.65},
                {"label": "label_2", "score": 0.20},
            ]
        ]

    with patch("app.ml.distilbert_model._load_pipeline", return_value=_fake_pipe):
        label, conf, probs = predict_distilbert("Decent moisturizer overall")
    assert label == "neutral"
    assert round(conf, 2) == 0.65
    assert round(probs["neutral"], 2) == 0.65

    test_client = TestClient(app)
    with patch("app.ml.distilbert_model.predict_distilbert", side_effect=RuntimeError("mocked gpu error")):
        res = test_client.post(
            "/predict/",
            json={"text": "Cream arrived leaking everywhere", "model_name": "distilbert"},
        )
    assert res.status_code == 200
    body = res.json()
    assert body["model_used"] == "balanced_logistic_regression"


def test_vectorized_batch_predict_and_stats_bounds():
    from fastapi.testclient import TestClient
    from app.main import app

    test_client = TestClient(app)
    res_batch = test_client.post(
        "/predict/batch",
        json={
            "texts": ["Amazing cream for dry skin", "Pump broke and leaked immediately"],
            "model_name": "balanced_logistic_regression",
        },
    )
    assert res_batch.status_code == 200
    data = res_batch.json()
    assert len(data) == 2
    assert all(item["model_used"] == "balanced_logistic_regression" for item in data)
    res_products = test_client.get("/stats/products?limit=5")
    assert res_products.status_code == 200
    assert len(res_products.json()) <= 5
    bad_rev = test_client.get("/reviews?limit=9999")
    assert bad_rev.status_code == 422


def test_load_unseen_reviews_exact_sample_count():
    from frontend.unseen_review_loader import load_unseen_reviews

    loader = getattr(load_unseen_reviews, "__wrapped__", load_unseen_reviews)
    df_25 = loader(n_samples=25, model_name="balanced_logistic_regression", random_state=42)
    assert len(df_25) == 25
    assert set(df_25["sentiment"].unique()).issubset({"positive", "neutral", "negative"})


def test_score_to_verdict_and_caption_contrast():
    from frontend.components.vibe_meter import score_to_verdict
    from frontend.theme import TEXT_CAPTION, TEXT_MUTED, BG_INSET, BG_CARD, BG_SOFT_FILL, BORDER_INPUT

    assert score_to_verdict(89.4)[0] == "Top tier"
    assert score_to_verdict(70.6)[0] == "Buy"
    assert score_to_verdict(45.0)[0] == "Mixed"
    assert score_to_verdict(20.0)[0] == "Avoid"

    def _rel_lum(hex_str):
        vals = [int(hex_str.lstrip("#")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
        lin = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in vals]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    def _contrast(a, b):
        la, lb = _rel_lum(a), _rel_lum(b)
        return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

    assert _contrast(BG_INSET, TEXT_CAPTION) >= 5.0
    assert _contrast(BG_CARD, TEXT_MUTED) >= _contrast(BG_CARD, TEXT_CAPTION)
    assert _contrast(BORDER_INPUT, BG_CARD) >= 3.0
    assert _contrast(BORDER_INPUT, BG_SOFT_FILL) >= 3.0


def test_compare_endpoint_persist_false_and_bigram_attribution():
    from fastapi.testclient import TestClient
    from unittest.mock import patch
    from app.main import app
    from backend.app.ml.keywords import explain_text
    from frontend.unseen_review_loader import pick_heldout_sample

    test_client = TestClient(app)
    before_stats = test_client.get("/stats/").json()
    res_cmp = test_client.post(
        "/predict/compare",
        json={
            "text": "The moisturizer arrived with a broken pump and leaked inside the box, but the texture itself is very soothing on sensitive skin.",
            "include_distilbert": False,
            "persist": False,
        },
    )
    assert res_cmp.status_code == 200
    body = res_cmp.json()
    assert body["review_id"] is None
    assert body["total_compared"] == 3
    assert [m["model_name"] for m in body["models"]] == [
        "balanced_logistic_regression",
        "logistic_regression",
        "linearsvc",
    ]
    after_stats = test_client.get("/stats/").json()
    assert after_stats["total_reviews"] == before_stats["total_reviews"]
    assert after_stats["total_predictions"] == before_stats["total_predictions"]

    # Honest unavailable state when DistilBERT is requested and fails
    with patch("app.ml.distilbert_model.predict_distilbert", side_effect=RuntimeError("offline")):
        res_err = test_client.post(
            "/predict/compare",
            json={"text": "Great cleanser", "include_distilbert": True, "persist": False},
        )
    assert res_err.status_code == 200
    bert_entry = next(m for m in res_err.json()["models"] if m["model_name"] == "distilbert")
    assert bert_entry["available"] is False
    assert bert_entry["sentiment"] == "unavailable"

    models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models"))
    exp = explain_text(
        "Very soothing on sensitive skin, though the pump broke! <script>",
        models_dir,
    )
    assert "<script>" not in exp["highlighted_html"]
    assert "&lt;script&gt;" in exp["highlighted_html"]
    assert "top_neutral" in exp

    s0 = pick_heldout_sample.__wrapped__(0)
    assert s0 is not None and len(s0["text"]) > 0


def test_latency_formatting_and_skeleton_helpers():
    from frontend.ui_utils import format_latency_ms
    from backend.app.ml.keywords import explain_text
    from app.ml.distilbert_model import is_distilbert_cached

    assert format_latency_ms(0.014) == "< 1 ms"
    assert format_latency_ms(0.99) == "< 1 ms"
    assert format_latency_ms(4.4) == "4 ms"
    assert format_latency_ms(1250.2) == "1,250 ms"
    assert isinstance(is_distilbert_cached(), bool)

    models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models"))
    exp = explain_text(
        "Arrived with a broken pump and leaked, but very soothing on skin.",
        models_dir,
    )
    neg_terms = {t for t, _ in exp["top_negative"]}
    neu_terms = {t for t, _ in exp["top_neutral"]}
    pos_terms = {t for t, _ in exp["top_positive"]}
    assert "broken" in neg_terms
    assert "but" not in neg_terms and "but" in neu_terms
    assert "soothing" in pos_terms


def test_remediation_sheet_priority_order_and_stopword_filtering():
    from unittest.mock import patch
    from frontend.components.pain_point_section import render_pain_point_section

    terms = extract_top_negative_phrases(
        [
            "Did not work well and never received refund.",
            "Really did not work, sticky residue.",
        ],
        top_k=4,
    )
    assert "did" not in terms and "work" not in terms and "received" not in terms

    mock_summary = [
        {"aspect": "Price & Value", "count": 50, "share_pct": 12.0, "issue": "Overpriced", "priority": "MEDIUM", "action": "Adjust pricing tier.", "terms": ["expensive"]},
        {"aspect": "Delivery", "count": 20, "share_pct": 5.0, "issue": "Shipping Delay", "priority": "HIGH", "action": "Audit carrier SLA.", "terms": ["late"]},
        {"aspect": "Product <script>", "count": 100, "share_pct": 60.0, "issue": "Formula", "priority": "HIGH", "action": "Inspect batch.", "terms": ["rash"]},
    ]
    df_dummy = pd.DataFrame([{"text": "bad", "sentiment": "negative", "rating": 1.0}])
    captured = []
    with patch("frontend.components.pain_point_section.analyze_negative_aspects", return_value=(mock_summary, [], 1)):
        with patch("frontend.components.pain_point_section.render_html", side_effect=captured.append):
            render_pain_point_section(df_dummy, show_issue_chart=False, key_prefix="test")
    html_out = captured[-1]
    assert "remediation-row" in html_out
    assert "border-left:" not in html_out
    assert "<script>" not in html_out and "&lt;script&gt;" in html_out
    assert html_out.index("Product &lt;script&gt;") < html_out.index("Delivery") < html_out.index("Price &amp; Value")




