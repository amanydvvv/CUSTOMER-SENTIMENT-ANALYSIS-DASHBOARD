"""
sentiment_pulse.py
──────────────────
Unified Customer Sentiment Overview card combining the SVG polarity ring and
3-class quantitative breakdown inside one calm white surface (no duplicated split panels).
"""

import streamlit as st
import pandas as pd
from frontend.ui_utils import render_html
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
    """Render unified Sentiment Pulse donut alongside a clean 3-class breakdown."""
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
    <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;padding:18px 22px;margin-bottom:4px;">
        <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:14px;flex-wrap:wrap;gap:8px;">
            <span style="font-size:13.5px;font-weight:600;letter-spacing:-0.01em;color:{TEXT_PRIMARY};">Sentiment distribution</span>
            <span style="font-size:11.5px;color:{TEXT_CAPTION};font-family:'JetBrains Mono',monospace;font-variant-numeric:tabular-nums;">{total:,} corpus reviews</span>
        </div>
        <div class="sentiment-unified-grid">
            <div style="display:flex;justify-content:center;align-items:center;">
                <svg width="160" height="160" viewBox="0 0 186 186" style="display:block;">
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
                    <text x="93" y="89" text-anchor="middle" font-family="'Newsreader', Georgia, serif" font-weight="500" font-size="28" fill="{TEXT_PRIMARY}" letter-spacing="-0.6">{pct_pos:.1f}%</text>
                    <text x="93" y="108" text-anchor="middle" font-family="'Inter', sans-serif" font-weight="600" font-size="9.5" fill="{TEXT_MUTED}" letter-spacing="0.8">POSITIVE</text>
                </svg>
            </div>
            <div style="display:flex;flex-direction:column;gap:14px;min-width:0;">
                <div style="display:flex;width:100%;height:7px;gap:3px;">
                    <div style="width:{pct_pos:.2f}%;background-color:{SEMANTIC_POS};border-radius:4px;"></div>
                    <div style="width:{pct_neu:.2f}%;background-color:{SEMANTIC_NEU};border-radius:4px;"></div>
                    <div style="width:{pct_neg:.2f}%;background-color:{SEMANTIC_NEG};border-radius:4px;"></div>
                </div>
                <div style="display:grid;grid-template-columns:repeat(3, 1fr);gap:10px;">
                    <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:12px 13px;">
                        <div style="display:flex;align-items:center;gap:6px;font-size:11px;font-weight:600;color:{TEXT_MUTED};margin-bottom:5px;">
                            <span style="width:7px;height:7px;border-radius:50%;background:{SEMANTIC_POS};display:inline-block;"></span>
                            <span>Positive</span>
                        </div>
                        <div class="font-serif-num" style="font-size:24px;font-weight:500;color:{TEXT_PRIMARY};line-height:1.1;margin-bottom:3px;">{pct_pos:.1f}%</div>
                        <span style="font-size:11.5px;color:{TEXT_CAPTION};font-variant-numeric:tabular-nums;">{pos:,}</span>
                    </div>
                    <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:12px 13px;">
                        <div style="display:flex;align-items:center;gap:6px;font-size:11px;font-weight:600;color:{TEXT_MUTED};margin-bottom:5px;">
                            <span style="width:7px;height:7px;border-radius:50%;background:{SEMANTIC_NEU};display:inline-block;"></span>
                            <span>Neutral</span>
                        </div>
                        <div class="font-serif-num" style="font-size:24px;font-weight:500;color:{TEXT_PRIMARY};line-height:1.1;margin-bottom:3px;">{pct_neu:.1f}%</div>
                        <span style="font-size:11.5px;color:{TEXT_CAPTION};font-variant-numeric:tabular-nums;">{neu:,}</span>
                    </div>
                    <div style="background:{BG_SOFT_FILL};border-radius:10px;padding:12px 13px;">
                        <div style="display:flex;align-items:center;gap:6px;font-size:11px;font-weight:600;color:{TEXT_MUTED};margin-bottom:5px;">
                            <span style="width:7px;height:7px;border-radius:50%;background:{SEMANTIC_NEG};display:inline-block;"></span>
                            <span>Negative</span>
                        </div>
                        <div class="font-serif-num" style="font-size:24px;font-weight:500;color:{TEXT_PRIMARY};line-height:1.1;margin-bottom:3px;">{pct_neg:.1f}%</div>
                        <span style="font-size:11.5px;color:{TEXT_CAPTION};font-variant-numeric:tabular-nums;">{neg:,}</span>
                    </div>
                </div>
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
