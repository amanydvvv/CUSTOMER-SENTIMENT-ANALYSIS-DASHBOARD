import streamlit as st
import plotly.io as pio
from frontend.ui_utils import render_html
from frontend.theme import (
    BG_SHELL,
    BG_APP,
    BG_SIDEBAR,
    BG_CARD,
    BG_SOFT_FILL,
    BG_INSET,
    BG_ACTIVE_NAV,
    BG_HOVER,
    BORDER_SUBTLE,
    BORDER_STRONG,
    BORDER_INPUT,
    DIVIDER_FEED,
    CARD_SHADOW,
    ELEVATED_PILL_SHADOW,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TEXT_MUTED,
    TEXT_CAPTION,
    ACCENT_PRIMARY,
    ACCENT_PRIMARY_HOVER,
    SEMANTIC_POS,
    SEMANTIC_NEG,
    SEMANTIC_NEU,
    PLOTLY_COLORWAY,
)
from frontend.pages import (
    about,
    overview,
    live_prediction,
    model_comparison,
    product_intelligence,
)
from frontend.components.sidebar_filters import render_sidebar_filters, render_sidebar_sku_selector


# Clean light Plotly template harmonized with Architectural Alabaster & Cobalt theme
pio.templates["sci_modern"] = pio.templates["plotly_white"]
pio.templates["sci_modern"].layout.colorway = PLOTLY_COLORWAY
pio.templates["sci_modern"].layout.paper_bgcolor = "rgba(0,0,0,0)"
pio.templates["sci_modern"].layout.plot_bgcolor = "rgba(0,0,0,0)"
pio.templates["sci_modern"].layout.font = dict(color=TEXT_PRIMARY, family="Inter, -apple-system, sans-serif")
pio.templates["sci_modern"].layout.hoverlabel = dict(
    bgcolor=BG_CARD,
    bordercolor=BORDER_STRONG,
    align="left",
    font=dict(color=TEXT_PRIMARY, family="Inter, -apple-system, sans-serif", size=12),
)
pio.templates.default = "sci_modern"

st.set_page_config(
    page_title="Sentiment Core · Beauty NLP Analytics",
    page_icon=":material/monitoring:",
    layout="wide",
    initial_sidebar_state="locked",
)

GLOBAL_THEME_CSS = f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Newsreader:ital,wght@0,400;0,500;0,600;1,400&display=swap');

    /* ── Design Tokens: Warm Stone Linen & Editorial Espresso ─────── */
    :root {{
        --bg-shell:        {BG_SHELL};
        --bg-app:          {BG_APP};
        --bg-sidebar:      {BG_SIDEBAR};
        --bg-card:         {BG_CARD};
        --bg-soft:         {BG_SOFT_FILL};
        --bg-inset:        {BG_INSET};
        --bg-hover:        {BG_HOVER};
        --border:          {BORDER_SUBTLE};
        --border-strong:   {BORDER_STRONG};

        --text-primary:    {TEXT_PRIMARY};
        --text-secondary:  {TEXT_SECONDARY};
        --text-muted:      {TEXT_MUTED};
        --text-caption:    {TEXT_CAPTION};

        --accent-primary:  {ACCENT_PRIMARY};
        --accent-pos:      {SEMANTIC_POS};
        --accent-warn:     {SEMANTIC_NEU};
        --accent-crit:     {SEMANTIC_NEG};

        --radius-card:     14px;
        --radius-pill:     8px;
        --ease-out:        cubic-bezier(0.23, 1, 0.32, 1);
    }}

    /* ── Base Warm Stone Frame & Optical Typography ───────────────── */
    html, body,
    [data-testid="stAppViewContainer"] {{
        background-color: var(--bg-shell) !important;
        color: var(--text-primary) !important;
        overflow-x: hidden !important;
        max-width: 100% !important;
        -webkit-font-smoothing: antialiased !important;
        -moz-osx-font-smoothing: grayscale !important;
    }}

    [data-testid="stAppViewContainer"] > .main,
    section[data-testid="stMain"] {{
        background-color: var(--bg-shell) !important;
        padding: 10px 10px 10px 0 !important;
        margin-top: 0 !important;
    }}

    .font-serif-hero {{
        font-family: 'Newsreader', Georgia, serif !important;
        font-variant-numeric: tabular-nums !important;
        letter-spacing: -0.03em !important;
        line-height: 1.02 !important;
    }}

    .font-serif-num {{
        font-family: 'Newsreader', Georgia, serif !important;
        font-variant-numeric: tabular-nums !important;
        letter-spacing: -0.02em !important;
    }}

    .font-serif-italic {{
        font-family: 'Newsreader', Georgia, serif !important;
        font-style: italic !important;
    }}

    body, p, h1, h2, h3, h4, h5, h6, label, input, select, textarea {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        font-feature-settings: "cv02", "cv03", "cv04", "cv11" !important;
        box-sizing: border-box !important;
    }}

    [data-testid*="stIcon"], [data-testid="stIconMaterial"],
    [class*="material-symbols"], [class*="material-icons"],
    .material-symbols-rounded, .material-symbols-outlined, .material-icons,
    [data-testid="stSidebarCollapseButton"] span,
    [data-testid="stSidebarCollapseButton"] svg {{
        font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', 'Material Icons', sans-serif !important;
    }}

    code, pre {{
        font-family: 'JetBrains Mono', ui-monospace, monospace !important;
        word-break: break-word !important;
        background-color: rgba(25, 24, 23, 0.04) !important;
        border: 1px solid rgba(25, 24, 23, 0.08) !important;
        color: {TEXT_PRIMARY} !important;
        padding: 1px 5px;
        border-radius: 5px;
    }}

    /* ── Hide Streamlit Default Chrome ──────────────────────────────── */
    #MainMenu, footer {{ display: none !important; visibility: hidden !important; height: 0 !important; }}
    [data-testid="stSidebarNav"],
    [data-testid="stSidebarNavItems"],
    nav[data-testid="stSidebarNav"] {{
        display: none !important; height: 0 !important; overflow: hidden !important;
    }}
    @media (min-width: 961px) {{
        header[data-testid="stHeader"], [data-testid="stHeader"] {{
            display: none !important; height: 0 !important; min-height: 0 !important;
            max-height: 0 !important; padding: 0 !important; margin: 0 !important;
            visibility: hidden !important;
        }}
    }}
    @media (max-width: 960px) {{
        header[data-testid="stHeader"], [data-testid="stHeader"] {{
            background: transparent !important;
            height: 2.4rem !important;
            min-height: 2.4rem !important;
        }}
    }}
    .stDeployButton, [data-testid="stToolbar"], [data-testid="stStatusWidget"] {{
        display: none !important;
    }}

    /* ── Main Inset Paper Workspace (Warm Frame -> White Sheet) ───── */
    .main .block-container,
    [data-testid="stMainBlockContainer"],
    [data-testid="stAppViewBlockContainer"],
    .block-container {{
        background-color: var(--bg-app) !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 16px !important;
        flex: 0 0 auto !important;
        flex-shrink: 0 !important;
        height: auto !important;
        max-height: none !important;
        min-height: calc(100vh - 20px) !important;
        padding: 1.05rem 1.85rem 2.0rem 1.85rem !important;
        max-width: 100% !important;
        width: 100% !important;
        margin: 0 0 10px 0 !important;
        box-sizing: border-box !important;
    }}

    /* ── Responsive Utility Grids & Unified Editorial Feed Sheet ──── */
    .kpi-grid-4 {{
        width: 100%;
        box-sizing: border-box;
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px;
        margin-bottom: 14px;
    }}

    .bench-grid-3 {{
        width: 100%;
        box-sizing: border-box;
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 12px;
        align-items: stretch;
        margin-bottom: 12px;
    }}

    .overview-split-hero {{
        width: 100%;
        box-sizing: border-box;
        display: grid;
        grid-template-columns: 1.25fr 1fr;
        gap: 14px;
        align-items: stretch;
        margin-bottom: 18px;
    }}

    .overview-split-bench {{
        width: 100%;
        box-sizing: border-box;
        display: grid;
        grid-template-columns: 1fr 1.8fr;
        gap: 14px;
        align-items: stretch;
        margin-bottom: 18px;
    }}

    .overview-split-guide {{
        width: 100%;
        box-sizing: border-box;
        display: grid;
        grid-template-columns: 1.3fr 1fr;
        gap: 14px;
        align-items: stretch;
    }}

    .attribution-grid-2 {{
        width: 100%;
        box-sizing: border-box;
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        font-size: 12px;
    }}

    .diag-split-grid {{
        width: 100%;
        box-sizing: border-box;
        display: grid;
        grid-template-columns: 1.2fr 1fr;
        gap: 12px;
        align-items: start;
    }}

    .batch-summary-grid {{
        width: 100%;
        box-sizing: border-box;
        display: grid;
        grid-template-columns: 2fr 1fr;
        gap: 14px;
        align-items: stretch;
        margin-bottom: 12px;
    }}

    .kpi-grid-hero {{
        width: 100%;
        box-sizing: border-box;
        display: grid;
        grid-template-columns: 1.65fr 1fr 1fr 1fr;
        gap: 12px;
        align-items: stretch;
        margin-bottom: 18px;
    }}

    .pulse-split-grid {{
        width: 100%;
        box-sizing: border-box;
        display: grid;
        grid-template-columns: 1.08fr 2.02fr;
        gap: 14px;
        align-items: stretch;
        margin-bottom: 4px;
    }}

    .sentiment-unified-grid {{
        display: grid;
        grid-template-columns: 160px 1fr;
        gap: 20px;
        align-items: center;
    }}

    .editorial-feed-row {{
        display: grid;
        grid-template-columns: 136px 1fr;
        gap: 16px;
        padding: 15px 18px;
        border-bottom: 1px solid {DIVIDER_FEED};
        align-items: start;
        transition: background-color 140ms ease;
    }}

    .editorial-feed-row:last-child {{
        border-bottom: none;
    }}

    .editorial-feed-gutter {{
        display: flex;
        flex-direction: column;
        gap: 4px;
        padding-top: 1px;
    }}

    .remediation-hdr {{
        display: grid;
        grid-template-columns: 225px 1fr 1.25fr;
        gap: 16px;
        padding: 9px 20px;
        background: {BG_SOFT_FILL};
        border-top: 1px solid {BORDER_SUBTLE};
        border-bottom: 1px solid {BORDER_SUBTLE};
        font-size: 10.5px;
        font-weight: 600;
        color: {TEXT_MUTED};
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}

    .remediation-row {{
        display: grid;
        grid-template-columns: 225px 1fr 1.25fr;
        gap: 16px;
        padding: 15px 20px;
        border-bottom: 1px solid {DIVIDER_FEED};
        align-items: center;
        transition: background-color 140ms ease;
    }}

    .remediation-row:last-child {{
        border-bottom: none;
    }}

    @media (hover: hover) and (pointer: fine) {{
        .editorial-feed-row:hover,
        .remediation-row:hover {{
            background-color: #FCFBF9;
        }}
    }}

    @media (max-width: 1180px) {{
        .sentiment-unified-grid {{
            grid-template-columns: 1fr !important;
            gap: 14px !important;
        }}
        .bench-grid-3 {{
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)) !important;
        }}
        [data-testid="stButtonGroup"] button,
        div[data-testid="stSegmentedControl"] button {{
            padding: 4px 8px !important;
            font-size: 11px !important;
        }}
    }}

    @media (max-width: 1024px) {{
        .kpi-grid-4,
        .kpi-grid-hero {{
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        }}
        .pulse-split-grid,
        .overview-split-hero,
        .overview-split-bench,
        .overview-split-guide,
        .diag-split-grid,
        .batch-summary-grid {{
            grid-template-columns: 1fr !important;
        }}
        .remediation-hdr {{
            display: none !important;
        }}
        .remediation-row {{
            grid-template-columns: 1fr !important;
            gap: 10px !important;
            padding: 14px 16px !important;
        }}
    }}

    @media (max-width: 960px) {{
        [data-testid="stAppViewContainer"] > .main,
        section[data-testid="stMain"] {{
            padding: 0 !important;
        }}
        .main .block-container,
        [data-testid="stMainBlockContainer"],
        [data-testid="stAppViewBlockContainer"],
        .block-container {{
            border-radius: 0 !important;
            border: none !important;
            margin: 0 !important;
            padding: 1rem 1.1rem 2rem 1.1rem !important;
        }}
    }}

    @media (max-width: 720px) {{
        .editorial-feed-row,
        .attribution-grid-2 {{
            grid-template-columns: 1fr !important;
            gap: 8px !important;
        }}
        .bench-grid-3 {{
            grid-template-columns: 1fr !important;
        }}
    }}

    @media (max-width: 640px) {{
        .kpi-grid-4,
        .kpi-grid-hero {{
            grid-template-columns: 1fr !important;
        }}
    }}

    div[class*="st-key-clear_history_btn"] {{
        display: flex !important;
        justify-content: flex-end !important;
        width: auto !important;
    }}

    div[class*="st-key-clear_history_btn"] button {{
        width: auto !important;
        padding: 4px 12px !important;
        min-height: 30px !important;
        font-size: 11.5px !important;
    }}

    [data-testid="stMainBlockContainer"] [data-testid="stElementContainer"]:not([class*="st-key-clear_history_btn"]),
    [data-testid="stMainBlockContainer"] [data-testid="stMarkdown"],
    [data-testid="stMainBlockContainer"] [data-testid="stMarkdownContainer"] {{
        width: 100% !important;
    }}

    [data-testid="stVerticalBlock"] {{ gap: 0.72rem !important; }}

    [data-testid="stMainBlockContainer"] h1,
    .main h1 {{
        color: {TEXT_PRIMARY} !important;
        font-weight: 600 !important;
        letter-spacing: -0.025em !important;
    }}

    /* ── Unified Chart Cards (Zero-Shadow Warm Hairline) ────────────── */
    div[class*="st-key-chart_card_"] {{
        background: {BG_CARD} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 14px !important;
        padding: 18px 20px 18px 20px !important;
        box-shadow: none !important;
        transition: border-color 140ms ease !important;
    }}

    div[class*="st-key-chart_card_rail_"] {{
        background: {BG_SOFT_FILL} !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 18px 18px 14px 18px !important;
        box-shadow: none !important;
    }}

    div[class*="st-key-chart_card_"] [data-testid="stVerticalBlock"] {{
        gap: 0.25rem !important;
    }}

    div[class*="st-key-chart_card_"] [data-testid="stButtonGroup"] > div,
    div[class*="st-key-chart_card_"] div[data-testid="stSegmentedControl"] > div {{
        flex-wrap: nowrap !important;
        width: fit-content !important;
        max-width: 100% !important;
    }}

    div[class*="st-key-chart_card_"] [data-testid="stButtonGroup"] button,
    div[class*="st-key-chart_card_"] div[data-testid="stSegmentedControl"] button {{
        padding: 4px 8px !important;
        font-size: 11px !important;
        white-space: nowrap !important;
    }}

    /* ── Keyboard Focus Visibility (WCAG 2.4.7 Double-Ring) ─────────── */
    button:focus-visible,
    input:focus-visible,
    textarea:focus-visible,
    select:focus-visible,
    [role="tab"]:focus-visible,
    [tabindex]:focus-visible {{
        outline: none !important;
        box-shadow: 0 0 0 2px {BG_CARD}, 0 0 0 4px {ACCENT_PRIMARY} !important;
    }}

    /* ── Secondary & Download Buttons (Crisp Paper Surface) ─────────── */
    [data-testid="stMainBlockContainer"] .stButton > button,
    [data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"],
    [data-testid="stDownloadButton"] button {{
        background: {BG_CARD} !important;
        color: {TEXT_PRIMARY} !important;
        border: 1px solid {BORDER_STRONG} !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        box-shadow: {CARD_SHADOW} !important;
        transition: transform 180ms var(--ease-out), background-color 140ms ease, border-color 140ms ease !important;
    }}

    [data-testid="stMainBlockContainer"] .stButton > button p,
    [data-testid="stMainBlockContainer"] .stButton > button span,
    [data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"] p,
    [data-testid="stDownloadButton"] button p,
    [data-testid="stDownloadButton"] button span {{
        color: {TEXT_PRIMARY} !important;
    }}

    /* ── Asymmetric Tactile Press Response (Fast Down / Crisp Release) */
    [data-testid="stButtonGroup"] button:active,
    div[data-testid="stSegmentedControl"] button:active,
    [data-testid="stTabs"] [role="tab"]:active,
    .stTabs [role="tab"]:active {{
        transform: scale(0.97) !important;
        transition-duration: 90ms !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button:active {{
        transform: scale(0.985) !important;
        transition-duration: 90ms !important;
    }}

    [data-testid="stMainBlockContainer"] .stButton > button:active,
    [data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"]:active,
    [data-testid="stDownloadButton"] button:active,
    [data-testid="stMainBlockContainer"] button[data-testid="stBaseButton-primary"]:active {{
        transform: scale(0.98) !important;
        transition-duration: 90ms !important;
    }}

    /* ── Primary CTA Buttons (Editorial Espresso) ───────────────────── */
    [data-testid="stMainBlockContainer"] button[data-testid="stBaseButton-primary"],
    [data-testid="stMainBlockContainer"] button[data-testid="baseButton-primary"],
    [data-testid="stMainBlockContainer"] .stButton > button[kind="primary"] {{
        background: {ACCENT_PRIMARY} !important;
        color: #FFFFFF !important;
        border: 1px solid {ACCENT_PRIMARY} !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 13.5px !important;
        min-height: 42px !important;
        box-shadow: {ELEVATED_PILL_SHADOW} !important;
        transition: transform 180ms var(--ease-out), background-color 140ms ease, border-color 140ms ease !important;
    }}

    [data-testid="stMainBlockContainer"] button[data-testid="stBaseButton-primary"] *,
    [data-testid="stMainBlockContainer"] button[data-testid="baseButton-primary"] *,
    [data-testid="stMainBlockContainer"] .stButton > button[kind="primary"] * {{
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
        font-weight: 600 !important;
        background: transparent !important;
    }}

    /* ── Fine-Pointer Hover Gating (Touch Safe) ─────────────────────── */
    @media (hover: hover) and (pointer: fine) {{
        [data-testid="stMainBlockContainer"] .stButton > button:hover,
        [data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"]:hover,
        [data-testid="stDownloadButton"] button:hover {{
            background: {BG_SOFT_FILL} !important;
            border-color: {TEXT_MUTED} !important;
        }}

        [data-testid="stMainBlockContainer"] button[data-testid="stBaseButton-primary"]:hover,
        [data-testid="stMainBlockContainer"] button[data-testid="baseButton-primary"]:hover,
        [data-testid="stMainBlockContainer"] .stButton > button[kind="primary"]:hover {{
            background: {ACCENT_PRIMARY_HOVER} !important;
            border-color: {ACCENT_PRIMARY_HOVER} !important;
        }}

        [data-testid="stTabs"] [role="tab"]:hover,
        .stTabs [role="tab"]:hover,
        .stTabs [data-baseweb="tab"]:hover {{
            background-color: rgba(255, 255, 255, 0.65) !important;
        }}

        [data-testid="stTabs"] [role="tab"]:hover p,
        [data-testid="stTabs"] [role="tab"]:hover span,
        .stTabs [role="tab"]:hover p,
        .stTabs [role="tab"]:hover span,
        .stTabs [data-baseweb="tab"]:hover p,
        .stTabs [data-baseweb="tab"]:hover span {{
            color: {TEXT_PRIMARY} !important;
        }}

        [data-testid="stExpander"] summary:hover {{
            background: {BG_SOFT_FILL} !important;
            border-color: {BORDER_STRONG} !important;
        }}

        section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-secondary"]:hover,
        section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="baseButton-secondary"]:hover,
        section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[kind="secondary"]:hover {{
            background: rgba(25, 24, 23, 0.05) !important;
            color: {TEXT_PRIMARY} !important;
        }}

        section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-secondary"]:hover *,
        section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="baseButton-secondary"]:hover *,
        section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[kind="secondary"]:hover * {{
            color: {TEXT_PRIMARY} !important;
            fill: {TEXT_PRIMARY} !important;
        }}

        section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[kind="primary"]:hover,
        section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[data-testid="stBaseButton-primaryFormSubmit"]:hover {{
            background: {ACCENT_PRIMARY_HOVER} !important;
            border-color: {ACCENT_PRIMARY_HOVER} !important;
        }}

        section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[kind="secondary"]:hover,
        section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[data-testid="stBaseButton-secondaryFormSubmit"]:hover {{
            background: {BG_SOFT_FILL} !important;
            border-color: {TEXT_MUTED} !important;
        }}

        section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button:hover {{
            background: {BG_HOVER} !important;
            color: {TEXT_PRIMARY} !important;
        }}
    }}

    /* ── Inputs, Selectboxes, MultiSelects ──────────────────────────── */
    .stTextInput input, .stTextArea textarea,
    .stSelectbox > div > div, .stMultiSelect > div > div {{
        background-color: {BG_CARD} !important;
        border: 1px solid {BORDER_INPUT} !important;
        color: {TEXT_PRIMARY} !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        font-size: 13px !important;
        line-height: 1.45 !important;
    }}

    .stTextInput input:focus, .stTextArea textarea:focus,
    .stSelectbox > div > div:focus-within,
    .stMultiSelect > div > div:focus-within {{
        border-color: {ACCENT_PRIMARY} !important;
        box-shadow: 0 0 0 2px rgba(25, 24, 23, 0.10) !important;
    }}

    .stSelectbox label, .stTextArea label, .stTextInput label,
    .stMultiSelect label, .stSlider label, .stRadio label, .stCheckbox label {{
        color: {TEXT_SECONDARY} !important;
        font-weight: 500 !important;
        font-size: 13px !important;
    }}

    [data-baseweb="tag"] {{
        background-color: {BG_INSET} !important;
        border: 1px solid {BORDER_STRONG} !important;
        color: {TEXT_PRIMARY} !important;
        border-radius: 6px !important;
    }}

    /* ── Tabs (Elevated Paper Thumb Inside Recessed Track) ──────────── */
    [data-testid="stTabs"] > div:first-child {{
        border-bottom: none !important;
        box-shadow: none !important;
    }}

    [data-testid="stTabs"] [role="tablist"],
    .stTabs [role="tablist"],
    .stTabs [data-baseweb="tab-list"] {{
        background: {BG_INSET} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 10px !important;
        padding: 4px !important;
        gap: 4px !important;
        width: fit-content !important;
        max-width: 100% !important;
        box-shadow: none !important;
    }}

    [data-testid="stTabs"] [role="tab"],
    .stTabs [role="tab"],
    .stTabs [data-baseweb="tab"] {{
        background-color: transparent !important;
        border-radius: 7px !important;
        padding: 5px 14px !important;
        height: auto !important;
        min-height: 30px !important;
        border: 1px solid transparent !important;
        white-space: nowrap !important;
        flex-shrink: 0 !important;
        box-shadow: none !important;
        transition: transform 120ms var(--ease-out), background-color 140ms ease, color 140ms ease, box-shadow 140ms ease !important;
    }}

    [data-testid="stTabs"] [role="tab"] p,
    [data-testid="stTabs"] [role="tab"] span,
    .stTabs [role="tab"] p,
    .stTabs [role="tab"] span,
    .stTabs [data-baseweb="tab"] p,
    .stTabs [data-baseweb="tab"] span {{
        font-size: 12.5px !important;
        font-weight: 500 !important;
        color: {TEXT_MUTED} !important;
        white-space: nowrap !important;
    }}

    [data-testid="stTabs"] [role="tab"][aria-selected="true"],
    .stTabs [role="tab"][aria-selected="true"],
    .stTabs [aria-selected="true"] {{
        background: {BG_CARD} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        box-shadow: {ELEVATED_PILL_SHADOW} !important;
    }}

    [data-testid="stTabs"] [role="tab"][aria-selected="true"] p,
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] span,
    .stTabs [role="tab"][aria-selected="true"] p,
    .stTabs [role="tab"][aria-selected="true"] span,
    .stTabs [aria-selected="true"] p,
    .stTabs [aria-selected="true"] span {{
        color: {TEXT_PRIMARY} !important;
        font-weight: 600 !important;
    }}

    [data-testid="stTabs"] .react-aria-SelectionIndicator,
    .stTabs .react-aria-SelectionIndicator,
    .stTabs [data-baseweb="tab-highlight"] {{
        display: none !important;
        height: 0 !important;
    }}

    /* ── Segmented Controls & Pills ─────────────────────────────────── */
    [data-testid="stButtonGroup"] > div,
    div[data-testid="stSegmentedControl"] > div {{
        background: {BG_INSET} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 10px !important;
        padding: 4px !important;
        gap: 4px !important;
    }}

    [data-testid="stButtonGroup"] button,
    div[data-testid="stSegmentedControl"] button {{
        background: transparent !important;
        border: 1px solid transparent !important;
        border-radius: 6px !important;
        color: {TEXT_MUTED} !important;
        font-size: 12px !important;
        font-weight: 500 !important;
        box-shadow: none !important;
        transition: transform 120ms var(--ease-out), background-color 140ms ease, color 140ms ease !important;
    }}

    [data-testid="stButtonGroup"] button[data-testid="stBaseButton-pillsActive"],
    [data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"],
    [data-testid="stButtonGroup"] button[aria-checked="true"],
    [data-testid="stButtonGroup"] button[aria-pressed="true"],
    [data-testid="stButtonGroup"] button[kind="segmented_controlActive"],
    [data-testid="stButtonGroup"] button[kind="pillsActive"],
    div[data-testid="stSegmentedControl"] button[aria-checked="true"] {{
        background: {BG_CARD} !important;
        border-color: {BORDER_SUBTLE} !important;
        color: {TEXT_PRIMARY} !important;
        font-weight: 600 !important;
        box-shadow: {ELEVATED_PILL_SHADOW} !important;
    }}

    [data-testid="stButtonGroup"] button[data-testid="stBaseButton-pillsActive"] *,
    [data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] *,
    [data-testid="stButtonGroup"] button[aria-checked="true"] *,
    [data-testid="stButtonGroup"] button[aria-pressed="true"] *,
    [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] *,
    [data-testid="stButtonGroup"] button[kind="pillsActive"] * {{
        color: {TEXT_PRIMARY} !important;
        font-weight: 600 !important;
    }}

    /* ── Expanders & Dataframes ─────────────────────────────────────── */
    [data-testid="stExpander"] summary,
    .streamlit-expanderHeader {{
        background: {BG_CARD} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 10px !important;
        color: {TEXT_PRIMARY} !important;
        font-size: 13px !important;
        font-weight: 500 !important;
        cursor: pointer !important;
        box-shadow: {CARD_SHADOW} !important;
        transition: border-color 140ms ease, background-color 140ms ease !important;
    }}

    [data-testid="stExpanderDetails"] {{
        background: {BG_CARD} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-top: none !important;
        border-radius: 0 0 10px 10px !important;
    }}

    [data-testid="stDataFrame"], [data-testid="stTable"] {{
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 10px !important;
        overflow: hidden !important;
        box-shadow: {CARD_SHADOW} !important;
    }}

    /* ── Sidebar Architecture (Borderless Warm-Stone Rail) ──────────── */
    section[data-testid="stSidebar"],
    [data-testid="stSidebar"] {{
        background: {BG_SIDEBAR} !important;
        border-right: none !important;
    }}

    @media (min-width: 961px) {{
        section[data-testid="stSidebar"],
        [data-testid="stSidebar"] {{
            display: flex !important;
            visibility: visible !important;
            opacity: 1 !important;
            width: 264px !important;
            min-width: 264px !important;
            max-width: 264px !important;
            transform: none !important;
            margin-left: 0 !important;
            left: 0 !important;
            z-index: 999 !important;
            position: relative !important;
            height: 100vh !important;
            overflow: hidden !important;
        }}

        [data-testid="stSidebarHeader"],
        div[data-testid="stSidebarHeader"],
        [data-testid="stSidebarCollapseButton"],
        button[data-testid="stSidebarCollapseButton"],
        [data-testid="stSidebarCollapsedControl"] {{
            display: none !important;
            height: 0 !important;
            min-height: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
        }}
    }}

    [data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarContent"],
    [data-testid="stSidebarUserContent"] {{
        display: flex !important;
        flex-direction: column !important;
        height: 100vh !important;
        max-height: 100vh !important;
        box-sizing: border-box !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        position: relative !important;
        z-index: 1 !important;
    }}

    [data-testid="stSidebarUserContent"] {{
        padding: 0.75rem 0.75rem 1rem 0.75rem !important;
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
    }}

    [data-testid="stSidebarUserContent"] > div {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
    }}

    [data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"] {{
        display: flex !important;
        flex-direction: column !important;
        justify-content: flex-start !important;
        gap: 5px !important;
        padding: 0 !important;
    }}

    [data-testid="stSidebar"] [data-testid="stElementContainer"],
    [data-testid="stSidebar"] [data-testid="stMarkdown"],
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
        flex-shrink: 0 !important;
        height: auto !important;
        overflow: visible !important;
        margin: 0 !important;
        padding: 0 !important;
    }}

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] div {{
        margin-bottom: 0 !important;
    }}

    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarUserContent"] {{
        scrollbar-width: none !important;
        -ms-overflow-style: none !important;
    }}
    [data-testid="stSidebar"]::-webkit-scrollbar,
    [data-testid="stSidebarUserContent"]::-webkit-scrollbar {{
        display: none !important; width: 0 !important;
    }}

    .nav-header-label {{
        display: block;
        font-size: 10.5px;
        font-weight: 600;
        color: {TEXT_CAPTION};
        letter-spacing: 0.06em;
        line-height: 1.3;
        padding: 2px 10px 6px 10px;
        text-transform: uppercase;
    }}

    /* ── Navigation Pills (Strictly Scoped to nav_btn_) ─────────────── */
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button {{
        position: relative !important;
        width: 100% !important;
        min-height: 35px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
        font-size: 13px !important;
        padding: 6px 12px 6px 14px !important;
        margin: 0 !important;
        transition: transform 110ms var(--ease-out), background-color 140ms ease, border-color 140ms ease, box-shadow 140ms ease !important;
        display: flex !important;
        align-items: center !important;
        gap: 10px !important;
        outline: none !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button > div {{
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        gap: 10px !important;
        width: 100% !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button p {{
        margin: 0 !important;
        line-height: 1.3 !important;
        font-size: 13px !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"],
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="baseButton-primary"],
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[kind="primary"] {{
        background: {BG_ACTIVE_NAV} !important;
        color: {TEXT_PRIMARY} !important;
        font-weight: 600 !important;
        border: 1px solid rgba(25, 24, 23, 0.08) !important;
        box-shadow: none !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"]::before,
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="baseButton-primary"]::before,
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[kind="primary"]::before {{
        content: "";
        position: absolute;
        left: 0;
        top: 7px;
        bottom: 7px;
        width: 2.5px;
        border-radius: 2px;
        background: {ACCENT_PRIMARY};
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"]:focus:not(:focus-visible),
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[kind="primary"]:focus:not(:focus-visible) {{
        box-shadow: none !important;
        border-color: rgba(25, 24, 23, 0.08) !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"] *,
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="baseButton-primary"] *,
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[kind="primary"] * {{
        color: {TEXT_PRIMARY} !important;
        font-weight: 600 !important;
        background: transparent !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"] [data-testid="stIconMaterial"],
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[kind="primary"] [data-testid="stIconMaterial"] {{
        color: {TEXT_PRIMARY} !important;
        fill: {TEXT_PRIMARY} !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-secondary"],
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="baseButton-secondary"],
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[kind="secondary"] {{
        background: transparent !important;
        color: {TEXT_SECONDARY} !important;
        border: 1px solid transparent !important;
        box-shadow: none !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-secondary"] *,
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[data-testid="baseButton-secondary"] *,
    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[kind="secondary"] * {{
        color: {TEXT_SECONDARY} !important;
        background: transparent !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button[kind="secondary"] [data-testid="stIconMaterial"] {{
        color: {TEXT_CAPTION} !important;
    }}

    section[data-testid="stSidebar"] div[class*="st-key-nav_btn_"] button:focus-visible {{
        outline: none !important;
        box-shadow: 0 0 0 2px {BG_SIDEBAR}, 0 0 0 4px {ACCENT_PRIMARY} !important;
    }}

    /* ── Compact Sidebar Utility Cards (Filters & SKU Selector) ──────── */
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) {{
        background: {BG_CARD} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 12px !important;
        padding: 12px 13px 13px 13px !important;
        margin-top: 8px !important;
        box-shadow: none !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stVerticalBlock"] {{
        gap: 0.50rem !important;
        min-height: 0 !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stForm"] {{
        border: none !important;
        padding: 0 !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) label {{
        font-size: 11px !important;
        font-weight: 600 !important;
        color: {TEXT_MUTED} !important;
        margin-bottom: 2px !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) .stTextInput input,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) .stDateInput input,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) .stMultiSelect > div > div,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) .stSelectbox > div > div {{
        background-color: {BG_SOFT_FILL} !important;
        border: 1px solid {BORDER_INPUT} !important;
        border-radius: 7px !important;
        font-size: 12px !important;
        min-height: 32px !important;
        color: {TEXT_PRIMARY} !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) .stDateInput input {{
        font-size: 11px !important;
        padding-left: 8px !important;
        padding-right: 8px !important;
        letter-spacing: -0.02em !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) .stTextInput input:focus,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) .stDateInput input:focus,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) .stMultiSelect > div > div:focus-within,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) .stSelectbox > div > div:focus-within {{
        background-color: {BG_CARD} !important;
        border-color: {ACCENT_PRIMARY} !important;
        box-shadow: 0 0 0 2px rgba(25, 24, 23, 0.08) !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] > div {{
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        gap: 4px !important;
        flex-wrap: wrap !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button {{
        background: {BG_SOFT_FILL} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 7px !important;
        color: {TEXT_SECONDARY} !important;
        font-size: 11px !important;
        font-weight: 500 !important;
        padding: 3px 7px !important;
        min-height: 26px !important;
        height: auto !important;
        box-shadow: none !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button p {{
        font-size: 11px !important;
        line-height: 1.25 !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[data-testid="stBaseButton-pillsActive"],
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"],
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[data-testid*="Active"],
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[kind="pillsActive"],
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[aria-pressed="true"],
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[aria-checked="true"],
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[aria-selected="true"] {{
        background: {ACCENT_PRIMARY} !important;
        border-color: {ACCENT_PRIMARY} !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        box-shadow: none !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[data-testid="stBaseButton-pillsActive"] *,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] *,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[data-testid*="Active"] *,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[kind="pillsActive"] *,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[aria-pressed="true"] *,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[aria-checked="true"] *,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) [data-testid="stButtonGroup"] button[aria-selected="true"] * {{
        color: #FFFFFF !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[kind="primary"],
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[data-testid="stBaseButton-primaryFormSubmit"] {{
        background: {ACCENT_PRIMARY} !important;
        border: 1px solid {ACCENT_PRIMARY} !important;
        border-radius: 8px !important;
        color: #FFFFFF !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        min-height: 34px !important;
        padding: 5px 10px !important;
        box-shadow: none !important;
        width: 100% !important;
        justify-content: center !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[kind="primary"] *,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[data-testid="stBaseButton-primaryFormSubmit"] * {{
        color: #FFFFFF !important;
        background: transparent !important;
        font-size: 12px !important;
        font-weight: 600 !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[kind="secondary"],
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[data-testid="stBaseButton-secondaryFormSubmit"] {{
        background: {BG_CARD} !important;
        border: 1px solid {BORDER_STRONG} !important;
        border-radius: 8px !important;
        color: {TEXT_PRIMARY} !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        min-height: 34px !important;
        padding: 5px 8px !important;
        box-shadow: none !important;
        width: 100% !important;
        justify-content: center !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[kind="secondary"] *,
    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) button[data-testid="stBaseButton-secondaryFormSubmit"] * {{
        color: {TEXT_PRIMARY} !important;
        background: transparent !important;
        font-size: 12px !important;
        font-weight: 600 !important;
    }}

    section[data-testid="stSidebar"] :is(div[class*="st-key-sidebar_filter_card"], div[class*="st-key-sidebar_sku_card"]) .stCheckbox label p {{
        font-size: 12px !important;
        color: {TEXT_SECONDARY} !important;
    }}

    /* ── One-Shot Live Result Arrival (@starting-style) ─────────────── */
    .live-result-enter {{
        opacity: 1;
        transform: translateY(0) scale(1);
        transition: opacity 190ms var(--ease-out), transform 190ms var(--ease-out);
    }}

    @starting-style {{
        .live-result-enter {{
            opacity: 0;
            transform: translateY(4px) scale(0.992);
        }}
    }}

    /* ── Warm Stone Skeleton Shimmers & Compact Workbench ───────────── */
    @keyframes skeletonPulse {{
        0%, 100% {{ background-position: 100% 50%; }}
        50% {{ background-position: 0% 50%; }}
    }}

    .skeleton-block {{
        background: linear-gradient(90deg, #F3F0EA 25%, #E8E2D7 50%, #F3F0EA 75%);
        background-size: 220% 100%;
        animation: skeletonPulse 1.35s ease-in-out infinite;
        border-radius: 7px;
    }}

    :is(div[class*="st-key-live_workbench_card"], div[class*="st-key-live_batch_workbench_card"]) {{
        background: {BG_CARD} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 14px !important;
        padding: 10px 14px 11px 14px !important;
        margin-bottom: 8px !important;
    }}

    :is(div[class*="st-key-live_workbench_card"], div[class*="st-key-live_batch_workbench_card"]) [data-testid="stVerticalBlock"] {{
        gap: 0.34rem !important;
        min-height: 0 !important;
    }}

    :is(div[class*="st-key-live_workbench_card"], div[class*="st-key-live_batch_workbench_card"]) label {{
        font-size: 11px !important;
        font-weight: 600 !important;
        color: {TEXT_MUTED} !important;
        margin-bottom: 1px !important;
    }}

    :is(div[class*="st-key-live_workbench_card"], div[class*="st-key-live_batch_workbench_card"]) button[kind="primary"],
    :is(div[class*="st-key-live_workbench_card"], div[class*="st-key-live_batch_workbench_card"]) button[kind="secondary"] {{
        min-height: 32px !important;
        height: 32px !important;
        font-size: 12px !important;
        padding: 3px 11px !important;
    }}

    :is(div[class*="st-key-live_workbench_card"], div[class*="st-key-live_batch_workbench_card"]) [data-testid="stButtonGroup"] button,
    :is(div[class*="st-key-live_workbench_card"], div[class*="st-key-live_batch_workbench_card"]) div[data-testid="stSegmentedControl"] button {{
        padding: 2px 9px !important;
        min-height: 26px !important;
        font-size: 11.5px !important;
    }}

    :is(div[class*="st-key-live_workbench_card"], div[class*="st-key-live_batch_workbench_card"]) .stTextArea textarea {{
        font-size: 13px !important;
        line-height: 1.42 !important;
        padding: 6px 10px !important;
    }}

    :is(div[class*="st-key-live_workbench_card"], div[class*="st-key-live_batch_workbench_card"]) [data-testid="stCheckbox"] label p {{
        font-size: 12px !important;
        font-weight: 500 !important;
    }}

    [data-testid="stAppViewContainer"] :is(button, a, summary, [role="tab"], [tabindex]):focus-visible {{
        outline: none !important;
        box-shadow: 0 0 0 2px {BG_CARD}, 0 0 0 4px {ACCENT_PRIMARY} !important;
    }}

    /* Reduced-Motion & High-Contrast Accessibility */
    @media (prefers-reduced-motion: reduce) {{
        *, *::before, *::after {{
            transition-property: background-color, border-color, color, opacity !important;
            transition-duration: 120ms !important;
            transform: none !important;
            animation: none !important;
        }}
        .skeleton-block {{
            background: #F1EDE5 !important;
        }}
    }}

    @media (prefers-contrast: more) {{
        div[class*="st-key-chart_card_"],
        .editorial-feed-sheet {{
            border-color: {TEXT_MUTED} !important;
        }}
    }}

    /* Crisp Subtle Scrollbar */
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: transparent; }}
    ::-webkit-scrollbar-thumb {{ background: rgba(25, 24, 23, 0.14); border-radius: 4px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: rgba(25, 24, 23, 0.28); }}
</style>
"""

render_html(GLOBAL_THEME_CSS)

PAGES = {
    "Historical Pulse": overview,
    "Live Inference": live_prediction,
    "Benchmark Zoo": model_comparison,
    "Product Insights": product_intelligence,
    "System Overview": about,
}

PAGE_ICONS = {
    "Historical Pulse": ":material/monitoring:",
    "Live Inference": ":material/bolt:",
    "Benchmark Zoo": ":material/leaderboard:",
    "Product Insights": ":material/inventory_2:",
    "System Overview": ":material/layers:",
}


def render_sidebar():
    with st.sidebar:
        render_html('<div class="nav-header-label">Navigation</div>')

        for page_name in PAGES.keys():
            is_active = st.session_state.get("current_page") == page_name
            if st.button(
                page_name,
                icon=PAGE_ICONS.get(page_name),
                key=f"nav_btn_{page_name}",
                width="stretch",
                type="primary" if is_active else "secondary",
            ):
                st.session_state["current_page"] = page_name
                st.rerun()

        active_page = st.session_state.get("current_page")
        if active_page == "Historical Pulse":
            render_sidebar_filters()
        elif active_page == "Product Insights":
            render_sidebar_sku_selector()


def main():
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "Historical Pulse"

    current = st.session_state.get("current_page", "")
    if current not in PAGES:
        old_mapping = {
            "01 · Historical Pulse": "Historical Pulse",
            "Overall Analysis": "Historical Pulse",
            "Historical": "Historical Pulse",
            "02 · Live Inference": "Live Inference",
            "Live": "Live Inference",
            "Inference": "Live Inference",
            "03 · Keyword": "Historical Pulse",
            "Keyword": "Historical Pulse",
            "Aspect Explorer": "Historical Pulse",
            "03 · Benchmark Zoo": "Benchmark Zoo",
            "04 · Benchmark Zoo": "Benchmark Zoo",
            "Model Comparison": "Benchmark Zoo",
            "Benchmark": "Benchmark Zoo",
            "04 · Product Insights": "Product Insights",
            "05 · Product Insights": "Product Insights",
            "Product Intelligence": "Product Insights",
            "Product": "Product Insights",
            "05 · System Overview": "System Overview",
            "06 · System Overview": "System Overview",
            "Executive Overview": "System Overview",
            "About": "System Overview",
        }
        for old_sub, new_key in old_mapping.items():
            if old_sub.lower() in current.lower():
                st.session_state["current_page"] = new_key
                break
        else:
            st.session_state["current_page"] = "Historical Pulse"

    render_sidebar()

    page_module = PAGES[st.session_state["current_page"]]
    page_module.render()


if __name__ == "__main__":
    main()
