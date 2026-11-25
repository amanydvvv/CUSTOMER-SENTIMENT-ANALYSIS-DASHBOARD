"""
vibe_meter.py
─────────────
Visual analytics components for consumer intelligence dashboards.

Provides two Plotly chart functions styled with the Alabaster & Editorial Cobalt palette:
  - render_purchase_meter(): 180-degree semicircular gauge showing purchase confidence
    across 4 tiers (Avoid / Mixed / Buy / Top Tier) with restrained tier pills.
  - render_aspect_donut(): Hollow donut chart showing aspect discussion distribution
    with a tonal cobalt-to-periwinkle ramp highlighting the dominant aspect.
"""

import streamlit as st
import plotly.graph_objects as go

try:
    from frontend.theme import (
        BG_CARD,
        BG_SOFT_FILL,
        BORDER_SUBTLE,
        TEXT_PRIMARY,
        TEXT_SECONDARY,
        TEXT_MUTED,
        ACCENT_PRIMARY,
        SEMANTIC_NEG,
        SEMANTIC_NEG_SOFT,
        SEMANTIC_NEG_BORDER,
        SEMANTIC_NEU,
        SEMANTIC_NEU_SOFT,
        SEMANTIC_NEU_BORDER,
        SEMANTIC_POS,
        SEMANTIC_POS_SOFT,
        SEMANTIC_POS_BORDER,
        SEMANTIC_TOP_TIER,
        SEMANTIC_TOP_TIER_SOFT,
        SEMANTIC_TOP_TIER_BORDER,
        ASPECT_DONUT_PALETTE,
    )
except ImportError:
    from theme import (
        BG_CARD,
        BG_SOFT_FILL,
        BORDER_SUBTLE,
        TEXT_PRIMARY,
        TEXT_SECONDARY,
        TEXT_MUTED,
        ACCENT_PRIMARY,
        SEMANTIC_NEG,
        SEMANTIC_NEG_SOFT,
        SEMANTIC_NEG_BORDER,
        SEMANTIC_NEU,
        SEMANTIC_NEU_SOFT,
        SEMANTIC_NEU_BORDER,
        SEMANTIC_POS,
        SEMANTIC_POS_SOFT,
        SEMANTIC_POS_BORDER,
        SEMANTIC_TOP_TIER,
        SEMANTIC_TOP_TIER_SOFT,
        SEMANTIC_TOP_TIER_BORDER,
        ASPECT_DONUT_PALETTE,
    )

_AVOID_COLOR = SEMANTIC_NEG
_MIXED_COLOR = SEMANTIC_NEU
_BUY_COLOR = SEMANTIC_POS
_TOPTIER_COLOR = SEMANTIC_TOP_TIER
_HIDDEN_COLOR = "rgba(0,0,0,0)"


def _score_to_tier(score_pct: float):
    """Map a 0-100 confidence score to (tier_label, tier_color, soft_bg, border)."""
    if score_pct < 35:
        return "Avoid", _AVOID_COLOR, SEMANTIC_NEG_SOFT, SEMANTIC_NEG_BORDER
    elif score_pct < 55:
        return "Mixed", _MIXED_COLOR, SEMANTIC_NEU_SOFT, SEMANTIC_NEU_BORDER
    elif score_pct < 80:
        return "Buy", _BUY_COLOR, SEMANTIC_POS_SOFT, SEMANTIC_POS_BORDER
    else:
        return "Top tier", _TOPTIER_COLOR, SEMANTIC_TOP_TIER_SOFT, SEMANTIC_TOP_TIER_BORDER


def render_purchase_meter(
    score_pct: float,
    total_reviews: int,
    positive_count: int,
    distribution: dict = None,
    height: int = 215,
    show_pills: bool = True,
):
    """Render a semicircular Purchase Confidence Meter gauge."""
    score_pct = max(0.0, min(100.0, float(score_pct)))
    tier_label, tier_color, tier_bg, tier_bdr = _score_to_tier(score_pct)

    if not distribution:
        if total_reviews > 0:
            raw_avoid = max(5.0, round(100.0 - score_pct, 1))
            raw_mixed = round(max(6.0, min(score_pct * 0.22, 22.0)), 1)
            raw_buy = round(max(8.0, score_pct * 0.48), 1)
            raw_top = round(max(5.0, score_pct * 0.30 if score_pct >= 60 else score_pct * 0.12), 1)
            distribution = {
                "avoid": raw_avoid,
                "mixed": raw_mixed,
                "buy": raw_buy,
                "toptier": raw_top,
            }
        else:
            distribution = {"avoid": 21.0, "mixed": 8.0, "buy": 46.0, "toptier": 25.0}

        total_d = sum(distribution.values())
        if total_d > 0:
            distribution = {k: round(v / total_d * 100, 1) for k, v in distribution.items()}

    avoid_v = float(distribution.get("avoid", 20))
    mixed_v = float(distribution.get("mixed", 15))
    buy_v = float(distribution.get("buy", 45))
    toptier_v = float(distribution.get("toptier", 20))
    hidden_v = avoid_v + mixed_v + buy_v + toptier_v

    labels = ["Avoid", "Mixed", "Buy", "Top tier", ""]
    values = [avoid_v, mixed_v, buy_v, toptier_v, hidden_v]
    colors = [_AVOID_COLOR, _MIXED_COLOR, _BUY_COLOR, _TOPTIER_COLOR, _HIDDEN_COLOR]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.80,
                rotation=270,
                direction="clockwise",
                marker=dict(
                    colors=colors,
                    line=dict(color=BG_CARD, width=3),
                ),
                textinfo="none",
                hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
                sort=False,
            )
        ]
    )

    fig.update_layout(
        showlegend=False,
        height=height,
        margin=dict(l=10, r=10, t=6, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        annotations=[
            dict(
                text=(
                    f"<b><span style='font-size:29px;color:{TEXT_PRIMARY};'>"
                    f"{score_pct:.1f}%</span></b><br>"
                    f"<span style='font-size:11px;color:{TEXT_MUTED};font-weight:500;'>"
                    f"{positive_count:,} / {total_reviews:,} positive</span>"
                ),
                x=0.5,
                y=0.20,
                font=dict(family="Inter, -apple-system, sans-serif", size=13, color=TEXT_PRIMARY),
                showarrow=False,
                align="center",
                xanchor="center",
            ),
        ],
    )

    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    if show_pills:
        pills_html = (
            "<div style='display:flex;justify-content:center;gap:6px;flex-wrap:wrap;"
            "margin-top:-12px;margin-bottom:8px;'>"
            f"<span style='background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};"
            f"color:{TEXT_SECONDARY};font-size:11px;font-weight:500;padding:3px 9px;border-radius:6px;font-variant-numeric:tabular-nums;'>"
            f"<span style='color:{_AVOID_COLOR};'>●</span> Avoid {avoid_v:.0f}%</span>"
            f"<span style='background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};"
            f"color:{TEXT_SECONDARY};font-size:11px;font-weight:500;padding:3px 9px;border-radius:6px;font-variant-numeric:tabular-nums;'>"
            f"<span style='color:{_MIXED_COLOR};'>●</span> Mixed {mixed_v:.0f}%</span>"
            f"<span style='background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};"
            f"color:{TEXT_SECONDARY};font-size:11px;font-weight:500;padding:3px 9px;border-radius:6px;font-variant-numeric:tabular-nums;'>"
            f"<span style='color:{_BUY_COLOR};'>●</span> Buy {buy_v:.0f}%</span>"
            f"<span style='background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};"
            f"color:{TEXT_SECONDARY};font-size:11px;font-weight:500;padding:3px 9px;border-radius:6px;font-variant-numeric:tabular-nums;'>"
            f"<span style='color:{_TOPTIER_COLOR};'>●</span> Top tier {toptier_v:.0f}%</span>"
            "</div>"
            "<div style='text-align:center;margin-bottom:4px;'>"
            f"<span style='background:{tier_bg};border:1px solid {tier_bdr};"
            f"color:{tier_color};font-size:11px;font-weight:600;"
            f"padding:3px 12px;border-radius:6px;letter-spacing:0.02em;'>"
            f"Verdict: {tier_label}</span></div>"
        )
        st.markdown(pills_html, unsafe_allow_html=True)


def render_aspect_donut(
    aspect_data: dict,
    dominant_aspect: str = None,
    dominant_pct: float = None,
    height: int = 265,
):
    """Render a hollow donut chart highlighting the dominant friction dimension."""
    if not aspect_data:
        aspect_data = {
            "Product Quality": 71.0,
            "Price & Value": 7.1,
            "Delivery": 7.1,
            "Packaging": 4.9,
            "Customer Service": 4.8,
        }

    if dominant_aspect is None or dominant_pct is None:
        dominant_aspect = max(aspect_data.items(), key=lambda x: x[1])[0]
        dominant_pct = aspect_data[dominant_aspect]

    labels = list(aspect_data.keys())
    values = list(aspect_data.values())
    colors = list(ASPECT_DONUT_PALETTE[: len(labels)])
    while len(colors) < len(labels):
        colors.append("#CBD5E1")

    if len(dominant_aspect) > 9 and " " in dominant_aspect:
        words = dominant_aspect.split(" ")
        mid = len(words) // 2
        formatted_aspect = " ".join(words[:mid]) + "<br>" + " ".join(words[mid:])
    else:
        formatted_aspect = dominant_aspect

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.75,
                domain=dict(x=[0.0, 0.64], y=[0.04, 0.96]),
                marker=dict(
                    colors=colors,
                    line=dict(color=BG_CARD, width=2.5),
                ),
                textinfo="none",
                hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
                sort=False,
            )
        ]
    )

    dominant_color = colors[labels.index(dominant_aspect)] if dominant_aspect in labels else ACCENT_PRIMARY

    fig.update_layout(
        showlegend=True,
        legend=dict(
            font=dict(color=TEXT_SECONDARY, size=11, family="Inter, -apple-system, sans-serif"),
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(0,0,0,0)",
            orientation="v",
            x=0.68,
            y=0.5,
            xanchor="left",
            yanchor="middle",
        ),
        height=height,
        margin=dict(l=8, r=8, t=10, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        annotations=[
            dict(
                text=(
                    f"<span style='font-size:10px;color:{TEXT_MUTED};font-weight:600;letter-spacing:0.04em;'>Top aspect</span><br>"
                    f"<b><span style='font-size:13.5px;color:{TEXT_PRIMARY};line-height:1.25;'>"
                    f"{formatted_aspect}</span></b><br>"
                    f"<span style='font-size:13px;color:{dominant_color};font-weight:700;font-family:JetBrains Mono,monospace;'>"
                    f"{dominant_pct:.1f}%</span>"
                ),
                x=0.32,
                y=0.5,
                font=dict(family="Inter, -apple-system, sans-serif", size=12, color=TEXT_PRIMARY),
                showarrow=False,
                align="center",
                xanchor="center",
                yanchor="middle",
            )
        ],
    )

    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
