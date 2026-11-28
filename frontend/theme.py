"""
theme.py
────────
Centralized Crisp Alabaster & Editorial Cobalt design tokens for Sentiment Core — Beauty NLP Analytics.
All foreground/background pairs are mathematically verified for WCAG 2.2 AA (>= 4.65:1 contrast)
while keeping a calm surface hierarchy (Canvas -> Mist Sidebar -> Elevated Card -> Soft Recessed Fill).
"""

# ── 1. Architectural Alabaster & Slate Surfaces ──────────────────────────────
BG_APP = "#F8FAFC"        # Luminous cool alabaster canvas
BG_SIDEBAR = "#F1F4F8"    # Whisper-cool mist sidebar
BG_CARD = "#FFFFFF"       # Crisp elevated sheet
BG_SOFT_FILL = "#F4F6FA"  # Borderless recessed data tile
BG_INSET = "#EAEEF4"      # Recessed segmented track / bar background
BG_HOVER = "#E6ECF5"      # Tactile fine-pointer hover wash

BORDER_SUBTLE = "#E2E8F0"
BORDER_STRONG = "#CBD5E1"
GRID_LINE = "rgba(15, 23, 42, 0.06)"
DIVIDER_HAIRLINE = "rgba(15, 23, 42, 0.06)"
CARD_SHADOW = "0 1px 2px rgba(15, 23, 42, 0.04), 0 1px 3px rgba(15, 23, 42, 0.02)"
ELEVATED_PILL_SHADOW = "0 1px 3px rgba(15, 23, 42, 0.08), 0 1px 1px rgba(15, 23, 42, 0.04)"

# ── 2. Deep Slate Ink Typography (WCAG 2.2 AA verified) ──────────────────────
TEXT_PRIMARY = "#0F172A"    # Deep architectural slate-ink (17.8:1 on card)
TEXT_SECONDARY = "#334155"  # Editorial charcoal slate (10.3:1 on card)
TEXT_MUTED = "#475569"      # Scannable labels, chart ticks, table headers (6.5:1 on inset)
TEXT_CAPTION = "#566478"    # Timestamps, ASIN IDs, helper text (>= 5.1:1 on inset)

# ── 3. Interactive Brand Accent (Editorial Cobalt) ───────────────────────────
ACCENT_PRIMARY = "#1D4ED8"
ACCENT_PRIMARY_HOVER = "#1E40AF"
ACCENT_DATA = "#2563EB"
ACCENT_DATA_SOFT = "#EFF6FF"
ACCENT_DATA_BORDER = "#BFDBFE"

# ── 4. Calibrated Modern Semantic Palette (WCAG 2.2 AA >= 4.7:1) ─────────────
SEMANTIC_POS = "#0B7250"         # Refined emerald jade
SEMANTIC_POS_SOFT = "#ECFDF5"
SEMANTIC_POS_BORDER = "#A7F3D0"

SEMANTIC_NEG = "#BE123C"         # Refined crimson rose
SEMANTIC_NEG_SOFT = "#FFF1F2"
SEMANTIC_NEG_BORDER = "#FECDD3"

SEMANTIC_NEU = "#A14B08"         # Rich warm amber
SEMANTIC_NEU_SOFT = "#FFFBEB"
SEMANTIC_NEU_BORDER = "#FDE68A"

SEMANTIC_TOP_TIER = "#065F46"    # Deep pine emerald
SEMANTIC_TOP_TIER_SOFT = "#E6F7F0"
SEMANTIC_TOP_TIER_BORDER = "#99E2C8"

# ── 5. Harmonized Light-Mode Chart Palettes ──────────────────────────────────
PLOTLY_COLORWAY = [
    ACCENT_PRIMARY,
    SEMANTIC_POS,
    SEMANTIC_NEU,
    SEMANTIC_NEG,
    "#3B82F6",
    TEXT_MUTED,
    "#818CF8",
]

STAR_COLORS = {
    "5 ★": SEMANTIC_POS,
    "4 ★": "#10966B",
    "3 ★": SEMANTIC_NEU,
    "2 ★": "#D9485F",
    "1 ★": SEMANTIC_NEG,
}

# Smooth cobalt-to-periwinkle ramp highlighting dominant aspect without clashing
ASPECT_DONUT_PALETTE = [
    "#1D4ED8",
    "#3B82F6",
    "#60A5FA",
    "#818CF8",
    "#A5B4FC",
    "#C7D2FE",
    "#DBEAFE",
    "#EFF6FF",
]

NEGATIVE_SEVERITY_SCALE = [
    "#BE123C",
    "#CF2D53",
    "#DF4D6D",
    "#C86B7F",
    "#9E7C87",
    "#7D8393",
    "#64748B",
]

BENCHMARK_METRIC_COLORS = [
    "#94A3B8",     # Accuracy (baseline reference)
    SEMANTIC_POS,  # Macro Recall (decisive metric)
    ACCENT_PRIMARY,  # Macro Precision
    "#6366F1",     # Macro F1
    "#CBD5E1",     # Weighted F1
]

# Luminous sage scale preserving >9:1 ink readability inside confusion matrices
CONFUSION_COLORSCALE = [
    [0.0, "#F4F6FA"],
    [0.5, "#BFEAD9"],
    [1.0, "#5CD4A5"],
]

_SENTIMENT_STYLES = {
    "POSITIVE": (SEMANTIC_POS, SEMANTIC_POS_SOFT, SEMANTIC_POS_BORDER),
    "NEGATIVE": (SEMANTIC_NEG, SEMANTIC_NEG_SOFT, SEMANTIC_NEG_BORDER),
    "NEUTRAL": (SEMANTIC_NEU, SEMANTIC_NEU_SOFT, SEMANTIC_NEU_BORDER),
}

_PRIORITY_STYLES = {
    "HIGH": (SEMANTIC_NEG, SEMANTIC_NEG_SOFT, SEMANTIC_NEG_BORDER),
    "MEDIUM": (SEMANTIC_NEU, SEMANTIC_NEU_SOFT, SEMANTIC_NEU_BORDER),
    "LOW": (SEMANTIC_POS, SEMANTIC_POS_SOFT, SEMANTIC_POS_BORDER),
}


def sentiment_style(sentiment: str):
    """Return (text_color, bg_soft, border_color) for a sentiment label."""
    return _SENTIMENT_STYLES.get(
        str(sentiment).upper(), (ACCENT_DATA, ACCENT_DATA_SOFT, ACCENT_DATA_BORDER)
    )


def priority_style(priority: str):
    """Return (text_color, bg_soft, border_color) for an action priority level."""
    return _PRIORITY_STYLES.get(
        str(priority).upper(), (ACCENT_DATA, ACCENT_DATA_SOFT, ACCENT_DATA_BORDER)
    )
