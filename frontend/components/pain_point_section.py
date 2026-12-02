"""
pain_point_section.py
─────────────────────
Customer Pain-Point Analytics component.
Maps negative reviews into Specific Root-Cause Issues and Action Intelligence Cards.
"""

import html
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from frontend.ui_utils import render_html, render_chart_card_header
from frontend.components.aspect_analyzer import (
    extract_aspects_and_issues,
    extract_top_negative_phrases,
)
from frontend.theme import (
    BG_CARD,
    BG_SOFT_FILL,
    BORDER_SUBTLE,
    DIVIDER_FEED,
    GRID_LINE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    TEXT_CAPTION,
    SEMANTIC_NEG,
    NEGATIVE_SEVERITY_SCALE,
    priority_style,
)


@st.cache_data(show_spinner=False)
def analyze_negative_aspects(neg_reviews: pd.DataFrame):
    """
    Extract aspects, granular root-cause issues, and priorities across negative reviews.
    Returns (aspect_summary, issue_breakdown, high_priority_count).
    """
    total_neg = len(neg_reviews)
    if total_neg == 0:
        return [], [], 0

    sample_neg = neg_reviews if total_neg <= 2500 else neg_reviews.sample(2500, random_state=42)
    sample_size = len(sample_neg)

    aspect_counts = {}
    aspect_issues = {}
    aspect_action_counts = {}
    aspect_texts = {}
    issue_totals = {}
    high_priority_count = 0

    for _, row in sample_neg.iterrows():
        rev_txt = str(row["text"])
        intel = extract_aspects_and_issues(
            rev_txt,
            sentiment="negative",
            rating=float(row.get("rating", 1.0)),
        )
        p_aspect = intel["primary_aspect"]
        issue = intel["issue"]
        priority = intel["priority"]
        action = intel["suggested_action"]

        aspect_counts[p_aspect] = aspect_counts.get(p_aspect, 0) + 1
        aspect_texts.setdefault(p_aspect, []).append(rev_txt)
        aspect_issues.setdefault(p_aspect, {})
        if issue != "General Feedback":
            aspect_issues[p_aspect][issue] = aspect_issues[p_aspect].get(issue, 0) + 1
            issue_totals[issue] = (issue_totals.get(issue, (0, p_aspect))[0] + 1, p_aspect)

        aspect_action_counts.setdefault(p_aspect, {})
        aspect_action_counts[p_aspect][action] = aspect_action_counts[p_aspect].get(action, 0) + 1

        if priority == "HIGH":
            high_priority_count += 1

    aspect_summary = []
    for aspect, sample_cnt in sorted(aspect_counts.items(), key=lambda x: x[1], reverse=True):
        share_pct = (sample_cnt / sample_size) * 100
        est_volume = int(round(total_neg * (share_pct / 100)))

        top_issue = "General Complaints"
        if aspect in aspect_issues and aspect_issues[aspect]:
            top_issue = max(aspect_issues[aspect].items(), key=lambda x: x[1])[0]

        if share_pct >= 20 or (
            aspect in ["Product Quality", "Delivery", "Packaging"]
            and any(term in top_issue.lower() for term in ["reaction", "delay", "broken", "leak", "defective", "damaged", "counterfeit", "odor", "texture"])
        ):
            pri = "HIGH"
        elif share_pct >= 10:
            pri = "MEDIUM"
        else:
            pri = "LOW"

        top_action = (
            max(aspect_action_counts[aspect].items(), key=lambda x: x[1])[0]
            if aspect_action_counts.get(aspect)
            else "Review customer feedback and audit quality standards."
        )
        top_terms = extract_top_negative_phrases(aspect_texts.get(aspect, []), top_k=4)

        aspect_summary.append({
            "aspect": aspect,
            "count": est_volume,
            "share_pct": share_pct,
            "issue": top_issue,
            "priority": pri,
            "action": top_action,
            "terms": top_terms,
        })

    issue_breakdown = [
        {
            "issue": iss,
            "aspect": asp,
            "count": int(round(total_neg * (cnt / sample_size))),
            "share_pct": (cnt / sample_size) * 100,
        }
        for iss, (cnt, asp) in sorted(issue_totals.items(), key=lambda x: x[1][0], reverse=True)[:7]
    ]

    return aspect_summary, issue_breakdown, high_priority_count


def render_issue_breakdown_chart(issue_breakdown: list[dict], height: int | None = None):
    """Render horizontal root-cause failure mode bar chart from analyzed negative reviews."""
    if not issue_breakdown:
        return
    df_iss = pd.DataFrame(issue_breakdown)
    bar_colors = [
        NEGATIVE_SEVERITY_SCALE[min(idx, len(NEGATIVE_SEVERITY_SCALE) - 1)]
        for idx in range(len(df_iss))
    ]
    fig = go.Figure(
        data=[
            go.Bar(
                x=df_iss["share_pct"],
                y=df_iss["issue"],
                orientation="h",
                marker_color=bar_colors,
                text=[f"{r['count']:,} ({r['share_pct']:.1f}%)" for _, r in df_iss.iterrows()],
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=11),
                customdata=df_iss["aspect"],
                hovertemplate="<b>%{y}</b><br>Aspect: %{customdata}<br>Share: %{x:.1f}%<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        showlegend=False,
        height=height or max(185, len(issue_breakdown) * 38),
        margin=dict(l=10, r=76, t=10, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(autorange="reversed", tickfont=dict(color=TEXT_PRIMARY, size=11), title=""),
        xaxis=dict(
            showgrid=True,
            gridcolor=GRID_LINE,
            showticklabels=False,
            range=[0, max(df_iss["share_pct"].max() * 1.42, 10)],
            title="",
        ),
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def render_pain_point_section(df: pd.DataFrame, show_issue_chart: bool = True, key_prefix: str = "overview"):
    """Render Granular Root-Cause Issues chart inside a unified card and Action Intelligence cards."""
    neg_reviews = df[df["sentiment"] == "negative"]
    total_neg = len(neg_reviews)

    if total_neg == 0:
        render_html(f"""
        <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;padding:18px 20px;">
            <div style="font-size:13.5px;font-weight:600;color:{TEXT_PRIMARY};margin-bottom:4px;">
                Pain-point intelligence
            </div>
            <div style="color:{TEXT_SECONDARY};font-size:13px;">No negative customer complaints detected in the active selection.</div>
        </div>
        """)
        return

    aspect_summary, issue_breakdown, _ = analyze_negative_aspects(neg_reviews)
    if not aspect_summary:
        st.info("No pain points extracted.")
        return

    if show_issue_chart and issue_breakdown:
        with st.container(border=True, key=f"chart_card_pain_issues_{key_prefix}"):
            render_chart_card_header(
                title="Top detected root-cause issues",
                subtitle="Granular failure modes extracted from negative review text",
            )
            render_issue_breakdown_chart(issue_breakdown)

    _PRI_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    top_aspects = sorted(
        aspect_summary,
        key=lambda x: (_PRI_ORDER.get(x["priority"], 2), -int(x["count"])),
    )[:4]

    row_html = []
    for item in top_aspects:
        pri = str(item["priority"]).upper()
        pri_col, pri_bg, pri_bdr = priority_style(pri)
        aspect_safe = html.escape(str(item["aspect"]))
        issue_safe = html.escape(str(item["issue"]))
        action_safe = html.escape(str(item["action"]))
        terms_chips = "".join(
            f'<span style="background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};color:{TEXT_SECONDARY};'
            f'border-radius:5px;padding:2px 7px;font-family:\'JetBrains Mono\',monospace;font-size:11px;'
            f'white-space:nowrap;">{html.escape(str(term))}</span>'
            for term in (item.get("terms") or [])[:4]
        )
        terms_row = (
            f'<div style="display:flex;flex-wrap:wrap;gap:5px;margin-top:7px;">{terms_chips}</div>'
            if terms_chips else ""
        )

        row_html.append(f"""
        <div class="remediation-row">
            <div>
                <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:5px;">
                    <span style="font-size:14px;font-weight:600;color:{TEXT_PRIMARY};letter-spacing:-0.01em;">{aspect_safe}</span>
                    <span style="background:{pri_bg};color:{pri_col};border:1px solid {pri_bdr};border-radius:5px;padding:1px 7px;font-size:10.5px;font-weight:600;white-space:nowrap;">{pri.capitalize()}</span>
                </div>
                <div style="display:flex;align-items:baseline;gap:8px;font-variant-numeric:tabular-nums;">
                    <span class="font-serif-num" style="font-size:21px;font-weight:500;color:{TEXT_PRIMARY};line-height:1.1;">{item['count']:,}</span>
                    <span style="font-size:11.5px;color:{TEXT_MUTED};">reviews</span>
                    <span style="font-size:12px;font-weight:600;color:{pri_col};margin-left:auto;">{item['share_pct']:.1f}% share</span>
                </div>
            </div>
            <div style="min-width:0;">
                <div style="font-size:10px;font-weight:600;color:{TEXT_CAPTION};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:3px;">Primary root cause</div>
                <div style="font-size:13.5px;font-weight:600;color:{TEXT_PRIMARY};line-height:1.35;">{issue_safe}</div>
                {terms_row}
            </div>
            <div style="background:{BG_SOFT_FILL};border:1px solid {BORDER_SUBTLE};border-radius:10px;padding:10px 14px;min-width:0;">
                <div style="font-size:10px;font-weight:600;color:{TEXT_MUTED};text-transform:uppercase;letter-spacing:0.05em;margin-bottom:3px;">Recommended action</div>
                <div style="font-size:13px;font-weight:500;color:{TEXT_PRIMARY};line-height:1.5;">{action_safe}</div>
            </div>
        </div>
        """)

    render_html(f"""
    <div style="background:{BG_CARD};border:1px solid {BORDER_SUBTLE};border-radius:14px;overflow:hidden;margin-bottom:14px;">
        <div style="padding:15px 20px 13px 20px;display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:10px;">
            <div>
                <div style="font-size:14px;font-weight:600;color:{TEXT_PRIMARY};letter-spacing:-0.015em;line-height:1.3;">
                    Aspect remediation &amp; action priority
                </div>
                <div style="font-size:12px;color:{TEXT_CAPTION};margin-top:2px;line-height:1.4;">
                    Operational interventions prioritized by defect severity and negative review share
                </div>
            </div>
            <span style="font-size:11.5px;color:{TEXT_CAPTION};font-family:'JetBrains Mono',monospace;font-variant-numeric:tabular-nums;white-space:nowrap;">
                {total_neg:,} negative reviews
            </span>
        </div>
        <div class="remediation-hdr">
            <div>Aspect &amp; volume</div>
            <div>Root cause &amp; recurring signals</div>
            <div>Intervention guidance</div>
        </div>
        {"".join(row_html)}
    </div>
    """)
