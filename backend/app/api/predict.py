from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.db import crud
from app.schemas import ReviewCreate, PredictionResponse, BatchPredictRequest, BatchPredictionItem
from app.ml.preprocessing import clean_text
import joblib
import os

router = APIRouter()

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "models")

# Load model artifacts safely
vectorizer = joblib.load(os.path.join(MODELS_DIR, 'tfidf_vectorizer.joblib'))
loaded_models = {
    'logistic_regression': joblib.load(os.path.join(MODELS_DIR, 'logistic_regression.joblib')),
    'balanced_logistic_regression': joblib.load(os.path.join(MODELS_DIR, 'balanced_logistic_regression.joblib')),
    'linearsvc': joblib.load(os.path.join(MODELS_DIR, 'linearsvc.joblib'))
}


def _predict_single(text: str, model_name: str):
    """Internal helper to clean text, vectorize, and run inference with valid confidence & class probabilities."""
    cleaned = clean_text(text)
    if not cleaned.strip():
        return "neutral", None, None, cleaned

    if model_name.lower() == "distilbert":
        try:
            from app.ml.distilbert_model import predict_distilbert
            pred, conf, all_scores = predict_distilbert(text)
            return pred, conf, all_scores, cleaned
        except Exception:
            # Fallback to balanced logistic regression if DistilBERT is not downloaded/available
            model_name = "balanced_logistic_regression"

    model = loaded_models.get(model_name, loaded_models['balanced_logistic_regression'])

    features = vectorizer.transform([cleaned])
    pred = model.predict(features)[0]

    conf = None
    proba_dict = None
    # Calculate genuine probability only when supported by the model
    if hasattr(model, 'predict_proba'):
        probs = model.predict_proba(features)[0]
        proba_dict = {str(cls).lower(): round(float(p), 4) for cls, p in zip(model.classes_, probs)}
        conf = round(float(max(probs)), 4)
    # LinearSVC does not provide calibrated probabilities; leave conf and proba_dict as None

    return pred, conf, proba_dict, cleaned


@router.post("/", response_model=PredictionResponse)
def predict_sentiment(review_req: ReviewCreate, db: Session = Depends(get_db)):
    if not review_req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    model_to_use = review_req.get_model()
    if model_to_use not in loaded_models and model_to_use.lower() != "distilbert":
        model_to_use = 'balanced_logistic_regression'

    pred, conf, proba_dict, cleaned = _predict_single(review_req.text, model_to_use)

    db_review = crud.create_review(db, text=review_req.text, product=review_req.product)
    crud.create_prediction(
        db,
        review_id=db_review.id,
        sentiment=pred,
        confidence=conf,
        model_used=model_to_use
    )

    return {
        "review_id": db_review.id,
        "sentiment": pred,
        "confidence": conf,
        "class_probabilities": proba_dict,
        "model_used": model_to_use,
        "clean_text": cleaned
    }


@router.post("/batch", response_model=List[BatchPredictionItem])
def predict_sentiment_batch(batch_req: BatchPredictRequest, db: Session = Depends(get_db)):
    if not batch_req.texts:
        raise HTTPException(status_code=400, detail="Texts list cannot be empty.")

    model_to_use = batch_req.get_model()
    if model_to_use not in loaded_models and model_to_use.lower() != "distilbert":
        model_to_use = 'balanced_logistic_regression'

    results = []
    for text in batch_req.texts:
        if not str(text).strip():
            results.append({
                "review_id": None,
                "text": text,
                "sentiment": "neutral",
                "confidence": None,
                "model_used": model_to_use
            })
            continue

        pred, conf, _, _ = _predict_single(text, model_to_use)

        db_review = crud.create_review(db, text=text, product=batch_req.product)
        crud.create_prediction(
            db,
            review_id=db_review.id,
            sentiment=pred,
            confidence=conf,
            model_used=model_to_use
        )

        results.append({
            "review_id": db_review.id,
            "text": text,
            "sentiment": pred,
            "confidence": conf,
            "model_used": model_to_use
        })

    return results
