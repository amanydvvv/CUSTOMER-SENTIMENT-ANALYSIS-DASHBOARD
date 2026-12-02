"""
0_about.py
──────────
Home / System Overview page — executive overview of Sentiment Core: Beauty NLP Analytics.
Aligned with the Warm Stone Linen & Editorial Espresso system using zero-shadow hairlines
and serif macro benchmark figures.
"""

import streamlit as st
from frontend.ui_utils import render_html, render_page_header
from frontend.data_loader import load_dataset_metadata, load_eval_results
from frontend.theme import (
    BG_CARD,
    BG_INSET,
    BG_SOFT_FILL,
    BORDER_SUBTLE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    TEXT_CAPTION,
    SEMANTIC_POS,
    SEMANTIC_POS_BORDER,
    SEMANTIC_NEG,
    SEMANTIC_NEU,
)


def render():
    meta = load_dataset_metadata()
    eval_data = load_eval_results()

    total_rows = int(meta.get("final_usable_rows", 85663))
    class_dist = meta.get("class_distribution", {})
    pos_pct = float(class_dist.get("positive", {}).get("percentage", 70.6))
    neg_pct = float(class_dist.get("negative", {}).get("percentage", 21.2))
    neu_pct = float(class_dist.get("neutral", {}).get("percentage", 8.2))
    n_bench = len(eval_data) if eval_data else 3

    balanced_item = next((m for m in eval_data if m.get("model_name") == "balanced_logistic_regression"), {})
    macro_rec = float(balanced_item.get("macro_recall", balanced_item.get("recall", 0.7084))) * 100

    render_page_header(
        title="Sentiment Core",
        subtitle=(
            f"End-to-end NLP intelligence system analyzing {total_rows:,} Amazon All Beauty reviews to quantify "
            "sentiment polarity, pinpoint product friction, and inform quality decisions."
        ),
        badge_text="System architecture",
    )

    render_html(f"""
    <div class="kpi-grid-hero">
        <div style="background:{BG_CARD};border:1px solid {SEMANTIC_POS_BORDER};border-radius:14px;padding:18px 22px;display:flex;flex-direction:column;justify-content:space-between;">
            <div style="font-size:10.5px;font-weight:700;color:{SEMANTIC_POS};text-transform:uppercase;letter-spacing:0.06em;">
                Decisive benchmark
            </div>
            <div class="font-serif-hero" style="font-size:38px;font-weight:500;color:{TEXT_PRIMARY};margin:6px 0;">
                {macro_rec:.2f}%
            </div>
            <div>
                <div style="font-size:12.5px;color:{TEXT_SECONDARY};font-weight:600;">Macro Recall · Balanced LR</div>
                <div style="font-size:11px;color:{TEXT_CAPTION};margin-top:2px;">+8.95 pts over Standard LR on 16,336 held-out reviews</div>
            </div>
        </div>
        <div style="background:{BG_SOFT_FILL};border-radius:14px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Ingested reviews</div>
            <div class="font-serif-num" style="font-size:28px;font-weight:500;color:{TEXT_PRIMARY};line-height:1.1;">{total_rows:,}</div>
            <div style="font-size:11px;color:{TEXT_CAPTION};">Amazon All Beauty 2023</div>
        </div>
        <div style="background:{BG_SOFT_FILL};border-radius:14px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Active models</div>
            <div class="font-serif-num" style="font-size:28px;font-weight:500;color:{TEXT_PRIMARY};line-height:1.1;">{n_bench} + 1</div>
            <div style="font-size:11px;color:{TEXT_CAPTION};">3 TF-IDF + DistilBERT</div>
        </div>
        <div style="background:{BG_SOFT_FILL};border-radius:14px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;">Validation split</div>
            <div class="font-serif-num" style="font-size:28px;font-weight:500;color:{TEXT_PRIMARY};line-height:1.1;">80 / 20</div>
            <div style="font-size:11px;color:{TEXT_CAPTION};">Stratified held-out test</div>
        </div>
    </div>
    """)

    render_html(f"""
    <div class="overview-split-hero">
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;padding:20px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:6px;">
                Production decision metric
            </div>
            <div style="font-size:15.5px;font-weight:600;color:{TEXT_PRIMARY};letter-spacing:-0.015em;margin-bottom:10px;">
                Why Macro Recall protects against class imbalance
            </div>
            <p style="color:{TEXT_SECONDARY};font-size:13px;line-height:1.6;margin:0 0 10px 0;">
                The Amazon All Beauty corpus is heavily skewed ({pos_pct:.1f}% positive, {neg_pct:.1f}% negative, {neu_pct:.1f}% neutral).
                An unweighted classifier maximizes accuracy by favoring majority positive labels while missing subtle customer complaints.
                Macro Recall gives equal importance to every class regardless of sample size.
            </p>
            <p style="color:{TEXT_SECONDARY};font-size:13px;line-height:1.6;margin:0;">
                Balanced Logistic Regression achieves <b style="color:{TEXT_PRIMARY};">{macro_rec:.2f}% Macro Recall</b>,
                lifting neutral class sensitivity from 11.3% to 52.7% (+41.4 pts) while preserving 75.7% negative recall.
            </p>
        </div>
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;padding:20px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:6px;">
                Technical architecture stack
            </div>
            <p style="color:{TEXT_SECONDARY};font-size:13px;line-height:1.55;margin:0 0 12px 0;">
                Modular three-tier design separating async REST orchestration, trained NLP classifiers, and interactive analytics.
            </p>
            <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px;">
                <span style="background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};border-radius:6px;padding:4px 10px;color:{TEXT_SECONDARY};font-size:11.5px;font-family:'JetBrains Mono',monospace;">FastAPI REST</span>
                <span style="background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};border-radius:6px;padding:4px 10px;color:{TEXT_SECONDARY};font-size:11.5px;font-family:'JetBrains Mono',monospace;">Scikit-Learn</span>
                <span style="background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};border-radius:6px;padding:4px 10px;color:{TEXT_SECONDARY};font-size:11.5px;font-family:'JetBrains Mono',monospace;">DistilBERT</span>
                <span style="background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};border-radius:6px;padding:4px 10px;color:{TEXT_SECONDARY};font-size:11.5px;font-family:'JetBrains Mono',monospace;">SQLite</span>
                <span style="background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};border-radius:6px;padding:4px 10px;color:{TEXT_SECONDARY};font-size:11.5px;font-family:'JetBrains Mono',monospace;">Streamlit</span>
            </div>
            <div style="border-top:1px solid {BORDER_SUBTLE};padding-top:10px;display:flex;flex-direction:column;gap:5px;font-size:12px;color:{TEXT_MUTED};">
                <div><b style="color:{TEXT_PRIMARY};font-weight:600;">API layer:</b> FastAPI REST inference &amp; metrics service</div>
                <div><b style="color:{TEXT_PRIMARY};font-weight:600;">NLP engine:</b> Scikit-Learn TF-IDF + DistilBERT</div>
                <div><b style="color:{TEXT_PRIMARY};font-weight:600;">Analytics UI:</b> Streamlit 5-page analytical workbench</div>
            </div>
        </div>
    </div>
    """)

    model_labels = {
        "logistic_regression": "Standard LR",
        "balanced_logistic_regression": "Balanced LR (Production)",
        "linearsvc": "LinearSVC",
    }

    table_rows = []
    for item in eval_data:
        m_name = item.get("model_name", "")
        is_balanced = m_name == "balanced_logistic_regression"
        row_style = f"background: {BG_SOFT_FILL};" if is_balanced else ""
        acc = f"{item.get('accuracy', 0) * 100:.2f}%"
        rec = f"{item.get('macro_recall', item.get('recall', 0)) * 100:.2f}%"
        f1 = f"{item.get('macro_f1', item.get('f1', 0)):.4f}"
        name_label = model_labels.get(m_name, m_name)

        table_rows.append(f"""
        <tr style="{row_style}">
            <td style="padding: 10px 12px; border-bottom: 1px solid {BORDER_SUBTLE}; color: {TEXT_PRIMARY if is_balanced else TEXT_SECONDARY}; font-weight: {'600' if is_balanced else '500'};">
                {name_label}
            </td>
            <td style="text-align: center; padding: 10px 12px; border-bottom: 1px solid {BORDER_SUBTLE}; color: {TEXT_PRIMARY}; font-family: 'JetBrains Mono', monospace; font-size: 12.5px;">
                {acc}
            </td>
            <td style="text-align: center; padding: 10px 12px; border-bottom: 1px solid {BORDER_SUBTLE}; color: {SEMANTIC_POS if is_balanced else TEXT_SECONDARY}; font-weight: {'700' if is_balanced else '500'}; font-family: 'JetBrains Mono', monospace; font-size: 12.5px;">
                {rec}
            </td>
            <td style="text-align: center; padding: 10px 12px; border-bottom: 1px solid {BORDER_SUBTLE}; color: {TEXT_PRIMARY}; font-family: 'JetBrains Mono', monospace; font-size: 12.5px;">
                {f1}
            </td>
        </tr>
        """)

    rows_html = "".join(table_rows)

    render_html(f"""
    <div class="overview-split-bench">
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;padding:20px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:12px;">
                Dataset distribution
            </div>
            <div style="display:flex;flex-direction:column;gap:9px;">
                <div style="display:flex;justify-content:space-between;align-items:center;font-size:12.5px;">
                    <span style="color:{TEXT_MUTED};">Total reviews</span>
                    <span style="color:{TEXT_PRIMARY};font-weight:600;font-variant-numeric:tabular-nums;">{total_rows:,}</span>
                </div>
                <div style="display:flex;justify-content:space-between;align-items:center;font-size:12.5px;">
                    <span style="color:{TEXT_MUTED};">Source</span>
                    <span style="color:{TEXT_PRIMARY};font-weight:500;">Amazon All Beauty 2023</span>
                </div>
                <div style="display:flex;justify-content:space-between;align-items:center;font-size:12.5px;">
                    <span style="color:{TEXT_MUTED};">Train / Test</span>
                    <span style="color:{TEXT_PRIMARY};font-weight:500;">80% / 20% Stratified</span>
                </div>
                <div style="border-top:1px solid {BORDER_SUBTLE};margin:4px 0;"></div>
                <div>
                    <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:4px;">
                        <span style="color:{SEMANTIC_POS};font-weight:600;">Positive</span>
                        <span style="color:{TEXT_PRIMARY};font-weight:600;font-variant-numeric:tabular-nums;">{pos_pct:.1f}%</span>
                    </div>
                    <div style="height:5px;background:{BG_INSET};border-radius:999px;overflow:hidden;">
                        <div style="width:{pos_pct:.1f}%;height:100%;background:{SEMANTIC_POS};border-radius:999px;"></div>
                    </div>
                </div>
                <div>
                    <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:4px;">
                        <span style="color:{SEMANTIC_NEG};font-weight:600;">Negative</span>
                        <span style="color:{TEXT_PRIMARY};font-weight:600;font-variant-numeric:tabular-nums;">{neg_pct:.1f}%</span>
                    </div>
                    <div style="height:5px;background:{BG_INSET};border-radius:999px;overflow:hidden;">
                        <div style="width:{neg_pct:.1f}%;height:100%;background:{SEMANTIC_NEG};border-radius:999px;"></div>
                    </div>
                </div>
                <div>
                    <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:4px;">
                        <span style="color:{SEMANTIC_NEU};font-weight:600;">Neutral</span>
                        <span style="color:{TEXT_PRIMARY};font-weight:600;font-variant-numeric:tabular-nums;">{neu_pct:.1f}%</span>
                    </div>
                    <div style="height:5px;background:{BG_INSET};border-radius:999px;overflow:hidden;">
                        <div style="width:{neu_pct:.1f}%;height:100%;background:{SEMANTIC_NEU};border-radius:999px;"></div>
                    </div>
                </div>
                <div style="color:{TEXT_CAPTION};font-size:11.5px;line-height:1.45;margin-top:4px;">
                    Class imbalance mitigated via inverse-frequency sample weights in Balanced Logistic Regression.
                </div>
            </div>
        </div>

        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;padding:20px;display:flex;flex-direction:column;justify-content:space-between;">
            <div>
                <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:10px;">
                    Model benchmark (16,336 held-out reviews)
                </div>
                <table style="width:100%;border-collapse:collapse;font-size:13px;">
                    <thead>
                        <tr>
                            <th style="text-align:left;color:{TEXT_MUTED};padding:8px 12px;border-bottom:1px solid {BORDER_SUBTLE};font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:0.04em;">Model</th>
                            <th style="text-align:center;color:{TEXT_MUTED};padding:8px 12px;border-bottom:1px solid {BORDER_SUBTLE};font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:0.04em;">Accuracy</th>
                            <th style="text-align:center;color:{TEXT_MUTED};padding:8px 12px;border-bottom:1px solid {BORDER_SUBTLE};font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:0.04em;">Macro Recall</th>
                            <th style="text-align:center;color:{TEXT_MUTED};padding:8px 12px;border-bottom:1px solid {BORDER_SUBTLE};font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:0.04em;">Macro F1</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>
            </div>
            <div style="margin-top:12px;font-size:12px;color:{TEXT_CAPTION};line-height:1.5;">
                Balanced LR trades ~5% overall accuracy for +8.95% Macro Recall, catching critical neutral and negative signals.
            </div>
        </div>
    </div>
    """)

    render_html(f"""
    <div class="overview-split-guide">
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;padding:20px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:12px;">
                Navigation Guide
            </div>
            <div style="display:flex;flex-direction:column;gap:10px;">
                <div style="display:flex;justify-content:space-between;gap:12px;align-items:baseline;">
                    <div style="color:{TEXT_PRIMARY};font-weight:600;font-size:13px;min-width:130px;">Historical Pulse</div>
                    <div style="color:{TEXT_MUTED};font-size:12px;line-height:1.4;flex:1;">Global sentiment distribution, star spread, quarterly trends, root-cause friction, and filtered review explorer.</div>
                </div>
                <div style="display:flex;justify-content:space-between;gap:12px;align-items:baseline;">
                    <div style="color:{TEXT_PRIMARY};font-weight:600;font-size:13px;min-width:130px;">Live Inference</div>
                    <div style="color:{TEXT_MUTED};font-size:12px;line-height:1.4;flex:1;">Real-time consensus scoring across custom or held-out 20% reviews, phrase attribution, and prioritized batch triage.</div>
                </div>
                <div style="display:flex;justify-content:space-between;gap:12px;align-items:baseline;">
                    <div style="color:{TEXT_PRIMARY};font-weight:600;font-size:13px;min-width:130px;">Benchmark Zoo</div>
                    <div style="color:{TEXT_MUTED};font-size:12px;line-height:1.4;flex:1;">3-model evaluation table, confusion matrices, and held-out split inspection.</div>
                </div>
                <div style="display:flex;justify-content:space-between;gap:12px;align-items:baseline;">
                    <div style="color:{TEXT_PRIMARY};font-weight:600;font-size:13px;min-width:130px;">Product Insights</div>
                    <div style="color:{TEXT_MUTED};font-size:12px;line-height:1.4;flex:1;">SKU-level sentiment drilldown, pain-point remediation actions, evidence quotes, and CSV export.</div>
                </div>
                <div style="display:flex;justify-content:space-between;gap:12px;align-items:baseline;">
                    <div style="color:{TEXT_PRIMARY};font-weight:600;font-size:13px;min-width:130px;">System Overview</div>
                    <div style="color:{TEXT_MUTED};font-size:12px;line-height:1.4;flex:1;">Architecture stack, class-imbalance rationale, and held-out benchmark summary.</div>
                </div>
            </div>
        </div>

        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;padding:20px;">
            <div style="font-size:10.5px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:12px;">
                System architecture
            </div>
            <div style="display:flex;flex-direction:column;gap:10px;">
                <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:12px 14px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <span style="color:{TEXT_PRIMARY};font-weight:600;font-size:13px;">Client analytics tier</span>
                        <span style="font-family:'JetBrains Mono',monospace;font-size:11.5px;color:{TEXT_SECONDARY};font-weight:600;">:8501</span>
                    </div>
                    <div style="color:{TEXT_MUTED};font-size:12px;margin-top:3px;line-height:1.4;">Streamlit interactive dashboard</div>
                </div>

                <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:12px 14px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <span style="color:{TEXT_PRIMARY};font-weight:600;font-size:13px;">API gateway tier</span>
                        <span style="font-family:'JetBrains Mono',monospace;font-size:11.5px;color:{TEXT_SECONDARY};font-weight:600;">:8000</span>
                    </div>
                    <div style="color:{TEXT_MUTED};font-size:12px;margin-top:3px;line-height:1.4;">FastAPI REST endpoints</div>
                </div>

                <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:12px 14px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <span style="color:{TEXT_PRIMARY};font-weight:600;font-size:13px;">Intelligence core</span>
                        <span style="font-family:'JetBrains Mono',monospace;font-size:11.5px;color:{TEXT_SECONDARY};font-weight:600;">SQLite + ML</span>
                    </div>
                    <div style="color:{TEXT_MUTED};font-size:12px;margin-top:3px;line-height:1.4;">TF-IDF classifiers · DistilBERT · Rule-based aspects</div>
                </div>
            </div>
        </div>
    </div>
    """)


if __name__ == "__main__":
    render()
