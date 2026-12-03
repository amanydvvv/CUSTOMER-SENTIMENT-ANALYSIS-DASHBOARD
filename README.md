# Sentiment Core — Beauty NLP Analytics

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.59+-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.7+-F7931E.svg?logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![DistilBERT](https://img.shields.io/badge/DistilBERT-Multilingual-FFD700.svg?logo=huggingface)](https://huggingface.co/lxyuan/distilbert-base-multilingual-cased-sentiments-student)
[![Tests](https://img.shields.io/badge/Tests-77%20Passed-0B7250.svg)](./pytest.ini)

A modular 3-tier NLP intelligence platform for beauty product sentiment classification, calibrated 3-class probability scoring, aspect-level pain-point extraction, and rating-vs-sentiment mismatch diagnostics. Built with **FastAPI**, **SQLite / SQLAlchemy**, **Scikit-Learn**, **HuggingFace DistilBERT**, **KeyBERT**, and **Streamlit**, trained and evaluated on **85,663** processed **Amazon All Beauty 2023** customer reviews with optional **Google Places API** store review analysis.

---

## System Architecture

```
mini/
├── backend/
│   ├── app/
│   │   ├── main.py                       # FastAPI entrypoint (registers all API routers)
│   │   ├── schemas.py                    # Pydantic schemas (includes 3-class probabilities)
│   │   ├── api/
│   │   │   ├── predict.py                # POST /predict/, /predict/compare, /predict/batch
│   │   │   ├── reviews.py                # GET /reviews/ (filtering & pagination)
│   │   │   ├── stats.py                  # GET /stats/, /stats/keywords/keybert, /stats/keywords/{sentiment}
│   │   │   ├── places.py                 # GET /places/search, GET /places/{id}/analyze
│   │   │   └── auth.py                   # POST /auth/register, /auth/login, GET /auth/me (JWT HS256 RBAC)
│   │   ├── ml/
│   │   │   ├── preprocessing.py          # clean_text() — HTML/URL strip, negation expansion, deduplication
│   │   │   ├── features.py               # TF-IDF (unigrams + bigrams, 10,000 features)
│   │   │   ├── train.py                  # Standard LR, Balanced LR, LinearSVC training pipeline
│   │   │   ├── evaluate.py               # Held-out evaluation (Macro Recall, Macro F1, Confusion Matrix)
│   │   │   ├── registry.py               # Thread-safe lazy loader for TF-IDF & classifier artifacts
│   │   │   ├── keywords.py               # 3-class token/phrase weight attribution & explainability
│   │   │   ├── keybert_extractor.py      # KeyBERT keyphrase extraction (all-MiniLM-L6-v2 + MMR)
│   │   │   └── distilbert_model.py       # DistilBERT multilingual 3-class transformer pipeline
│   │   ├── db/
│   │   │   ├── database.py               # SQLAlchemy engine & SQLite session factory
│   │   │   ├── models.py                 # ORM tables: reviews, predictions, model_metrics, users, query_history
│   │   │   └── crud.py                   # Database CRUD & aggregate query helpers
│   │   └── services/
│   │       └── google_places.py          # Google Places API (Text Search + Place Details)
│   ├── data/
│   │   └── processed/
│   │       ├── amazon_all_beauty_reviews.csv   # 85,663 preprocessed genuine customer reviews
│   │       └── dataset_info.json               # Corpus counts, sampling metadata & class distribution
│   ├── models/                           # Pre-trained TF-IDF & classifier artifacts (.joblib + benchmarks)
│   │   ├── tfidf_vectorizer.joblib
│   │   ├── balanced_logistic_regression.joblib
│   │   ├── logistic_regression.joblib
│   │   ├── linearsvc.joblib
│   │   ├── evaluation_results.json
│   │   └── label_info.json
│   ├── init_db.py                        # Initializes SQLite schema & seeds benchmark metrics
│   ├── migrate_db.py                     # Non-destructive schema migration utility
│   ├── prepare_dataset.py                # Deterministic corpus sampler & cleaner
│   ├── requirements.txt                  # Pinned full dependency list
│   └── tests/                            # 77 automated pytest specs
│       ├── test_api.py                   # Core FastAPI router & inference tests (14 tests)
│       ├── test_auth_and_models.py       # JWT auth, password hashing & model list tests (5 tests)
│       ├── test_phase5_google_places.py  # Places resilience, schema & pulse tests (36 tests)
│       ├── test_preprocessing.py         # Text preprocessing unit tests (5 tests)
│       └── test_ui_logic_fixes.py        # Aspect rules, remediation order & attribution tests (17 tests)
├── docs/
│   ├── CSE7102_Mini_Project_Report.docx  # Full CSE7102 technical report & slide specification
│   ├── PROJECT_SPECIFICATION_AND_REPORT.md
│   └── assets/                           # Architecture diagrams, benchmark charts & UI screenshots
├── frontend/
│   ├── streamlit_app.py                  # Sidebar navigation shell, Warm Stone CSS tokens & Plotly template
│   ├── theme.py                          # Warm Stone Linen & Editorial Espresso color tokens (WCAG 2.2 AA)
│   ├── ui_utils.py                       # Safe HTML normalization & shared header components
│   ├── api_client.py                     # Cached FastAPI HTTP client
│   ├── data_loader.py                    # Cached CSV dataset, metadata & benchmark loaders
│   ├── unseen_review_loader.py           # Stratified 20% held-out split sampler (Parquet cached)
│   ├── components/
│   │   ├── aspect_analyzer.py            # 7-dimension aspect, root-cause issue & action extractor
│   │   ├── sentiment_pulse.py            # SVG Sentiment Pulse ring & 3-class composition panel
│   │   ├── vibe_meter.py                 # Semicircular Purchase Confidence Gauge & Aspect Donut
│   │   ├── mismatch_section.py           # Star rating vs. textual sentiment mismatch diagnostics
│   │   ├── pain_point_section.py         # Root-cause issue chart & priority remediation ledger
│   │   ├── review_feed.py                # Sortable/filterable review diagnostics feed
│   │   ├── sidebar_filters.py            # Shared global corpus & SKU filter rail
│   │   └── live_places_section.py        # Verified venue sentiment inspection component
│   └── pages/
│       ├── 1_overview.py                 # Historical Pulse (default view)
│       ├── 2_live_prediction.py          # Live Inference (consensus, 3-class attribution, batch triage)
│       ├── 4_model_comparison.py         # Benchmark Zoo (metrics, latency & confusion matrices)
│       ├── 5_product_intelligence.py     # Product Insights (SKU volume filter, ASIN drilldown & comparison)
│       └── 0_about.py                    # System Overview (architecture, class rationale & telemetry)
├── .streamlit/
│   ├── config.toml                       # Light theme, typography & server settings
│   └── secrets.toml.example              # Safe template for Streamlit secrets
├── .env.example                          # Environment variable template (GOOGLE_PLACES_API_KEY)
├── pytest.ini                            # Pytest configuration
├── requirements.txt                      # Core runtime requirements
├── run_project.bat                       # Windows 1-click launcher (API :8000 + UI :8501)
├── smoke_test_unseen.py                  # Latency & held-out review split smoke test
└── verify_final_audit.py                 # End-to-end 6-tier system integrity check
```

---

## Dataset

- **Source:** Amazon Reviews 2023 — All Beauty category (`All_Beauty.jsonl.gz`, 701,528 raw records sampled deterministically with `random_seed=42`)
- **Processed Corpus:** **85,663** customer reviews (`37,452` beauty SKUs, `90.2%` verified buyers)
- **Deduplicated ML Pool & Split:** **81,679** unique cleaned reviews → Stratified 80% train (**65,343**) / 20% held-out test (**16,336**, `0%` overlap)
- **Class Distribution:** **70.6%** Positive (60,474) · **21.21%** Negative (18,167) · **8.2%** Neutral (7,022)
- **Labeling Rule:** `1.0–2.0 ★` → `negative`, `3.0 ★` → `neutral`, `4.0–5.0 ★` → `positive`

---

## Model Evaluation & Empirical Benchmark

Evaluated on the **held-out 20% stratified test split (16,336 reviews)**:

| Model | Test Accuracy | Macro Recall *(Decisive)* | Macro Precision | Macro F1 | Weighted F1 | Batch Speed *(per review)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Balanced Logistic Regression** *(Production)* | 79.70% | **70.84%** *(+8.95 pts)* | 65.57% | **0.6677** | 0.8179 | `0.000186 ms` |
| **LinearSVC** | 84.67% | 62.48% | 67.12% | 0.6311 | 0.8285 | `0.000122 ms` |
| **Standard Logistic Regression** | **85.02%** | 61.89% | **68.15%** | 0.6253 | **0.8282** | `0.000122 ms` |
| **DistilBERT Multilingual** | Sequence Transformer | 3-Class Contextual | Contextual | Contextual | Semantic | ~250 ms (CPU) |

### Why Macro Recall Determines Model Selection
Customer feedback datasets exhibit heavy positive skew (~70.6% positive vs. 8.2% neutral). Unweighted classifiers optimize raw accuracy by favoring majority positive labels while missing neutral and negative complaints. Applying balanced inverse-frequency class weights ($w_c = \frac{N}{|C| \cdot N_c}$) in **Balanced Logistic Regression** lifts **Macro Recall from 61.89% to 70.84%** while maintaining fast linear inference and calibrated 3-class probabilities.

---

## Dashboard Pages

| Navigation Route | Module | Key Capabilities |
| :--- | :--- | :--- |
| **Historical Pulse** *(Default)* | `frontend/pages/1_overview.py` | Filterable corpus KPIs, Sentiment Pulse ring, Purchase Confidence gauge, Aspect Friction donut, Quarterly Trajectory (`Volume` / `Positive %` / `3-Class Split`), Star Spread, Root-Cause Remediation cards, and Review Feed |
| **Live Inference** | `frontend/pages/2_live_prediction.py` | Quick preset pills, model selector (Balanced LR, DistilBERT, LinearSVC, Standard LR), calibrated 3-class probabilities bar, TF-IDF word attribution highlights, session history, and batch CSV scoring/export |
| **Benchmark Zoo** | `frontend/pages/4_model_comparison.py` | Model comparison cards, full benchmark dataframe, latency comparison, and Recall % / Raw Counts confusion matrices |
| **Product Insights** | `frontend/pages/5_product_intelligence.py` | SKU volume filter (`10+`, `50+`, `All SKUs`), complaint/rating sorting, ASIN drilldown, SKU timeline vs. verification split, root-cause remediation table, cross-SKU benchmarking, and CSV audit export |
| **System Overview** | `frontend/pages/0_about.py` | Production decision metric rationale, 3-tier technical stack, dataset class distribution, held-out benchmark summary, and navigation guide |

---

## Quick Start

### Option A: Windows 1-Click Launcher
Run **`run_project.bat`** from the project root. It initializes SQLite tables (`backend/init_db.py`), starts FastAPI on port `8000`, and launches Streamlit on port `8501`.

### Option B: Manual CLI Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/amanydvvv/CUSTOMER-SENTIMENT-ANALYSIS-DASHBOARD.git
   cd CUSTOMER-SENTIMENT-ANALYSIS-DASHBOARD
   ```

2. **Install dependencies**
   ```bash
   pip install -r backend/requirements.txt
   ```
   *(Pre-trained `.joblib` models and processed `amazon_all_beauty_reviews.csv` are already included. Run `python backend/app/ml/train.py` only if you want to retrain models from scratch.)*

3. **Initialize the SQLite database**
   ```bash
   python backend/init_db.py
   ```

4. **Start the FastAPI backend (Terminal 1)**
   ```bash
   cd backend
   python -m uvicorn app.main:app --port 8000
   ```
   - Swagger UI: **http://localhost:8000/docs**
   - ReDoc: **http://localhost:8000/redoc**

5. **Start the Streamlit dashboard (Terminal 2)**
   ```bash
   streamlit run frontend/streamlit_app.py --server.port 8501
   ```
   - Dashboard UI: **http://localhost:8501**

---

## Testing & Verification

Run the full 77-test automated suite:
```bash
python -m pytest backend/tests -v
```

Run independent held-out latency & end-to-end system integrity checks:
```bash
python smoke_test_unseen.py
python verify_final_audit.py
```

---

## API Reference

| Method | Endpoint | Schema | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/predict/` | `ReviewCreate` | Single-review sentiment prediction, calibrated confidence & `class_probabilities` |
| `POST` | `/predict/compare` | `ComparePredictRequest` | Side-by-side consensus across all classifiers (+ optional DistilBERT) & imbalance-catch check |
| `POST` | `/predict/batch` | `BatchPredictRequest` | Batch inference over arrays of review texts |
| `GET` | `/reviews/` | Query Params | Paginated stored reviews with sentiment and product filters |
| `GET` | `/stats/` | — | Aggregate DB stats, top linear keywords & class distribution |
| `GET` | `/stats/keywords/keybert` | Query Params | Semantic keyphrase extraction using KeyBERT (MMR) |
| `GET` | `/stats/keywords/{sentiment}` | Path Param | Linear model coefficient keywords by sentiment class |
| `GET` | `/places/search` | Query Params | Search venues via Google Places API (New) |
| `GET` | `/places/{id}/analyze` | Path Param | Ingest & score Google reviews using trained ML models |
| `POST` | `/auth/register` | `UserRegister` | Register user account with bcrypt hashing |
| `POST` | `/auth/login` | `UserLogin` | Authenticate and issue HS256 JWT token |
| `GET` | `/auth/me` | Bearer Token | Retrieve authenticated user profile & role |
| `GET` | `/models/metrics` | — | Stored evaluation benchmarks from SQLite DB |
| `GET` | `/models` | — | List available sentiment models |
| `GET` | `/health` | — | Database, `.joblib` model artifacts & DistilBERT status check |

---

## Configuration & Security

- Copy `.env.example` to `.env` or `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` to supply `GOOGLE_PLACES_API_KEY` for live venue lookup.
- `.gitignore` excludes `.env`, `secrets.toml`, `app.db`, `*.parquet`, `backend/data/raw/`, virtual environments, and bytecode caches.
