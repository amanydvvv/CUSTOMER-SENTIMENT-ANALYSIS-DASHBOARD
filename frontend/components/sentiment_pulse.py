"""
sentiment_pulse.py
──────────────────
Customer Sentiment Pulse & Sentiment Composition component.
Renders both panels in a single full-width CSS Grid row so heights stay identical.
"""

import streamlit as st
import pandas as pd
from frontend.ui_utils import render_html
from frontend.theme import (
    BG_CARD,
    BG_INSET,
    BG_SOFT_FILL,
    BORDER_SUBTLE,
    CARD_SHADOW,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    TEXT_CAPTION,
    SEMANTIC_POS,
    SEMANTIC_NEU,
    SEMANTIC_NEG,
)


def render_sentiment_pulse_pair(
    total: int,
    pos: int,
    neu: int,
    neg: int,
    pct_pos: float,
    pct_neu: float,
    pct_neg: float,
):
    """Render Sentiment Pulse SVG donut and 3-Class Composition side-by-side at equal height."""
    circumference = 389.56
    gap = 2.6

    pos_raw = (pct_pos / 100.0) * circumference
    neu_raw = (pct_neu / 100.0) * circumference
    neg_raw = (pct_neg / 100.0) * circumference

    active_count = sum(1 for v in (pos_raw, neu_raw, neg_raw) if v > 0.5)
    g = gap if active_count > 1 else 0.0

    pos_dash = max(0.0, pos_raw - g)
    neu_dash = max(0.0, neu_raw - g)
    neg_dash = max(0.0, neg_raw - g)

    render_html(f"""
    <div style="width:100%;box-sizing:border-box;display:grid;grid-template-columns:1.08fr 2.02fr;gap:14px;align-items:stretch;margin-bottom:4px;">
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:12px;padding:18px 22px;box-shadow:{CARD_SHADOW};display:flex;flex-direction:column;justify-content:space-between;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                <span style="font-size:13.5px;font-weight:600;letter-spacing:-0.01em;color:{TEXT_PRIMARY};">Customer sentiment pulse</span>
                <span style="font-size:11.5px;color:{TEXT_CAPTION};font-variant-numeric:tabular-nums;">{total:,} reviews</span>
            </div>
            <div style="display:flex;justify-content:center;align-items:center;padding:6px 0;">
                <svg width="168" height="168" viewBox="0 0 186 186" style="display:block;">
                    <circle cx="93" cy="93" r="62" fill="none" stroke="{BG_INSET}" stroke-width="13" stroke-linecap="butt" />
                    <circle cx="93" cy="93" r="62" fill="none" stroke="{SEMANTIC_NEG}" stroke-width="13"
                            stroke-dasharray="{neg_dash:.2f} {circumference:.2f}"
                            stroke-dashoffset="{-(pos_raw + neu_raw):.2f}"
                            stroke-linecap="butt"
                            transform="rotate(-90 93 93)" />
                    <circle cx="93" cy="93" r="62" fill="none" stroke="{SEMANTIC_NEU}" stroke-width="13"
                            stroke-dasharray="{neu_dash:.2f} {circumference:.2f}"
                            stroke-dashoffset="{-pos_raw:.2f}"
                            stroke-linecap="butt"
                            transform="rotate(-90 93 93)" />
                    <circle cx="93" cy="93" r="62" fill="none" stroke="{SEMANTIC_POS}" stroke-width="13"
                            stroke-dasharray="{pos_dash:.2f} {circumference:.2f}"
                            stroke-dashoffset="0"
                            stroke-linecap="butt"
                            transform="rotate(-90 93 93)" />
                    <circle cx="93" cy="93" r="54" fill="{BG_CARD}" />
                    <text x="93" y="88" text-anchor="middle" font-family="'Inter', sans-serif" font-weight="700" font-size="25" fill="{TEXT_PRIMARY}" letter-spacing="-0.6">{pct_pos:.1f}%</text>
                    <text x="93" y="106" text-anchor="middle" font-family="'Inter', sans-serif" font-weight="600" font-size="10" fill="{TEXT_MUTED}" letter-spacing="0.8">POSITIVE</text>
                </svg>
            </div>
            <div style="display:flex;justify-content:center;gap:16px;margin-top:2px;font-size:11.5px;color:{TEXT_SECONDARY};">
                <span style="display:flex;align-items:center;gap:5px;"><span style="width:7px;height:7px;border-radius:50%;background:{SEMANTIC_POS};display:inline-block;"></span>Positive</span>
                <span style="display:flex;align-items:center;gap:5px;"><span style="width:7px;height:7px;border-radius:50%;background:{SEMANTIC_NEU};display:inline-block;"></span>Neutral</span>
                <span style="display:flex;align-items:center;gap:5px;"><span style="width:7px;height:7px;border-radius:50%;background:{SEMANTIC_NEG};display:inline-block;"></span>Negative</span>
            </div>
        </div>

        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:12px;padding:18px 22px;box-shadow:{CARD_SHADOW};display:flex;flex-direction:column;justify-content:space-between;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
                <span style="font-size:13.5px;font-weight:600;letter-spacing:-0.01em;color:{TEXT_PRIMARY};">Sentiment composition</span>
                <span style="background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};padding:2px 9px;border-radius:6px;font-size:11px;font-weight:600;color:{TEXT_MUTED};">3-class split</span>
            </div>
            <div>
                <div style="display:flex;width:100%;height:8px;gap:3px;margin-bottom:16px;">
                    <div style="width:{pct_pos:.2f}%;background-color:{SEMANTIC_POS};border-radius:4px;"></div>
                    <div style="width:{pct_neu:.2f}%;background-color:{SEMANTIC_NEU};border-radius:4px;"></div>
                    <div style="width:{pct_neg:.2f}%;background-color:{SEMANTIC_NEG};border-radius:4px;"></div>
                </div>
                <div style="display:grid;grid-template-columns:repeat(3, 1fr);gap:12px;">
                    <div style="background:{BG_SOFT_FILL};box-shadow:inset 0 2.5px 0 0 {SEMANTIC_POS};border-radius:8px;padding:14px 16px;text-align:left;">
                        <div style="font-size:11px;font-weight:600;color:{SEMANTIC_POS};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:6px;">Positive</div>
                        <div style="font-size:25px;font-weight:700;color:{TEXT_PRIMARY};letter-spacing:-0.025em;line-height:1.1;margin-bottom:4px;font-variant-numeric:tabular-nums;">{pct_pos:.1f}%</div>
                        <span style="font-size:11.5px;color:{TEXT_CAPTION};font-variant-numeric:tabular-nums;">{pos:,} reviews</span>
                    </div>
                    <div style="background:{BG_SOFT_FILL};box-shadow:inset 0 2.5px 0 0 {SEMANTIC_NEU};border-radius:8px;padding:14px 16px;text-align:left;">
                        <div style="font-size:11px;font-weight:600;color:{SEMANTIC_NEU};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:6px;">Neutral</div>
                        <div style="font-size:25px;font-weight:700;color:{TEXT_PRIMARY};letter-spacing:-0.025em;line-height:1.1;margin-bottom:4px;font-variant-numeric:tabular-nums;">{pct_neu:.1f}%</div>
                        <span style="font-size:11.5px;color:{TEXT_CAPTION};font-variant-numeric:tabular-nums;">{neu:,} reviews</span>
                    </div>
                    <div style="background:{BG_SOFT_FILL};box-shadow:inset 0 2.5px 0 0 {SEMANTIC_NEG};border-radius:8px;padding:14px 16px;text-align:left;">
                        <div style="font-size:11px;font-weight:600;color:{SEMANTIC_NEG};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:6px;">Negative</div>
                        <div style="font-size:25px;font-weight:700;color:{TEXT_PRIMARY};letter-spacing:-0.025em;line-height:1.1;margin-bottom:4px;font-variant-numeric:tabular-nums;">{pct_neg:.1f}%</div>
                        <span style="font-size:11.5px;color:{TEXT_CAPTION};font-variant-numeric:tabular-nums;">{neg:,} reviews</span>
                    </div>
                </div>
            </div>
            <div style="font-size:11.5px;color:{TEXT_CAPTION};margin-top:14px;line-height:1.45;">
                Class imbalance (~70% positive) makes <b style="color:{TEXT_SECONDARY};">Macro Recall</b> essential so neutral and negative complaints stay visible.
            </div>
        </div>
    </div>
    """)


def render_sentiment_pulse(df_filtered: pd.DataFrame, df_total: pd.DataFrame = None):
    """Backward-compatible entry point accepting a filtered DataFrame."""
    total_active = len(df_filtered)
    if total_active == 0:
        st.warning("No reviews match the current filter selection.")
        return

    pos_count = int((df_filtered["sentiment"] == "positive").sum())
    neu_count = int((df_filtered["sentiment"] == "neutral").sum())
    neg_count = int((df_filtered["sentiment"] == "negative").sum())

    render_sentiment_pulse_pair(
        total=total_active,
        pos=pos_count,
        neu=neu_count,
        neg=neg_count,
        pct_pos=(pos_count / total_active) * 100,
        pct_neu=(neu_count / total_active) * 100,
        pct_neg=(neg_count / total_active) * 100,
    )
