"""
theme.py
────────
Centralized Warm Stone Linen & Editorial Espresso design tokens for Sentiment Core — Beauty NLP Analytics.
All foreground/background pairs are verified for WCAG 2.2 AA (>= 4.56:1 contrast across white sheets,
warm-stone rails, and soft inset fills).
"""

# ── 1. Warm Stone Linen & Paper White Surfaces ────────────────────────────────
BG_SHELL = "#F6F4F0"        # Outer window canvas & warm cream telemetry rails
BG_SIDEBAR = "#F6F4F0"      # Seamless warm-stone navigation rail
BG_APP = "#FFFFFF"          # Elevated inset crisp paper workspace sheet
BG_CARD = "#FFFFFF"         # Chart containers & unified editorial feed sheets
BG_SOFT_FILL = "#F6F4F0"    # Borderless warm recessed data tile
BG_INSET = "#EDE9E2"        # Segmented control track / progress track
BG_ACTIVE_NAV = "#EAE5DC"   # Flat warm sand active navigation pill
BG_HOVER = "#E7E2D9"        # Tactile fine-pointer hover wash

BORDER_SUBTLE = "#EAE6E0"
BORDER_STRONG = "#D6D0C6"
BORDER_INPUT = "#928B80"    # WCAG 2.2 SC 1.4.11 UI control boundary (>= 3.07:1 on card/soft fill)
DIVIDER_FEED = "#EFECE7"
GRID_LINE = "rgba(25, 24, 23, 0.06)"
DIVIDER_HAIRLINE = "rgba(25, 24, 23, 0.08)"
CARD_SHADOW = "none"
ELEVATED_PILL_SHADOW = "0 1px 2px rgba(25, 24, 23, 0.06)"

# ── 2. Espresso Charcoal Typography (WCAG 2.2 AA verified) ───────────────────
TEXT_PRIMARY = "#191817"    # Deep editorial espresso ink (17.73:1 on card)
TEXT_SECONDARY = "#3F3C37"  # Warm charcoal body copy (10.98:1 on card)
TEXT_MUTED = "#545049"      # Scannable labels, chart ticks, serif units (8.01:1 on card)
TEXT_CAPTION = "#5E5950"    # Timestamps, ASIN IDs, inset labels (6.95:1 on card, 5.75:1 on inset)

# ── 3. Interactive & Editorial Accents ───────────────────────────────────────
ACCENT_PRIMARY = "#191817"
ACCENT_PRIMARY_HOVER = "#2E2B28"
ACCENT_KEYCAP = "#F5B04C"         # Tactile amber keycap highlight (#191817 ink = 9.45:1)
ACCENT_KEYCAP_BORDER = "#191817"
ACCENT_DATA = "#5B44B8"           # Muted editorial plum for progress / subtle metadata
ACCENT_DATA_SOFT = "#F3F0FB"
ACCENT_DATA_BORDER = "#D9D0F4"
ACCENT_PROGRESS = "#5B44B8"

# ── 4. Harmonized Earthy Semantic Palette (WCAG 2.2 AA >= 5.0:1) ─────────────
SEMANTIC_POS = "#1E6B50"          # Botanical forest sage
SEMANTIC_POS_SOFT = "#EDF6F2"
SEMANTIC_POS_BORDER = "#B7DEC9"

SEMANTIC_NEG = "#B23333"          # Muted terracotta crimson
SEMANTIC_NEG_SOFT = "#FCF0F0"
SEMANTIC_NEG_BORDER = "#F2C2C2"

SEMANTIC_NEU = "#94510C"          # Warm honey ochre
SEMANTIC_NEU_SOFT = "#FDF6E7"
SEMANTIC_NEU_BORDER = "#F3D99E"

SEMANTIC_TOP_TIER = "#14533E"     # Deep botanical pine
SEMANTIC_TOP_TIER_SOFT = "#E7F3EE"
SEMANTIC_TOP_TIER_BORDER = "#A3D6C1"

# ── 5. Harmonized Light-Mode Chart Palettes ──────────────────────────────────
PLOTLY_COLORWAY = [
    ACCENT_PRIMARY,
    SEMANTIC_POS,
    SEMANTIC_NEU,
    SEMANTIC_NEG,
    "#6E675E",
    ACCENT_DATA,
    "#B8B0A4",
]

STAR_COLORS = {
    "5 ★": SEMANTIC_POS,
    "4 ★": "#45886F",
    "3 ★": SEMANTIC_NEU,
    "2 ★": "#C45D47",
    "1 ★": SEMANTIC_NEG,
}

# Warm Espresso-to-Sandstone tonal ramp highlighting dominant aspect without clashing
ASPECT_DONUT_PALETTE = [
    "#191817",
    "#3F3A34",
    "#665F56",
    "#8B8378",
    "#ADA59A",
    "#CCC6BC",
    "#E3DFD7",
    "#F2EFE9",
]

NEGATIVE_SEVERITY_SCALE = [
    "#B23333",
    "#BE4A44",
    "#C6635A",
    "#A8746D",
    "#8B7D78",
    "#756F68",
    "#635E56",
]

BENCHMARK_METRIC_COLORS = [
    "#9E978D",      # Accuracy (baseline reference)
    SEMANTIC_POS,   # Macro Recall (decisive metric)
    ACCENT_PRIMARY, # Macro Precision
    SEMANTIC_NEU,   # Macro F1
    "#D6D0C6",      # Weighted F1
]

# Warm paper-to-botanical-sage scale preserving >9:1 ink readability inside matrices
CONFUSION_COLORSCALE = [
    [0.0, "#F6F4F0"],
    [0.5, "#C8E6D8"],
    [1.0, "#5BB591"],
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
