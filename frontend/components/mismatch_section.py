"""
mismatch_section.py
───────────────────
Rating vs. AI Sentiment Mismatch Analytics component.
Detects discrepancies where numerical star ratings diverge from textual sentiment.
"""

import html
import streamlit as st
import pandas as pd
from frontend.ui_utils import render_html
from frontend.components.aspect_analyzer import extract_aspects_and_issues
from frontend.theme import (
    BG_CARD,
    BG_SOFT_FILL,
    BORDER_SUBTLE,
    CARD_SHADOW,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    ACCENT_DATA,
    SEMANTIC_POS,
    SEMANTIC_POS_SOFT,
    SEMANTIC_POS_BORDER,
    SEMANTIC_NEG,
    SEMANTIC_NEG_SOFT,
    SEMANTIC_NEG_BORDER,
    SEMANTIC_NEU,
    SEMANTIC_NEU_SOFT,
    SEMANTIC_NEU_BORDER,
)


def _star_icons(rating: float) -> str:
    try:
        r = int(round(float(rating)))
    except Exception:
        r = 5
    r = max(1, min(5, r))
    return "★" * r + "☆" * (5 - r)


def render_mismatch_section(df: pd.DataFrame):
    """Renders the Rating–Sentiment Mismatch diagnostic analysis."""
    if len(df) == 0:
        return

    over_rated = df[(df["rating"] >= 4.0) & (df["sentiment"] == "negative")]
    under_rated = df[(df["rating"] <= 2.0) & (df["sentiment"] == "positive")]

    total_mismatches = len(over_rated) + len(under_rated)
    mismatch_rate = (total_mismatches / len(df)) * 100 if len(df) > 0 else 0.0
    over_share = (len(over_rated) / total_mismatches * 100) if total_mismatches > 0 else 50.0
    under_share = 100.0 - over_share

    render_html(f"""
    <div style="width:100%;box-sizing:border-box;background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:12px;padding:18px 20px;margin-bottom:12px;box-shadow:{CARD_SHADOW};">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;flex-wrap:wrap;gap:8px;">
            <span style="font-size:13.5px;font-weight:600;color:{TEXT_PRIMARY};letter-spacing:-0.01em;">
                Rating × sentiment mismatch
            </span>
            <span style="font-size:11px;color:{SEMANTIC_NEU};background:{SEMANTIC_NEU_SOFT};padding:3px 9px;border-radius:6px;border:1px solid {SEMANTIC_NEU_BORDER};font-weight:600;font-variant-numeric:tabular-nums;">
                {total_mismatches:,} discrepancies ({mismatch_rate:.2f}%)
            </span>
        </div>
        <div style="font-size:12.5px;color:{TEXT_MUTED};margin-bottom:14px;">
            Reviews where numerical star rating diverges from textual sentiment polarity.
        </div>

        <div style="display:flex;width:100%;height:7px;gap:3px;margin-bottom:14px;">
            <div style="width:{over_share:.1f}%;background:{SEMANTIC_NEG};border-radius:4px;"></div>
            <div style="width:{under_share:.1f}%;background:{SEMANTIC_POS};border-radius:4px;"></div>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px;">
            <div style="background:{BG_SOFT_FILL};box-shadow:inset 3px 0 0 0 {SEMANTIC_NEG};border-radius:8px;padding:14px 16px;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <span style="font-size:11px;color:{SEMANTIC_NEG};text-transform:uppercase;font-weight:600;letter-spacing:0.04em;">4–5★ + Negative text</span>
                    <span style="font-size:11.5px;color:{TEXT_MUTED};font-family:'JetBrains Mono',monospace;font-weight:600;">{over_share:.1f}%</span>
                </div>
                <div style="font-size:22px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 3px;font-variant-numeric:tabular-nums;">{len(over_rated):,} reviews</div>
                <div style="font-size:11.5px;color:{TEXT_MUTED};line-height:1.4;">
                    Customers gave high star ratings yet detailed serious complaints in text.
                </div>
            </div>
            <div style="background:{BG_SOFT_FILL};box-shadow:inset 3px 0 0 0 {SEMANTIC_POS};border-radius:8px;padding:14px 16px;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <span style="font-size:11px;color:{SEMANTIC_POS};text-transform:uppercase;font-weight:600;letter-spacing:0.04em;">1–2★ + Positive text</span>
                    <span style="font-size:11.5px;color:{TEXT_MUTED};font-family:'JetBrains Mono',monospace;font-weight:600;">{under_share:.1f}%</span>
                </div>
                <div style="font-size:22px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 3px;font-variant-numeric:tabular-nums;">{len(under_rated):,} reviews</div>
                <div style="font-size:11.5px;color:{TEXT_MUTED};line-height:1.4;">
                    Customers selected low stars despite expressing positive product sentiment.
                </div>
            </div>
        </div>

        <div style="background:{BG_SOFT_FILL};border-left:2.5px solid {ACCENT_DATA};border-radius:6px;padding:10px 14px;font-size:12px;color:{TEXT_SECONDARY};line-height:1.45;">
            <b style="color:{TEXT_PRIMARY};">Diagnostic value:</b> Surfaces hidden product friction masked by inflated star averages.
        </div>
    </div>
    """)

    if total_mismatches > 0:
        with st.expander(f"Inspect mismatch samples ({total_mismatches:,} reviews)", expanded=False, icon=":material/manage_search:"):
            tab_over, tab_under = st.tabs([
                f"High star + Negative text ({len(over_rated):,})",
                f"Low star + Positive text ({len(under_rated):,})"
            ])

            with tab_over:
                if len(over_rated) > 0:
                    for _, row in over_rated.head(4).iterrows():
                        intel = extract_aspects_and_issues(str(row["text"]), sentiment="negative", rating=row["rating"])
                        safe_txt = html.escape(str(row["text"])[:280])
                        render_html(f"""
                        <div style="background:{BG_SOFT_FILL};border-radius:8px;padding:12px 14px;margin-bottom:8px;">
                            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                                <div>
                                    <span style="color:{SEMANTIC_NEU};font-size:12px;font-weight:600;">{_star_icons(row['rating'])}</span>
                                    <b style="color:{TEXT_PRIMARY};margin-left:6px;font-size:12px;">{row['rating']:.1f} / 5.0</b>
                                    <span style="background:{SEMANTIC_NEG_SOFT};color:{SEMANTIC_NEG};border:1px solid {SEMANTIC_NEG_BORDER};padding:2px 7px;border-radius:4px;font-size:10px;font-weight:700;margin-left:8px;">NLP: Negative</span>
                                </div>
                                <span style="font-size:11px;color:{TEXT_MUTED};font-family:'JetBrains Mono',monospace;">{str(row.get('date', ''))[:10]}</span>
                            </div>
                            <div style="color:{TEXT_SECONDARY};font-size:12.5px;line-height:1.5;margin:4px 0 6px;">"{safe_txt}…"</div>
                            <div style="font-size:11.5px;color:{TEXT_MUTED};">
                                <b style="color:{SEMANTIC_NEG};">Friction:</b> {intel['primary_aspect']} ({intel['issue']}) · <b style="color:{TEXT_PRIMARY};">Action:</b> {intel['suggested_action']}
                            </div>
                        </div>
                        """)
                else:
                    st.info("No matching reviews in this category.")

            with tab_under:
                if len(under_rated) > 0:
                    for _, row in under_rated.head(4).iterrows():
                        intel = extract_aspects_and_issues(str(row["text"]), sentiment="positive", rating=row["rating"])
                        safe_txt = html.escape(str(row["text"])[:280])
                        render_html(f"""
                        <div style="background:{BG_SOFT_FILL};border-radius:8px;padding:12px 14px;margin-bottom:8px;">
                            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                                <div>
                                    <span style="color:{SEMANTIC_NEU};font-size:12px;font-weight:600;">{_star_icons(row['rating'])}</span>
                                    <b style="color:{TEXT_PRIMARY};margin-left:6px;font-size:12px;">{row['rating']:.1f} / 5.0</b>
                                    <span style="background:{SEMANTIC_POS_SOFT};color:{SEMANTIC_POS};border:1px solid {SEMANTIC_POS_BORDER};padding:2px 7px;border-radius:4px;font-size:10px;font-weight:700;margin-left:8px;">NLP: Positive</span>
                                </div>
                                <span style="font-size:11px;color:{TEXT_MUTED};font-family:'JetBrains Mono',monospace;">{str(row.get('date', ''))[:10]}</span>
                            </div>
                            <div style="color:{TEXT_SECONDARY};font-size:12.5px;line-height:1.5;margin:4px 0 6px;">"{safe_txt}…"</div>
                            <div style="font-size:11.5px;color:{TEXT_MUTED};">
                                <b style="color:{SEMANTIC_POS};">Identified sentiment:</b> Favorable customer review text despite {row['rating']:.0f}-star rating.
                            </div>
                        </div>
                        """)
                else:
                    st.info("No matching reviews in this category.")
