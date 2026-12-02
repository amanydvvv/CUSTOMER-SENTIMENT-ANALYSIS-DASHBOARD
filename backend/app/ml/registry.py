"""
registry.py
───────────
Shared, thread-safe lazy loader for trained TF-IDF vectorizer and classical classifiers.
Prevents duplicate joblib artifact loading across FastAPI routers.
"""

import os
import threading
import joblib

DEFAULT_MODELS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "models",
)

_LOCK = threading.Lock()
_CACHE = {}


def get_tfidf_artifacts(models_dir: str | None = None):
    """Return cached (vectorizer, loaded_models_dict) safely across threads."""
    resolved = os.path.abspath(models_dir or DEFAULT_MODELS_DIR)
    if resolved not in _CACHE:
        with _LOCK:
            if resolved not in _CACHE:
                vectorizer = joblib.load(os.path.join(resolved, "tfidf_vectorizer.joblib"))
                loaded_models = {
                    "logistic_regression": joblib.load(os.path.join(resolved, "logistic_regression.joblib")),
                    "balanced_logistic_regression": joblib.load(
                        os.path.join(resolved, "balanced_logistic_regression.joblib")
                    ),
                    "linearsvc": joblib.load(os.path.join(resolved, "linearsvc.joblib")),
                }
                _CACHE[resolved] = (vectorizer, loaded_models)
    return _CACHE[resolved]
