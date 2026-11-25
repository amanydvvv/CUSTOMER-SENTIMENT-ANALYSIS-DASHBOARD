"""
live_places_section.py
──────────────────────
Verified venue customer feedback analysis component.
Provides preloaded offline fixtures harmonized with the Alabaster & Editorial Cobalt palette.
"""

import streamlit as st
import pandas as pd
from frontend.components.sentiment_pulse import render_sentiment_pulse
from frontend.components.pain_point_section import render_pain_point_section, analyze_negative_aspects
from frontend.components.mismatch_section import render_mismatch_section
from frontend.components.review_feed import render_review_feed
from frontend.components.vibe_meter import render_purchase_meter, render_aspect_donut
from frontend.ui_utils import render_html, render_chart_card_header
from frontend.theme import (
    BG_CARD,
    BORDER_SUBTLE,
    CARD_SHADOW,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    ACCENT_DATA,
    ACCENT_DATA_SOFT,
    ACCENT_DATA_BORDER,
    SEMANTIC_POS,
    SEMANTIC_NEU,
    SEMANTIC_NEU_SOFT,
    SEMANTIC_NEU_BORDER,
)

DEMO_PLACES = {
    "Sephora Flagship": {
        "place_info": {
            "name": "Sephora Flagship — Beauty & Skincare",
            "address": "Phoenix Marketcity, Whitefield, Bangalore",
            "overall_rating": 4.3,
            "user_rating_count": 1840,
        },
        "reviews": [
            {
                "text": "The foundation shade matching was incredible and the hydrating moisturizer gave me glowing skin all day!",
                "rating": 5.0,
                "author_name": "Priya Sharma",
                "relativePublishTimeDescription": "3 days ago",
                "sentiment": "positive",
                "confidence": 0.94,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "The bottle pump was completely defective and broke after two pumps. Product leaked in my handbag.",
                "rating": 1.0,
                "author_name": "Ananya Roy",
                "relativePublishTimeDescription": "1 week ago",
                "sentiment": "negative",
                "confidence": 0.96,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "Decent texture and mild scent, but honestly overpriced for what it does. Average overall.",
                "rating": 3.0,
                "author_name": "Rohan Mehta",
                "relativePublishTimeDescription": "2 weeks ago",
                "sentiment": "neutral",
                "confidence": 0.81,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "Extremely rude staff at the checkout counter and waited 25 minutes just to pay.",
                "rating": 1.0,
                "author_name": "Deepika K.",
                "relativePublishTimeDescription": "3 weeks ago",
                "sentiment": "negative",
                "confidence": 0.98,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "Smells like heaven! The vitamin C serum faded my acne scars within two weeks. 10/10 purchase.",
                "rating": 5.0,
                "author_name": "Kavita Reddy",
                "relativePublishTimeDescription": "1 month ago",
                "sentiment": "positive",
                "confidence": 0.95,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
        ],
    },
    "Artisan Coffee Roasters": {
        "place_info": {
            "name": "Artisan Coffee Roasters",
            "address": "100ft Road, Indiranagar, Bangalore",
            "overall_rating": 4.5,
            "user_rating_count": 920,
        },
        "reviews": [
            {
                "text": "Best cappuccino in Bangalore, wonderful ambiance and quick service!",
                "rating": 5.0,
                "author_name": "Vikram Sen",
                "relativePublishTimeDescription": "2 days ago",
                "sentiment": "positive",
                "confidence": 0.97,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "Extremely rude staff and our order took 45 minutes to arrive.",
                "rating": 1.0,
                "author_name": "Sneha Patel",
                "relativePublishTimeDescription": "1 week ago",
                "sentiment": "negative",
                "confidence": 0.95,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "Standard latte, nothing extraordinary, but great wifi for remote work.",
                "rating": 3.0,
                "author_name": "Aditya V.",
                "relativePublishTimeDescription": "3 weeks ago",
                "sentiment": "neutral",
                "confidence": 0.84,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
        ],
    },
    "Premium Skincare Hub": {
        "place_info": {
            "name": "Premium Skincare Hub",
            "address": "MG Road, Brigade Road Junction, Bangalore",
            "overall_rating": 3.8,
            "user_rating_count": 2140,
        },
        "reviews": [
            {
                "text": "The retinol night cream genuinely reduced my fine lines within three weeks. Absolutely love it!",
                "rating": 5.0,
                "author_name": "Meera Krishnan",
                "relativePublishTimeDescription": "1 day ago",
                "sentiment": "positive",
                "confidence": 0.96,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "The hyaluronic acid serum is lightweight and absorbed instantly. Skin feels plump and hydrated all morning.",
                "rating": 5.0,
                "author_name": "Tanvi Bose",
                "relativePublishTimeDescription": "4 days ago",
                "sentiment": "positive",
                "confidence": 0.95,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "Packaging was completely broken on arrival — the glass dropper shattered inside the box. Terrible packing.",
                "rating": 1.0,
                "author_name": "Rahul Nair",
                "relativePublishTimeDescription": "1 week ago",
                "sentiment": "negative",
                "confidence": 0.97,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "Caused severe skin irritation after two uses. Not suitable for sensitive skin despite the label claim.",
                "rating": 2.0,
                "author_name": "Divya Sundar",
                "relativePublishTimeDescription": "2 weeks ago",
                "sentiment": "negative",
                "confidence": 0.93,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "Decent SPF 50 sunscreen but nothing remarkable. Average texture and leaves a white cast on darker skin tones.",
                "rating": 3.0,
                "author_name": "Karan Malhotra",
                "relativePublishTimeDescription": "3 weeks ago",
                "sentiment": "neutral",
                "confidence": 0.82,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
            {
                "text": "Waited 30 minutes at the counter with no staff to assist. Poor in-store experience for the price point.",
                "rating": 2.0,
                "author_name": "Pooja Rao",
                "relativePublishTimeDescription": "1 month ago",
                "sentiment": "negative",
                "confidence": 0.92,
                "source": "verified_fixture",
                "is_mismatch": False,
            },
        ],
    },
}


def _get_fixture_analysis(venue_key: str) -> dict:
    fixture = DEMO_PLACES.get(venue_key, DEMO_PLACES["Sephora Flagship"])
    reviews = fixture["reviews"]
    pos = sum(1 for r in reviews if r["sentiment"] == "positive")
    neg = sum(1 for r in reviews if r["sentiment"] == "negative")
    neu = sum(1 for r in reviews if r["sentiment"] == "neutral")
    mismatch = sum(1 for r in reviews if r.get("is_mismatch", False))
    tot = len(reviews)

    pulse = {
        "total_reviews": tot,
        "positive_count": pos,
        "negative_count": neg,
        "neutral_count": neu,
        "positive_pct": round((pos / tot * 100), 1) if tot else 0.0,
        "negative_pct": round((neg / tot * 100), 1) if tot else 0.0,
        "neutral_pct": round((neu / tot * 100), 1) if tot else 0.0,
        "mismatch_count": mismatch,
        "mismatch_pct": round((mismatch / tot * 100), 1) if tot else 0.0,
    }

    return {
        "success": True,
        "place_info": fixture["place_info"],
        "sentiment_pulse": pulse,
        "reviews": reviews,
    }


def render_live_places_section():
    render_html(f"""
    <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:18px 20px;margin-bottom:14px;">
        <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:6px;">
            <div style="display:flex;align-items:center;gap:10px;">
                <span style="background:{ACCENT_DATA_SOFT};color:{ACCENT_DATA};border:1px solid {ACCENT_DATA_BORDER};padding:3px 9px;border-radius:6px;font-size:11px;font-weight:600;">
                    Verified fixtures
                </span>
                <h3 style="font-size:16px;font-weight:700;color:{TEXT_PRIMARY};margin:0;letter-spacing:-0.015em;">
                    Store-level customer feedback intelligence
                </h3>
            </div>
            <span style="color:{TEXT_MUTED};font-size:12px;">
                Zero-friction local execution
            </span>
        </div>
        <p style="color:{TEXT_SECONDARY};font-size:13px;margin:0;line-height:1.5;">
            Evaluate curated store feedback analyzed through the trained sentiment and aspect extraction pipeline.
        </p>
    </div>
    """)

    venue_options = ["Sephora Flagship", "Artisan Coffee Roasters", "Premium Skincare Hub"]
    selected_venue = st.segmented_control(
        "Select verified venue",
        options=venue_options,
        default="Sephora Flagship",
        key="places_venue_segmented_control",
        label_visibility="collapsed",
    ) or "Sephora Flagship"

    analysis = _get_fixture_analysis(selected_venue)
    place_info = analysis["place_info"]
    pulse_data = analysis["sentiment_pulse"]
    reviews_raw = analysis["reviews"]

    render_html(f"""
    <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};box-shadow:{CARD_SHADOW};border-radius:12px;padding:18px 20px;margin:12px 0;">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:12px;">
            <div>
                <span style="color:{SEMANTIC_POS};font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">
                    Verified store venue
                </span>
                <h2 style="font-size:19px;font-weight:700;color:{TEXT_PRIMARY};margin:4px 0 4px;">{place_info.get('name')}</h2>
                <p style="color:{TEXT_MUTED};font-size:13px;margin:0;">{place_info.get('address')}</p>
            </div>
            <div style="text-align:right;background:{SEMANTIC_NEU_SOFT};border:1px solid {SEMANTIC_NEU_BORDER};border-radius:8px;padding:10px 16px;">
                <div style="font-size:22px;font-weight:700;color:{SEMANTIC_NEU};font-variant-numeric:tabular-nums;">
                    {place_info.get('overall_rating', 'N/A')} <span style="font-size:15px;">★</span>
                </div>
                <div style="font-size:11px;color:{TEXT_SECONDARY};font-weight:600;font-variant-numeric:tabular-nums;">
                    {place_info.get('user_rating_count', 0):,} ratings
                </div>
            </div>
        </div>
    </div>
    """)

    df_live = pd.DataFrame(reviews_raw)
    neg_live = df_live[df_live["sentiment"] == "negative"]
    venue_summary, _, _ = analyze_negative_aspects(neg_live)

    col_vm, col_va = st.columns(2, gap="medium")
    with col_vm:
        with st.container(border=True, height="stretch", key="chart_card_place_vibe"):
            render_chart_card_header(
                title="Store purchase confidence",
                subtitle="Venue-level consumer verdict gauge",
            )
            render_purchase_meter(
                score_pct=pulse_data.get("positive_pct", 0.0),
                total_reviews=len(df_live),
                positive_count=pulse_data.get("positive_count", 0),
                height=220,
                show_pills=True,
            )
    with col_va:
        with st.container(border=True, height="stretch", key="chart_card_place_aspect"):
            v_aspect_data = {r["aspect"]: round(r["share_pct"], 1) for r in venue_summary[:6]} if venue_summary else {"Product Quality": 100.0}
            v_dom = venue_summary[0]["aspect"] if venue_summary else "Product Quality"
            v_pct = round(venue_summary[0]["share_pct"], 1) if venue_summary else 100.0
            render_chart_card_header(
                title="Store aspect breakdown",
                subtitle="Primary friction themes reported at store level",
            )
            render_aspect_donut(aspect_data=v_aspect_data, dominant_aspect=v_dom, dominant_pct=v_pct, height=265)

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    render_sentiment_pulse(df_live)
    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    render_pain_point_section(df_live, show_issue_chart=False)
    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    render_mismatch_section(df_live)
    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    render_review_feed(df_live, key_prefix="live_places_feed")
