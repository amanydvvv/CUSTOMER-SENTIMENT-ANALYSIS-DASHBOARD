# Sentiment Core — Beauty NLP Analytics: CSE7102 Objective Specification & Full Project Report

> **Template Alignment:** Derived directly from the 10 uploaded slides of `FINAL REVIEW TEMPLATE_MINI PROJECT CSE7102.pptx` (Presidency University — School of Computer Science and Engineering).  
> **Repository:** [`https://github.com/amanydvvv/CUSTOMER-SENTIMENT-ANALYSIS-DASHBOARD`](https://github.com/amanydvvv/CUSTOMER-SENTIMENT-ANALYSIS-DASHBOARD)  
> **Latest Verified Code Commit (before report generation):** `056bc34` (`main` branch)

---

## Data Integrity & Zero-Bluffing Statement

Every dataset count, train/test split statistic, classification score, 3×3 confusion matrix cell, inference latency, test count, and UI screenshot in this document comes strictly from observed repository files (`backend/data/processed/dataset_info.json`, `backend/models/label_info.json`, `backend/models/evaluation_results.json`), executed verification suites (`pytest`, `smoke_test_unseen.py`, `verify_final_audit.py`), and live rendered dashboard screenshots. Team metadata fields not present in the codebase or uploaded slides remain explicit `[Placeholder]` entries.

---

## Project & Team Metadata (Template Slides 1–2)

| Template Field | Verified Value / Action Needed |
|---|---|
| **Course / Review** | Mini Project (CSE7102) — Final Review / Final Viva |
| **Review Date (Slide 1)** | `02-12-2026` |
| **Project Working Title** | Sentiment Core — Beauty NLP Analytics (Customer Feedback Intelligence System) |
| **Public GitHub Link** | `https://github.com/amanydvvv/CUSTOMER-SENTIMENT-ANALYSIS-DASHBOARD` |
| **Batch No. & Team ID** | `[Placeholder: Enter Batch No. & Team ID]` |
| **Student Name(s), Roll No(s)., Dept.** | `[Placeholder: Enter Roll No., Student Name, Specialization/Dept]` |
| **Name of the Supervisor** | `[Placeholder: Enter Supervisor Name & Designation]` |

---

## 1. Document Objective & Slide-by-Slide Deliverable Specification

This specification defines **what must be delivered for every slide in `FINAL REVIEW TEMPLATE_MINI PROJECT CSE7102.pptx`** and maps each requirement directly to verified repository evidence:

| Slide # | Section Title | Uploaded Template Requirement | Verified Implementation & Report Scope |
|---|---|---|---|
| **1–2** | Cover & Project Title | University branding, CSE7102 viva date (`02-12-2026`), working title, Batch/Team ID, student table, guide name. | Grounded working title + GitHub repo; explicit `[Placeholder]` fields where personal details are omitted. |
| **3** | Index | Exact 8 headings: Problem statement; Objectives; Methodology and architecture; Implementation; Results and Discussion; GitHub Link; Conclusion; References. | Followed identically in Sections 2–9 below and in [CSE7102_Mini_Project_Report.docx](./CSE7102_Mini_Project_Report.docx). |
| **4** | Problem Statement | Clearly define the problem, existing issue/gap, stakeholders affected, and why solving it matters. | Majority class bias (70.6% positive vs. 8.2% neutral) hides 1–3★ complaints; unweighted baselines collapse on 3★ reviews (11.27% recall) and miss 5★ silent defect risks. |
| **5** | Objectives | List 3–5 clear, measurable objectives directly tied to the problem statement. | 5 quantified targets spanning leakage-free data processing, >70% Macro Recall, 7-dimension aspect triage, sub-millisecond TF-IDF API + Streamlit suite, and full verification. |
| **6** | Literature Understanding | Key existing studies, findings, technologies used, and limitations of prior work. | 9 verified scholarly works (Hou et al. 2024; Wang & Manning 2012; He & Garcia 2009; King & Zeng 2001; Sanh et al. 2019; Grootendorst 2020; Liu 2012; Pang & Lee 2008; Pedregosa et al. 2011). |
| **7** | Methodology & Architecture | Proposed approach, system architecture/block diagram, workflow, major modules, tech stack, component interaction. | 4-tier architecture diagram + streaming ingestion (`701,528 -> 85,663 -> 81,679`) + negation-aware TF-IDF/DistilBERT/Aspect pipeline + FastAPI/SQLite/Streamlit interaction. |
| **8** | Implementation | What is implemented (100%), completed modules/features, technologies, screenshots/code/output, testing status. | Full module breakdown across backend/frontend, 7 live UI screenshots, `77/77` passing `pytest` suite, `smoke_test_unseen.py`, and `verify_final_audit.py`. |
| **9** | Results & Discussion | Result table and comparison graph. | Full metrics table across 16,336 held-out reviews, dual comparison bar chart, 3×3 confusion matrix grid, and verified buyer insights. |
| **10** | GitHub Link | Public link containing PPT, report, code, and IEEE/reference docs. | Verified public GitHub repo (`commit 056bc34`) + repository submission checklist. |
| **11–12** | Conclusion & References | Concise synthesis and structured citations (APA / IEEE format note). | Verified engineering takeaways, honest trade-offs/limitations, future work, and 9 DOI/arXiv-verified references. |

---

## 2. Problem Statement (Slide 4)

E-commerce beauty catalogs accumulate massive volumes of free-text customer feedback describing formula irritation, packaging failures, delivery friction, pricing dissatisfaction, and texture defects. Across our **85,663** processed reviews from **Amazon Reviews 2023 (`All_Beauty`)**, the rating distribution exhibits strong positive skew:

- **Positive (4–5★):** **60,474 reviews (70.60%)** — `5★`: 50,633 (59.11%), `4★`: 9,841 (11.49%)
- **Negative (1–2★):** **18,167 reviews (21.21%)** — `1★`: 12,764 (14.90%), `2★`: 5,403 (6.31%)
- **Neutral (3★):** **7,022 reviews (8.20%)**
- **Mean Rating:** **3.94★** across **37,452** distinct beauty SKUs (`90.2%` / `77,278` Verified buyers vs. `9.8%` / `8,385` Unverified buyers)

Because standard supervised classifiers maximize overall accuracy by leaning toward the majority class, an unweighted baseline (Standard Logistic Regression) reaches **85.02% accuracy** while silently failing to detect **88.73%** of neutral 3-star reviews (`11.27%` recall) and misclassifying **644 true-negative reviews (18.2%)** as completely positive. Additionally, high star ratings frequently coexist with physical defect warnings in text (**Silent Defect Risk**, e.g., a 5★ review stating *"broken pump and leaked inside the box"*). Without imbalance-aware modeling, phrase-level transparency, and prioritized aspect routing, quality engineers, support teams, and product managers lose visibility into recurring safety and fulfillment failures.

---

## 3. Project Objectives (Slide 5)

1. **Build a Zero-Leakage Real-Data Pipeline:** Stream real reviews from `All_Beauty.jsonl.gz` (no synthetic generation), remove duplicate/empty cleaned text prior to stratified 80/20 splitting (`assert len(overlap) == 0`), and restrict classifier features strictly to text (`0` star-rating leakage).
2. **Optimize 3-Class Sensitivity Under Skew:** Train and benchmark Standard Logistic Regression, Balanced Logistic Regression (`class_weight='balanced'`), LinearSVC, and optional DistilBERT on held-out reviews to push **Macro Recall > 70%** and lift neutral complaint recovery.
3. **Deliver Explainable Phrase Attribution & Aspect Remediation:** Pair 3-class coefficient highlighting (positive/negative/neutral drivers) with a 7-dimension, 18-rule regex aspect analyzer and negation guard to auto-prioritize High/Medium/Low operational actions.
4. **Engineer a Modular Full-Stack API & Executive UI:** Serve predictions, multi-model consensus, stats, Google Places live audits, SQLite persistence, and JWT RBAC security through FastAPI (`:8000`) connected cleanly to a 5-page Streamlit dashboard (`:8501`).
5. **Enforce 100% Automated & Visual Quality Verification:** Validate preprocessing invariants, API/auth contracts, UI remediation ordering, unseen-data latency, and responsive layout across desktop/tablet/mobile viewports.

---

## 4. Literature & Research Understanding (Slide 6)

| Study | Approach & Findings | Limitation Addressed in Sentiment Core |
|---|---|---|
| **Hou et al. (2024)** — *Bridging Language and Items for Retrieval and Recommendation* | Released Amazon Reviews 2023 (570M+ reviews, 33 categories) and BLaIR semantic encoders; showed general embeddings lag domain signals. | Raw `All_Beauty` logs contain star skew, duplicates, and lack actionable QA root-cause prioritization. |
| **Wang & Manning (2012)** — *Baselines and Bigrams* (ACL) | Proved unigram+bigram linear classifiers (NB/SVM) are strong baselines because bigrams preserve negation phrases (*"not good"*). | Unweighted linear classifiers still suffer severe minority-class recall drop under imbalanced e-commerce ratings. |
| **He & Garcia (2009)**; **King & Zeng (2001)** — *Imbalanced Data & Rare-Event LR* | Showed raw accuracy hides minority failures and formalized inverse class weighting for imbalanced outcomes. | Directly informs our Macro Recall benchmark criterion and `class_weight='balanced'` Logistic Regression. |
| **Sanh et al. (2019)** — *DistilBERT* (NeurIPS Workshop) | Compressed BERT from 110M to 66M parameters (40% smaller, 60% faster, ~97% GLUE retention). | ~200–500 ms CPU inference latency per review limits corpus-wide scans without a sub-millisecond TF-IDF backbone + fallback. |
| **Grootendorst (2020)**; **Liu (2012)**; **Pang & Lee (2008)** — *KeyBERT & Opinion Mining* | Established aspect-based opinion mining and BERT cosine-similarity keyphrase extraction with MMR. | Extracted n-grams require structured taxonomy mapping (`Product Quality`, `Packaging`, etc.) and remediation guidance for ops teams. |

---

## 5. Methodology and System Architecture (Slide 7)

![Sentiment Core System Architecture](./assets/arch_block_diagram.png)

### Data & Preprocessing Workflow (`prepare_dataset.py`, `preprocessing.py`, `train.py`)
1. **Streaming Ingestion:** `701,528` raw JSONL records read from `All_Beauty.jsonl.gz` -> `89,200` reproducible candidate rows (`seed=42`) -> `3,456` duplicate clean texts & `81` empty clean texts removed -> **`85,663`** clean rows saved to `amazon_all_beauty_reviews.csv` (`36.6 MB`).
2. **Negation-Preserving Normalization (`preprocessing.py`):** Lowercasing, HTML/URL removal, contraction expansion (`don't` -> `do not`, `won't` -> `will not`), punctuation removal, and NLTK English stopword removal excluding `_RETENTION_WORDS` (`not`, `no`, `nor`, `never`, `neither`, `cannot`, `but`, `very`, `too`, `more`, `less`).
3. **Deduplicated Stratified 80/20 Split (`train.py` & `label_info.json`):** Running `preprocess_df()` removes post-normalization duplicates (`85,663 -> 81,679` unique clean texts: `57,136` positive, `17,668` negative, `6,875` neutral). Stratified splitting (`random_state=42`) creates **`65,343` training** and **`16,336` held-out test** records (`0` overlapping texts verified via assertion).

### Feature, Modeling & FastAPI/Streamlit Integration
- **TF-IDF & Supervised Models (`features.py`, `train.py`):** `TfidfVectorizer(ngram_range=(1, 2), max_features=10000, lowercase=True)` fit on training split only (`tfidf_vectorizer.joblib`, `377.5 KB`), feeding `LogisticRegression(max_iter=1000)` (`235.4 KB`), `LogisticRegression(class_weight='balanced', max_iter=1000)` (`235.4 KB`), and `LinearSVC(max_iter=2000)` (`235.3 KB`).
- **DistilBERT & KeyBERT:** Lazy-loaded `lxyuan/distilbert-base-multilingual-cased-sentiments-student` with automatic fallback to `balanced_logistic_regression` on load/runtime errors (`distilbert_model.py`), plus optional `KeyBERT('all-MiniLM-L6-v2')` MMR extractor (`keybert_extractor.py`).
- **3-Class Attribution & 7-Aspect Engine:** `keywords.py` computes honest positive/neutral/negative driver weights; `aspect_analyzer.py` evaluates 7 dimensions and 18 prioritized issue patterns with a 28-character prefix negation guard (`_NEGATION_RE`).
- **FastAPI (`:8000`) & SQLite ORM:** Endpoints `/health`, `/models`, `/models/metrics`, `/predict/`, `/predict/compare`, `/predict/batch`, `/stats/`, `/stats/keywords/{sentiment}`, `/stats/keywords/keybert`, `/reviews/`, `/places/search`, `/places/{id}/analyze`, `/auth/{register,login,me}` backed by `registry.py`, SQLAlchemy ORM (`Review`, `Prediction`, `ModelMetric`, `User`, `QueryHistory`), and HS256 JWT + `bcrypt` RBAC.
- **Streamlit UI (`:8501`):** 5 pages styled with Warm Stone Linen & Editorial Espresso CSS tokens (`theme.py`), consuming `/api` via `api_client.py` and loading held-out records via Parquet cache (`heldout_test_split.parquet`, ~25 ms cached read).

---

## 6. Implementation — 100% Complete with Verified Evidence (Slide 8)

### Implemented Views (Live Screenshots)

| View 1: Historical Pulse & KPIs | Aspect Remediation & Action Priority Ledger |
|---|---|
| ![Historical Pulse](./assets/ui_01_historical_pulse.png) | ![Aspect Remediation](./assets/ui_02_aspect_remediation.png) |

| View 2: Live Single Inference & 3-Class Attribution | View 2: Live Batch Triage Queue |
|---|---|
| ![Live Single Inference](./assets/ui_03_live_inference.png) | ![Batch Triage](./assets/ui_04_batch_triage.png) |

| View 3: Benchmark Zoo | View 4: Product Insights (SKU Drill-Down) |
|---|---|
| ![Benchmark Zoo](./assets/ui_05_benchmark_zoo.png) | ![Product Insights](./assets/ui_06_product_insights.png) |

![System Overview](./assets/ui_07_system_overview.png)

### Verified Automated Testing & Audit Summary (Executed Post-Push)

- **`pytest backend/tests` — 77 / 77 Passed:**
  - `test_api.py`: **14 passed** (32.39s)
  - `test_auth_and_models.py`: **5 passed** (28.86s)
  - `test_phase5_google_places.py`: **36 passed** (7.66s)
  - `test_preprocessing.py`: **5 passed** (4.52s)
  - `test_ui_logic_fixes.py`: **17 passed** (17.82s)
- **`python smoke_test_unseen.py` — PASSED:** Loaded 200 unseen held-out reviews in `328.68 ms`; inferred 50 unseen reviews in `7.98 ms` (`0.1596 ms/review < 25.0 ms` SLA).
- **`python verify_final_audit.py` — `[AUDIT SUCCESS] 100% HEALTHY — SYSTEM IS >= 95% PRODUCTION MATURE`:** Verified Python 3.10.6, `amazon_all_beauty_reviews.csv` (`36.6 MB`, `85,663` rows), all 5 ML artifacts, SQLite DB metrics (`3` seeded records), live FastAPI endpoints, and all 5 Streamlit pages + 6 components.

---

## 7. Results and Discussion (Slide 9)

### Held-Out Benchmark Table (`n = 16,336` Unseen Reviews · Source: `backend/models/evaluation_results.json`)

| Classifier | Accuracy | Macro Recall | Macro Prec. | Macro F1 | Weighted Prec. | Weighted F1 | Neg / Neu / Pos Recall | Latency |
|---|---|---|---|---|---|---|---|---|
| **Standard Logistic Regression** | **85.02%** (`0.850208`) | 61.89% (`0.618935`) | **68.15%** (`0.681506`) | 0.6253 | 82.05% | 0.8282 | 78.49% / 11.27% / **95.91%** | `0.122 µs` |
| **Balanced Logistic Regression (Prod)** | 79.70% (`0.797013`) | **70.84%** (`0.708412`) | 65.57% (`0.655658`) | **0.6677** | **85.05%** | 0.8179 | 75.66% / **52.65%** / 84.20% | `0.186 µs` |
| **LinearSVC** | 84.67% (`0.846658`) | 62.48% (`0.624772`) | 67.12% (`0.671175`) | 0.6311 | 82.00% | **0.8285** | **78.52%** / 13.82% / 95.09% | `0.122 µs` |

![Benchmark Comparison Graph](./assets/benchmark_comparison.png)

![Confusion Matrices](./assets/confusion_matrices.png)

### Key Analytical Findings
1. **+8.95 pts Macro Recall & 4.67× Neutral Sensitivity Recovery:** `Balanced Logistic Regression` lifts Neutral (3★) recall from **11.27% (155/1,375)** to **52.65% (724/1,375)** (`+41.38 pts`) and lifts Macro F1 from **0.6253** to **0.6677** while trading `5.32 pts` of raw accuracy (`85.02% -> 79.70%`).
2. **70.96% Drop in False-Positive Misses on Severe Complaints:** Among `3,534` true negative (1–2★) held-out reviews, unweighted Standard LR misclassified **644 (18.2%)** as completely Positive; Balanced LR cut that dangerous failure mode down to **187 (5.3%)**.
3. **Sub-Millisecond Serving & Verified Buyer Skew:** Batch TF-IDF scoring averages `<0.2 µs/review` across 16,336 held-out texts (`0.1596 ms/review` end-to-end in smoke testing). Verified buyers comprise **90.2%** of the corpus (`77,278`) and post a higher negative rate (`21.6%`) than unverified reviews (`17.4%` across `8,385`), confirming verified-purchase diagnostics in Product Insights.

---

## 8. Public GitHub Repository & Submission Checklist (Slide 10)

- **Public GitHub URL:** [`https://github.com/amanydvvv/CUSTOMER-SENTIMENT-ANALYSIS-DASHBOARD`](https://github.com/amanydvvv/CUSTOMER-SENTIMENT-ANALYSIS-DASHBOARD)
- **Deliverable Checklist (aligned with Slide 10 requirements):**
  - [x] **Source Code (`main`):** Full `/backend`, `/frontend`, `backend/tests/` (`77` tests), `requirements.txt`, and model evaluation JSON/joblib artifacts.
  - [x] **Project Report (`.docx` & `.md`):** [`docs/CSE7102_Mini_Project_Report.docx`](./CSE7102_Mini_Project_Report.docx) & [`docs/PROJECT_SPECIFICATION_AND_REPORT.md`](./PROJECT_SPECIFICATION_AND_REPORT.md).
  - [ ] **Final Presentation PPT (`.pptx`):** `[Placeholder: Export/populate FINAL REVIEW TEMPLATE_MINI PROJECT CSE7102.pptx using this report and upload to docs/ or root before submission.]`

---

## 9. Conclusion & Future Scope (Slide 11)

**Sentiment Core — Beauty NLP Analytics** fulfills all CSE7102 objectives on **85,663** real Amazon All Beauty 2023 reviews across **37,452** SKUs with **0% synthetic data** and **0% train/test leakage**. By elevating Macro Recall to **70.84%** via Balanced Logistic Regression, detecting mixed-polarity and 5★ silent-defect anomalies, and routing complaints through 7 aspect dimensions and 18 failure rules, the system converts noisy text streams into fast (`<1 ms`), transparent operational decisions.

**Future Extensions:** Fine-tuning compact transformers with focal loss on the 65,343 training split for ironies/sarcasm, asynchronous Celery/Redis workers for large CSV jobs, and automated SKU defect alerting webhooks.

---

## 10. References (Slide 12 — Verified APA 7th & IEEE Compatible)

1. Grootendorst, M. (2020). *KeyBERT: Minimal keyword extraction with BERT*. Zenodo. https://doi.org/10.5281/zenodo.4461265
2. He, H., & Garcia, E. A. (2009). Learning from imbalanced data. *IEEE Transactions on Knowledge and Data Engineering*, 21(9), 1263–1284. https://doi.org/10.1109/TKDE.2008.239
3. Hou, Y., Li, J., Fu, X., He, Z., Yan, A., Chen, X., & McAuley, J. (2024). Bridging language and items for retrieval and recommendation (arXiv:2403.03952; Amazon Reviews 2023 Dataset). *arXiv / ACL*. https://arxiv.org/abs/2403.03952
4. King, G., & Zeng, L. (2001). Logistic regression in rare events data. *Political Analysis*, 9(2), 137–163. https://doi.org/10.1093/oxfordjournals.pan.a004868
5. Liu, B. (2012). *Sentiment analysis and opinion mining* (Synthesis Lectures on Human Language Technologies, Vol. 5, No. 1, pp. 1–167). Morgan & Claypool Publishers. https://doi.org/10.2200/S00416ED1V01Y201204HLT016
6. Pang, B., & Lee, L. (2008). Opinion mining and sentiment analysis. *Foundations and Trends in Information Retrieval*, 2(1–2), 1–135. https://doi.org/10.1561/1500000011
7. Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.
8. Sanh, V., Debut, L., Chaumond, J., & Wolf, T. (2019). DistilBERT, a distilled version of BERT: smaller, faster, cheaper and lighter. *5th Workshop on Energy Efficient Machine Learning and Cognitive Computing (NeurIPS 2019)*, arXiv:1910.01108. https://arxiv.org/abs/1910.01108
9. Wang, S., & Manning, C. D. (2012). Baselines and bigrams: Simple, good sentiment and topic classification. In *Proceedings of the 50th Annual Meeting of the Association for Computational Linguistics (ACL 2012)*, Vol. 2: Short Papers (pp. 90–94). ACL.
