import streamlit as st
import plotly.io as pio
from frontend.ui_utils import render_html
from frontend.data_loader import load_dataset_metadata
from frontend.theme import (
    BG_APP,
    BG_SIDEBAR,
    BG_CARD,
    BG_SOFT_FILL,
    BG_INSET,
    BG_HOVER,
    BORDER_SUBTLE,
    BORDER_STRONG,
    DIVIDER_HAIRLINE,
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
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

    /* ── Design Tokens: Architectural Alabaster & Editorial Cobalt ──── */
    :root {{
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

        --radius-card:     12px;
        --radius-pill:     9px;
        --ease-out:        cubic-bezier(0.23, 1, 0.32, 1);
    }}

    /* ── Base Canvas & Optical Typography ───────────────────────────── */
    html, body,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"],
    .main,
    .block-container {{
        background-color: var(--bg-app) !important;
        color: var(--text-primary) !important;
        overflow-x: hidden !important;
        max-width: 100% !important;
        -webkit-font-smoothing: antialiased !important;
        -moz-osx-font-smoothing: grayscale !important;
    }}

    [data-testid="stAppViewContainer"] > .main {{
        background: var(--bg-app) !important;
        padding-top: 0 !important;
        margin-top: 0 !important;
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
        background-color: {BG_INSET} !important;
        color: {TEXT_PRIMARY} !important;
        padding: 1px 6px;
        border-radius: 5px;
    }}

    /* ── Hide Streamlit Default Chrome ──────────────────────────────── */
    #MainMenu, footer {{ display: none !important; visibility: hidden !important; height: 0 !important; }}
    [data-testid="stSidebarNav"],
    [data-testid="stSidebarNavItems"],
    nav[data-testid="stSidebarNav"] {{
        display: none !important; height: 0 !important; overflow: hidden !important;
    }}
    header[data-testid="stHeader"], [data-testid="stHeader"] {{
        display: none !important; height: 0 !important; min-height: 0 !important;
        max-height: 0 !important; padding: 0 !important; margin: 0 !important;
        visibility: hidden !important;
    }}
    .stDeployButton, [data-testid="stToolbar"], [data-testid="stStatusWidget"] {{
        display: none !important;
    }}

    /* ── Main Layout Container (No Rerun Flicker Keyframes) ─────────── */
    .main .block-container,
    [data-testid="stMainBlockContainer"],
    [data-testid="stAppViewBlockContainer"],
    .block-container {{
        padding-top: 1.25rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        max-width: 100% !important;
        width: 100% !important;
        margin: 0 !important;
    }}

    [data-testid="stMainBlockContainer"] [data-testid="stElementContainer"],
    [data-testid="stMainBlockContainer"] [data-testid="stMarkdown"],
    [data-testid="stMainBlockContainer"] [data-testid="stMarkdownContainer"] {{
        width: 100% !important;
    }}

    [data-testid="stVerticalBlock"] {{ gap: 0.72rem !important; }}

    [data-testid="stMainBlockContainer"] h1,
    .main h1 {{
        color: {TEXT_PRIMARY} !important;
        font-weight: 700 !important;
        letter-spacing: -0.025em !important;
    }}

    /* ── Unified Chart Cards (Streamlit 1.59 keyed border container) ─ */
    div[class*="st-key-chart_card_"] {{
        background: {BG_CARD} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 12px !important;
        padding: 18px 20px 18px 20px !important;
        box-shadow: {CARD_SHADOW} !important;
        transition: border-color 140ms ease, box-shadow 140ms ease !important;
    }}

    div[class*="st-key-chart_card_"] [data-testid="stVerticalBlock"] {{
        gap: 0.25rem !important;
    }}

    div[class*="st-key-chart_card_"] [data-testid="stButtonGroup"] button,
    div[class*="st-key-chart_card_"] div[data-testid="stSegmentedControl"] button {{
        padding: 4px 10px !important;
        font-size: 11.5px !important;
        white-space: nowrap !important;
    }}

    /* ── Keyboard Focus Visibility (WCAG 2.4.7) ─────────────────────── */
    button:focus-visible,
    input:focus-visible,
    textarea:focus-visible,
    select:focus-visible,
    [tabindex]:focus-visible {{
        outline: 2px solid {ACCENT_PRIMARY} !important;
        outline-offset: 2px !important;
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
        transition: transform 120ms var(--ease-out), background-color 140ms ease, border-color 140ms ease !important;
    }}

    [data-testid="stMainBlockContainer"] .stButton > button p,
    [data-testid="stMainBlockContainer"] .stButton > button span,
    [data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"] p,
    [data-testid="stDownloadButton"] button p,
    [data-testid="stDownloadButton"] button span {{
        color: {TEXT_PRIMARY} !important;
    }}

    /* ── Tactile Press Response (Emil / Apple Instant Press) ────────── */
    [data-testid="stButtonGroup"] button:active,
    div[data-testid="stSegmentedControl"] button:active,
    section[data-testid="stSidebar"] .stButton > button:active {{
        transform: scale(0.97) !important;
    }}

    [data-testid="stMainBlockContainer"] .stButton > button:active,
    [data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"]:active,
    [data-testid="stDownloadButton"] button:active {{
        transform: scale(0.985) !important;
    }}

    /* ── Primary CTA Buttons (Editorial Cobalt) ─────────────────────── */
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
        transition: transform 120ms var(--ease-out), background-color 140ms ease, border-color 140ms ease !important;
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

        .stTabs [data-baseweb="tab"]:hover {{
            background-color: rgba(255, 255, 255, 0.65) !important;
        }}

        .stTabs [data-baseweb="tab"]:hover p,
        .stTabs [data-baseweb="tab"]:hover span {{
            color: {TEXT_PRIMARY} !important;
        }}

        [data-testid="stExpander"] summary:hover {{
            background: {BG_SOFT_FILL} !important;
            border-color: {BORDER_STRONG} !important;
        }}

        section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover,
        section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"]:hover,
        section[data-testid="stSidebar"] button[kind="secondary"]:hover {{
            background: rgba(255, 255, 255, 0.72) !important;
            color: {TEXT_PRIMARY} !important;
        }}

        section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover *,
        section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"]:hover *,
        section[data-testid="stSidebar"] button[kind="secondary"]:hover * {{
            color: {TEXT_PRIMARY} !important;
            fill: {TEXT_PRIMARY} !important;
        }}

        div[class*="st-key-chart_card_"]:hover {{
            border-color: {BORDER_STRONG} !important;
        }}
    }}

    /* ── Inputs, Selectboxes, MultiSelects ──────────────────────────── */
    .stTextInput input, .stTextArea textarea,
    .stSelectbox > div > div, .stMultiSelect > div > div {{
        background-color: {BG_CARD} !important;
        border: 1px solid {BORDER_STRONG} !important;
        color: {TEXT_PRIMARY} !important;
        border-radius: 8px !important;
        box-shadow: {CARD_SHADOW} !important;
    }}

    .stTextInput input:focus, .stTextArea textarea:focus,
    .stSelectbox > div > div:focus-within,
    .stMultiSelect > div > div:focus-within {{
        border-color: {ACCENT_PRIMARY} !important;
        box-shadow: 0 0 0 2px rgba(29, 78, 216, 0.14) !important;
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
    .stTabs [data-baseweb="tab-list"] {{
        background: {BG_INSET} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        border-radius: 10px !important;
        padding: 4px !important;
        gap: 4px !important;
    }}

    .stTabs [data-baseweb="tab"] {{
        background-color: transparent !important;
        border-radius: 7px !important;
        padding: 7px 16px !important;
        border: 1px solid transparent !important;
        transition: background-color 140ms ease, color 140ms ease, box-shadow 140ms ease !important;
    }}

    .stTabs [data-baseweb="tab"] p,
    .stTabs [data-baseweb="tab"] span {{
        font-size: 13px !important;
        font-weight: 500 !important;
        color: {TEXT_MUTED} !important;
    }}

    .stTabs [aria-selected="true"] {{
        background: {BG_CARD} !important;
        border: 1px solid {BORDER_SUBTLE} !important;
        box-shadow: {ELEVATED_PILL_SHADOW} !important;
    }}

    .stTabs [aria-selected="true"] p,
    .stTabs [aria-selected="true"] span {{
        color: {TEXT_PRIMARY} !important;
        font-weight: 600 !important;
    }}

    .stTabs [data-baseweb="tab-highlight"] {{ display: none !important; }}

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

    /* ── Sidebar Architecture (Clean Linear / Craft Navigation Rail) ─── */
    section[data-testid="stSidebar"],
    [data-testid="stSidebar"] {{
        display: flex !important;
        visibility: visible !important;
        opacity: 1 !important;
        width: 248px !important;
        min-width: 248px !important;
        max-width: 248px !important;
        transform: none !important;
        margin-left: 0 !important;
        left: 0 !important;
        z-index: 999 !important;
        position: relative !important;
        height: 100vh !important;
        background: {BG_SIDEBAR} !important;
        border-right: 1px solid {BORDER_SUBTLE} !important;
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
        padding: 1.25rem 0.75rem 1rem 0.75rem !important;
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
    }}

    [data-testid="stSidebarUserContent"] > div {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
        min-height: 100% !important;
    }}

    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
        display: flex !important;
        flex-direction: column !important;
        min-height: 100% !important;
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
        padding: 2px 10px 8px 10px;
        text-transform: uppercase;
    }}

    /* Navigation Pills — Flush Alignment & Tactile Active Indicator */
    section[data-testid="stSidebar"] div[data-testid="stButton"] > button,
    section[data-testid="stSidebar"] .stButton > button {{
        position: relative !important;
        width: 100% !important;
        min-height: 36px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
        font-size: 13px !important;
        padding: 7px 12px 7px 16px !important;
        margin: 0 !important;
        transition: transform 110ms var(--ease-out), background-color 140ms ease, border-color 140ms ease, box-shadow 140ms ease !important;
        display: flex !important;
        align-items: center !important;
        gap: 10px !important;
        outline: none !important;
    }}

    section[data-testid="stSidebar"] div[data-testid="stButton"] > button > div,
    section[data-testid="stSidebar"] .stButton > button > div {{
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        gap: 10px !important;
        width: 100% !important;
    }}

    section[data-testid="stSidebar"] button p {{
        margin: 0 !important;
        line-height: 1.3 !important;
        font-size: 13px !important;
    }}

    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"],
    section[data-testid="stSidebar"] button[data-testid="baseButton-primary"],
    section[data-testid="stSidebar"] button[kind="primary"] {{
        background: {BG_CARD} !important;
        color: {TEXT_PRIMARY} !important;
        font-weight: 600 !important;
        border: 1px solid rgba(15, 23, 42, 0.08) !important;
        box-shadow: {ELEVATED_PILL_SHADOW} !important;
    }}

    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]::before,
    section[data-testid="stSidebar"] button[data-testid="baseButton-primary"]::before,
    section[data-testid="stSidebar"] button[kind="primary"]::before {{
        content: "";
        position: absolute;
        left: 5px;
        top: 8px;
        bottom: 8px;
        width: 3px;
        border-radius: 99px;
        background: {ACCENT_PRIMARY};
    }}

    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:focus,
    section[data-testid="stSidebar"] button[kind="primary"]:focus {{
        box-shadow: {ELEVATED_PILL_SHADOW} !important;
        border-color: rgba(15, 23, 42, 0.08) !important;
    }}

    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] *,
    section[data-testid="stSidebar"] button[data-testid="baseButton-primary"] *,
    section[data-testid="stSidebar"] button[kind="primary"] * {{
        color: {TEXT_PRIMARY} !important;
        font-weight: 600 !important;
        background: transparent !important;
    }}

    section[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] [data-testid="stIconMaterial"],
    section[data-testid="stSidebar"] button[kind="primary"] [data-testid="stIconMaterial"] {{
        color: {ACCENT_PRIMARY} !important;
        fill: {ACCENT_PRIMARY} !important;
    }}

    section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"],
    section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"],
    section[data-testid="stSidebar"] button[kind="secondary"] {{
        background: transparent !important;
        color: {TEXT_SECONDARY} !important;
        border: 1px solid transparent !important;
        box-shadow: none !important;
    }}

    section[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] *,
    section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"] *,
    section[data-testid="stSidebar"] button[kind="secondary"] * {{
        color: {TEXT_SECONDARY} !important;
        background: transparent !important;
    }}

    section[data-testid="stSidebar"] button[kind="secondary"] [data-testid="stIconMaterial"] {{
        color: {TEXT_CAPTION} !important;
    }}

    .sidebar-spacer {{
        flex-grow: 1 !important;
        min-height: 20px !important;
    }}

    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div:has(.sidebar-spacer) {{
        flex-grow: 1 !important;
        display: flex !important;
    }}

    /* Minimal Editorial Status Footer (Replaces Cramped Debug Table) */
    .sidebar-status-card {{
        width: 100% !important;
        margin-top: auto !important;
        padding: 12px 13px;
        background: rgba(255, 255, 255, 0.9);
        border: 1px solid {BORDER_SUBTLE};
        border-radius: 10px;
        box-shadow: {CARD_SHADOW};
        box-sizing: border-box;
    }}

    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div:has(.sidebar-status-card) {{
        margin-top: auto !important;
        width: 100% !important;
    }}

    .status-header-row {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        margin-bottom: 10px;
        padding-bottom: 8px;
        border-bottom: 1px solid {DIVIDER_HAIRLINE};
    }}

    .status-pill-left {{
        display: flex;
        align-items: center;
        gap: 7px;
        font-size: 11.5px;
        font-weight: 600;
        color: {TEXT_PRIMARY};
    }}

    .status-dot {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        display: inline-block;
        flex-shrink: 0;
    }}

    .status-port-badge {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 10px;
        font-weight: 500;
        color: {TEXT_CAPTION};
        background: {BG_SOFT_FILL};
        padding: 1px 6px;
        border-radius: 4px;
    }}

    .status-kv-list {{
        display: flex;
        flex-direction: column;
        gap: 5px;
    }}

    .status-kv-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 11.5px;
        line-height: 1.3;
    }}

    .status-kv-label {{ color: {TEXT_CAPTION}; font-weight: 500; }}
    .status-kv-value {{ color: {TEXT_PRIMARY}; font-weight: 600; font-variant-numeric: tabular-nums; }}

    /* Reduced-Motion Accessibility (Keep Color/Opacity, Drop Movement) */
    @media (prefers-reduced-motion: reduce) {{
        *, *::before, *::after {{
            transition-property: background-color, border-color, color, opacity !important;
            transition-duration: 120ms !important;
            animation-duration: 0.01ms !important;
        }}
        button:active {{
            transform: none !important;
        }}
    }}

    /* Crisp Subtle Scrollbar */
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: transparent; }}
    ::-webkit-scrollbar-thumb {{ background: rgba(15, 23, 42, 0.14); border-radius: 4px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: rgba(15, 23, 42, 0.28); }}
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


def _check_backend_status() -> bool:
    import urllib.request
    from frontend.api_client import API_BASE_URL
    try:
        req = urllib.request.Request(f"{API_BASE_URL}/health", headers={"User-Agent": "Streamlit"})
        with urllib.request.urlopen(req, timeout=1.0) as res:
            return res.status == 200
    except Exception:
        return False


def render_sidebar():
    meta = load_dataset_metadata()
    corpus_rows = int(meta.get("final_usable_rows", 85663))

    with st.sidebar:
        render_html(f"""
        <div style="padding:14px 10px 10px 10px;margin-bottom:4px;">
            <div style="font-size:15px;font-weight:700;color:{TEXT_PRIMARY};letter-spacing:-0.02em;line-height:1.1;">Sentiment Core</div>
            <div style="font-size:11px;font-weight:500;color:{TEXT_CAPTION};letter-spacing:0.02em;margin-top:2px;">Beauty NLP Analytics</div>
        </div>
        """)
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

        render_html('<div class="sidebar-spacer"></div>')

        is_connected = _check_backend_status()
        dot_color = SEMANTIC_POS if is_connected else SEMANTIC_NEG
        status_text = "API Connected" if is_connected else "API Disconnected"

        render_html(f"""
        <div class="sidebar-status-card">
            <div class="status-header-row">
                <div class="status-pill-left">
                    <span class="status-dot" style="background-color:{dot_color};box-shadow:0 0 0 2.5px {dot_color}22;"></span>
                    <span>{status_text}</span>
                </div>
                <span class="status-port-badge">:8000</span>
            </div>
            <div class="status-kv-list">
                <div class="status-kv-row">
                    <span class="status-kv-label">Corpus</span>
                    <span class="status-kv-value">{corpus_rows:,} Reviews</span>
                </div>
                <div class="status-kv-row">
                    <span class="status-kv-label">Model</span>
                    <span class="status-kv-value">Balanced LR</span>
                </div>
                <div class="status-kv-row">
                    <span class="status-kv-label">Macro Recall</span>
                    <span class="status-kv-value" style="color:{SEMANTIC_POS};">70.84%</span>
                </div>
            </div>
        </div>
        """)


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
