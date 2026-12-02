"""
data_loader.py
──────────────
High-performance cached data and metadata loaders for the processed Amazon Reviews dataset.
"""

import json
import os
import pandas as pd
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "backend", "data", "processed", "amazon_all_beauty_reviews.csv")
DATASET_INFO_PATH = os.path.join(BASE_DIR, "backend", "data", "processed", "dataset_info.json")
EVAL_RESULTS_PATH = os.path.join(BASE_DIR, "backend", "models", "evaluation_results.json")


@st.cache_data(show_spinner=False)
def load_dataset_metadata() -> dict:
    """Load corpus summary counts and class distribution from dataset_info.json."""
    if os.path.exists(DATASET_INFO_PATH):
        try:
            with open(DATASET_INFO_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "final_usable_rows": 85663,
        "class_distribution": {
            "positive": {"count": 60474, "percentage": 70.6},
            "neutral": {"count": 7022, "percentage": 8.2},
            "negative": {"count": 18167, "percentage": 21.21},
        },
    }


@st.cache_data(show_spinner=False)
def load_eval_results() -> list:
    """Load held-out model benchmark results from evaluation_results.json."""
    if os.path.exists(EVAL_RESULTS_PATH):
        try:
            with open(EVAL_RESULTS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


@st.cache_data(show_spinner=False)
def load_historical_dataset(sample_limit: int = None) -> pd.DataFrame:
    """
    Loads processed real Amazon Reviews dataset with caching.
    Loads the full dataset by default.
    """
    if not os.path.exists(DATA_PATH):
        return pd.DataFrame()

    read_kwargs = {
        "dtype": {
            "review_id": str,
            "text": str,
            "title": str,
            "product": str,
            "category": str,
            "price": str,
            "date": str,
            "clean_text": str,
            "source": str,
        }
    }
    if sample_limit is not None:
        read_kwargs["nrows"] = sample_limit

    df = pd.read_csv(DATA_PATH, **read_kwargs)

    df["text"] = df["text"].fillna("")
    df["title"] = df["title"].fillna("")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(5.0)
    df["helpful_votes"] = pd.to_numeric(df["helpful_votes"], errors="coerce").fillna(0).astype(int)
    df["verified_purchase"] = (
        df["verified_purchase"]
        .map({True: True, False: False, "True": True, "False": False, "true": True, "false": False, 1: True, 0: False})
        .fillna(False)
        .astype(bool)
    )
    df["product"] = df["product"].fillna("Unknown")
    df["sentiment"] = df["sentiment"].fillna("neutral").str.lower()
    df["date_dt"] = pd.to_datetime(df["date"], errors="coerce")

    return df


def filter_dataset(
    df: pd.DataFrame,
    selected_products=None,
    selected_ratings=None,
    selected_sentiments=None,
    verified_only=False,
    search_query: str = "",
    date_from=None,
    date_to=None,
) -> pd.DataFrame:
    """Apply interactive filters to the dataset safely (literal search + optional date bounds)."""
    filtered = df

    if selected_products and "All" not in selected_products:
        filtered = filtered[filtered["product"].isin(selected_products)]

    if selected_ratings and "All" not in selected_ratings:
        numeric_ratings = [
            float(str(r).replace("★", "").strip())
            for r in selected_ratings
            if str(r).replace("★", "").strip().replace(".", "", 1).isdigit()
        ]
        if numeric_ratings:
            filtered = filtered[filtered["rating"].isin(numeric_ratings)]

    if selected_sentiments and "All" not in selected_sentiments:
        clean_sents = [str(s).lower() for s in selected_sentiments]
        filtered = filtered[filtered["sentiment"].isin(clean_sents)]

    if verified_only:
        filtered = filtered[filtered["verified_purchase"] == True]

    if "date_dt" in filtered.columns:
        if date_from is not None:
            filtered = filtered[filtered["date_dt"] >= pd.Timestamp(date_from)]
        if date_to is not None:
            filtered = filtered[filtered["date_dt"] <= pd.Timestamp(date_to) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)]

    if search_query and search_query.strip():
        q = search_query.strip().lower()
        filtered = filtered[
            filtered["text"].str.lower().str.contains(q, na=False, regex=False) |
            filtered["title"].str.lower().str.contains(q, na=False, regex=False)
        ]

    return filtered
