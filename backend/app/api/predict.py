import time
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.db import crud, models as db_models
from app.schemas import (
    ReviewCreate,
    PredictionResponse,
    BatchPredictRequest,
    BatchPredictionItem,
    ComparePredictRequest,
    ComparePredictResponse,
)
from app.ml.preprocessing import clean_text
from app.ml.registry import get_tfidf_artifacts

router = APIRouter()

_CLASSICAL_COMPARE_SPECS = [
    ("balanced_logistic_regression", "Balanced LR", "production"),
    ("logistic_regression", "Standard LR", "baseline"),
    ("linearsvc", "LinearSVC", "svm"),
]


def _score_tfidf_model(model, features):
    """Run prediction and optional calibrated probabilities on pre-transformed TF-IDF features."""
    pred = str(model.predict(features)[0])
    conf = None
    proba_dict = None
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(features)[0]
        proba_dict = {str(cls).lower(): round(float(p), 4) for cls, p in zip(model.classes_, probs)}
        conf = round(float(max(probs)), 4)
    return pred, conf, proba_dict


def _predict_single(text: str, model_name: str):
    """Clean text, run inference, and return (pred, conf, proba_dict, cleaned, actual_model_used)."""
    vectorizer, loaded_models = get_tfidf_artifacts()
    cleaned = clean_text(text)
    if not cleaned.strip():
        return "neutral", None, None, cleaned, model_name

    actual_model = model_name
    if model_name.lower() == "distilbert":
        try:
            from app.ml.distilbert_model import predict_distilbert
            pred, conf, all_scores = predict_distilbert(text)
            return pred, conf, all_scores, cleaned, "distilbert"
        except Exception:
            # Report the real fallback engine transparently
            actual_model = "balanced_logistic_regression"

    if actual_model not in loaded_models:
        actual_model = "balanced_logistic_regression"
    features = vectorizer.transform([cleaned])
    pred, conf, proba_dict = _score_tfidf_model(loaded_models[actual_model], features)
    return pred, conf, proba_dict, cleaned, actual_model


@router.post("/", response_model=PredictionResponse)
def predict_sentiment(review_req: ReviewCreate, db: Session = Depends(get_db)):
    if not review_req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    _, loaded_models = get_tfidf_artifacts()
    requested_model = review_req.get_model()
    if requested_model not in loaded_models and requested_model.lower() != "distilbert":
        requested_model = "balanced_logistic_regression"

    pred, conf, proba_dict, cleaned, actual_model = _predict_single(review_req.text, requested_model)

    review_id = None
    if review_req.persist:
        db_review = crud.create_review(db, text=review_req.text, product=review_req.product)
        crud.create_prediction(
            db,
            review_id=db_review.id,
            sentiment=pred,
            confidence=conf,
            model_used=actual_model,
        )
        review_id = db_review.id

    return {
        "review_id": review_id,
        "sentiment": pred,
        "confidence": conf,
        "class_probabilities": proba_dict,
        "model_used": actual_model,
        "clean_text": cleaned,
    }


@router.post("/compare", response_model=ComparePredictResponse)
def compare_sentiment_models(req: ComparePredictRequest, db: Session = Depends(get_db)):
    """Evaluate all three classical TF-IDF classifiers (and optionally DistilBERT) in one pass."""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    t0 = time.perf_counter()
    vectorizer, loaded_models = get_tfidf_artifacts()
    cleaned = clean_text(req.text)
    features = vectorizer.transform([cleaned]) if cleaned.strip() else None

    model_results = []
    for key, display_name, role in _CLASSICAL_COMPARE_SPECS:
        model = loaded_models.get(key)
        if model is None:
            model_results.append({
                "model_name": key,
                "display_name": display_name,
                "sentiment": "unavailable",
                "confidence": None,
                "class_probabilities": None,
                "role": role,
                "available": False,
                "error": "Model artifact not loaded",
            })
            continue
        if features is None:
            model_results.append({
                "model_name": key,
                "display_name": display_name,
                "sentiment": "neutral",
                "confidence": None,
                "class_probabilities": None,
                "role": role,
                "available": True,
                "error": None,
            })
            continue
        pred, conf, proba = _score_tfidf_model(model, features)
        model_results.append({
            "model_name": key,
            "display_name": display_name,
            "sentiment": pred,
            "confidence": conf,
            "class_probabilities": proba,
            "role": role,
            "available": True,
            "error": None,
        })

    if req.include_distilbert:
        try:
            from app.ml.distilbert_model import predict_distilbert
            d_pred, d_conf, d_probs = predict_distilbert(req.text)
            model_results.append({
                "model_name": "distilbert",
                "display_name": "DistilBERT",
                "sentiment": d_pred,
                "confidence": d_conf,
                "class_probabilities": d_probs,
                "role": "transformer",
                "available": True,
                "error": None,
            })
        except Exception as exc:
            model_results.append({
                "model_name": "distilbert",
                "display_name": "DistilBERT",
                "sentiment": "unavailable",
                "confidence": None,
                "class_probabilities": None,
                "role": "transformer",
                "available": False,
                "error": str(exc)[:140],
            })

    available_items = [m for m in model_results if m["available"]]
    primary_item = next((m for m in available_items if m["model_name"] == "balanced_logistic_regression"), available_items[0])
    std_item = next((m for m in available_items if m["model_name"] == "logistic_regression"), None)

    distinct_preds = {m["sentiment"].lower() for m in available_items}
    consensus_count = sum(1 for m in available_items if m["sentiment"].lower() == primary_item["sentiment"].lower())
    imbalance_catch = bool(std_item and std_item["sentiment"].lower() != primary_item["sentiment"].lower())

    review_id = None
    if req.persist:
        db_review = crud.create_review(db, text=req.text, product=req.product)
        crud.create_prediction(
            db,
            review_id=db_review.id,
            sentiment=primary_item["sentiment"],
            confidence=primary_item["confidence"],
            model_used=primary_item["model_name"],
        )
        review_id = db_review.id

    return {
        "review_id": review_id,
        "primary_model": primary_item["model_name"],
        "primary_sentiment": primary_item["sentiment"],
        "primary_confidence": primary_item["confidence"],
        "class_probabilities": primary_item["class_probabilities"],
        "consensus_count": consensus_count,
        "total_compared": len(available_items),
        "models_diverged": len(distinct_preds) > 1,
        "imbalance_catch": imbalance_catch,
        "clean_text": cleaned,
        "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        "models": model_results,
    }


@router.post("/batch", response_model=List[BatchPredictionItem])
def predict_sentiment_batch(batch_req: BatchPredictRequest, db: Session = Depends(get_db)):
    if not batch_req.texts:
        raise HTTPException(status_code=400, detail="Texts list cannot be empty.")

    vectorizer, loaded_models = get_tfidf_artifacts()
    model_to_use = batch_req.get_model()
    if model_to_use not in loaded_models and model_to_use.lower() != "distilbert":
        model_to_use = "balanced_logistic_regression"

    cleaned_texts = [clean_text(t) for t in batch_req.texts]
    non_empty_indices = [
        i for i, (raw_t, cln) in enumerate(zip(batch_req.texts, cleaned_texts))
        if str(raw_t).strip() and cln.strip()
    ]

    preds_map = {}
    actual_models_map = {}

    if non_empty_indices:
        if model_to_use.lower() == "distilbert":
            for i in non_empty_indices:
                pred, conf, _, _, act_m = _predict_single(batch_req.texts[i], "distilbert")
                preds_map[i] = (pred, conf)
                actual_models_map[i] = act_m
        else:
            model = loaded_models[model_to_use]
            batch_features = vectorizer.transform([cleaned_texts[i] for i in non_empty_indices])
            batch_preds = model.predict(batch_features)
            batch_confs = model.predict_proba(batch_features).max(axis=1) if hasattr(model, "predict_proba") else None
            for pos, orig_idx in enumerate(non_empty_indices):
                conf_val = round(float(batch_confs[pos]), 4) if batch_confs is not None else None
                preds_map[orig_idx] = (str(batch_preds[pos]), conf_val)
                actual_models_map[orig_idx] = model_to_use

    rev_by_idx = {}
    if batch_req.persist:
        # Single atomic SQLite commit across the whole batch when persistence is enabled
        db_reviews = []
        for i, raw_text in enumerate(batch_req.texts):
            if str(raw_text).strip():
                rev = db_models.Review(text=raw_text, product=batch_req.product)
                db.add(rev)
                db_reviews.append((i, rev))

        db.flush()

        for i, rev in db_reviews:
            pred_s, conf_s = preds_map.get(i, ("neutral", None))
            act_m = actual_models_map.get(i, model_to_use)
            db.add(
                db_models.Prediction(
                    review_id=rev.id,
                    sentiment=pred_s,
                    confidence=conf_s,
                    model_used=act_m,
                )
            )
        db.commit()
        rev_by_idx = {i: rev for i, rev in db_reviews}

    results = []
    for i, raw_text in enumerate(batch_req.texts):
        rev = rev_by_idx.get(i)
        pred_s, conf_s = preds_map.get(i, ("neutral", None))
        act_m = actual_models_map.get(i, model_to_use)
        results.append({
            "review_id": rev.id if rev else None,
            "text": raw_text,
            "sentiment": pred_s,
            "confidence": conf_s,
            "model_used": act_m,
        })

    return results
