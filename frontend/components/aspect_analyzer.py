"""
aspect_analyzer.py
──────────────────
Transparent, explainable rule-based aspect and pain-point intelligence engine.
Maps text tokens into key customer experience dimensions and derives actionable recommendations.
"""

import re
from typing import Dict, Any, List

ASPECT_KEYWORDS = {
    "Product Quality": [
        "quality", "defect", "defective", "broke", "broken", "durability", "durable",
        "material", "cheaply", "smell", "scent", "fragrance", "odor", "stinks", "rancid",
        "texture", "formula", "scratchy", "rough", "rougher", "coarse", "abrasive",
        "stiff", "drying", "flimsy", "ripped", "torn", "frayed", "thin", "thinner",
        "allergic", "rash", "irritation", "irritating", "burn", "burning", "reaction",
        "redness", "itching", "itchy", "scam", "fake", "counterfeit", "synthetic",
        "misleading", "not as described", "wrong color", "wrong shade",
        "effective", "hydrate", "hydrated", "hydrating", "hydration", "smooth",
        "soft", "shine", "moisture", "works well", "results"
    ],
    "Delivery": [
        "deliver", "delivered", "deliveries", "delivery", "shipping", "shipped",
        "arrived", "late", "delay", "delayed", "delays", "carrier", "transit",
        "received", "days", "weeks", "lost", "missing package"
    ],
    "Packaging": [
        "packaging", "bottle", "bottles", "pump", "pumps", "cap", "caps", "seal",
        "seals", "unsealed", "leak", "leaks", "leaked", "leaking", "spill",
        "spilled", "spray", "jar", "container", "crushed", "broken bottle",
        "dispenser"
    ],
    "Customer Service": [
        "customer service", "support", "refund", "return", "returned", "seller",
        "contact", "response", "reply", "replace", "replacement", "warranty", "policy"
    ],
    "Price & Value": [
        "price", "expensive", "overpriced", "cost", "cheap", "worth", "money",
        "value", "dollar", "affordable", "deal", "waste of money", "rip off", "bargain"
    ],
    "Usability & Application": [
        "easy to use", "hard to use", "difficult", "hard to apply", "difficult to apply",
        "application", "apply", "instructions", "heavy", "too heavy", "absorb",
        "absorbed", "absorbs", "absorption", "messy", "clean", "greasy", "sticky",
        "clumpy", "hard to open"
    ],
    "Performance": [
        "perform", "performed", "performing", "performs", "performance",
        "long lasting", "lasted", "hold", "coverage", "fade", "faded", "fades",
        "lifespan", "wore off", "flaked"
    ],
}

ISSUE_RULES = [
    # Safety & authenticity issues first so severe skin reactions/counterfeits are never masked
    {
        "aspect": "Product Quality",
        "issue": "Adverse Skin Reaction",
        "polarity": "negative",
        "keywords": ["rash", "allergic", "reaction", "burn", "burning", "breakout", "itchy", "itching", "irritation", "irritating", "redness"],
    },
    {
        "aspect": "Product Quality",
        "issue": "Counterfeit / Tampered Goods",
        "polarity": "negative",
        "keywords": ["scam", "fake", "counterfeit", "tampered", "already opened", "used item"],
    },
    # Packaging issues
    {
        "aspect": "Packaging",
        "issue": "Defective Pump / Dispenser",
        "polarity": "negative",
        "keywords": ["pump broke", "broken pump", "pump doesn't work", "cannot spray", "clogged pump", "dispenser"],
    },
    {
        "aspect": "Packaging",
        "issue": "Leaking / Broken Seal",
        "polarity": "negative",
        "keywords": ["leaked", "leaking", "spilled", "seal broken", "broken seal", "unsealed", "open cap"],
    },
    # Beauty texture, odor, durability & accuracy failure modes
    {
        "aspect": "Product Quality",
        "issue": "Unpleasant / Chemical Odor",
        "polarity": "negative",
        "keywords": [
            "funky smell", "weird smell", "chemical smell", "awful smell", "terrible smell",
            "bad smell", "smells terrible", "smells awful", "smells bad", "strong scent",
            "overpowering scent", "stinks", "rancid", "bad odor", "weird odor",
        ],
    },
    {
        "aspect": "Product Quality",
        "issue": "Harsh / Rough Texture",
        "polarity": "negative",
        "keywords": [
            "scratchy", "rough", "rougher", "coarse", "abrasive", "stiff",
            "dried out", "too dry", "stinging",
        ],
    },
    {
        "aspect": "Product Quality",
        "issue": "Weak Durability / Fragile",
        "polarity": "negative",
        "keywords": [
            "falls apart", "fell apart", "ripped", "torn", "frayed", "unraveling",
            "flimsy", "cheaply made", "brittle", "crumbled", "too thin", "thinner",
        ],
    },
    {
        "aspect": "Product Quality",
        "issue": "Not as Described / Mismatch",
        "polarity": "negative",
        "keywords": [
            "not as described", "nothing like", "misleading", "false advertising",
            "wrong color", "wrong shade", "too dark", "too orange", "looks fake",
        ],
    },
    # Delivery issues
    {
        "aspect": "Delivery",
        "issue": "Shipping Delay",
        "polarity": "negative",
        "keywords": ["late", "delay", "delayed", "took weeks", "two weeks late", "never arrived", "slow shipping"],
    },
    {
        "aspect": "Delivery",
        "issue": "Damaged in Transit",
        "polarity": "negative",
        "keywords": ["damaged package", "crushed box", "battered", "transit damage"],
    },
    # Service issues
    {
        "aspect": "Customer Service",
        "issue": "Unresponsive Support",
        "polarity": "negative",
        "keywords": ["no response", "never replied", "ignored", "bad service", "rude"],
    },
    {
        "aspect": "Customer Service",
        "issue": "Return / Refund Friction",
        "polarity": "negative",
        "keywords": ["refused refund", "cannot return", "return hassle", "no refund"],
    },
    # Usability & Performance negative issues
    {
        "aspect": "Usability & Application",
        "issue": "Application & Texture Friction",
        "polarity": "negative",
        "keywords": ["hard to use", "difficult to apply", "hard to apply", "too heavy", "messy", "greasy", "sticky", "clumpy", "won't absorb", "doesn't absorb", "does not absorb", "hard to open"],
    },
    {
        "aspect": "Performance",
        "issue": "Low Efficacy / Longevity",
        "polarity": "negative",
        "keywords": ["didn't last", "did not last", "doesn't last", "fades fast", "faded quickly", "fades quickly", "no difference", "stopped working", "doesn't hold", "short lifespan", "flaked", "wore off"],
    },
    # Price issues
    {
        "aspect": "Price & Value",
        "issue": "Overpriced / Low Value",
        "polarity": "negative",
        "keywords": ["overpriced", "not worth the money", "not worth it", "too expensive", "waste of money", "rip off"],
    },
    # General Quality negative & positive rules
    {
        "aspect": "Product Quality",
        "issue": "Poor Formula Quality",
        "polarity": "negative",
        "keywords": ["poor quality", "useless", "terrible", "did not work", "didn't work", "awful smell", "expired", "bad quality"],
    },
    {
        "aspect": "Product Quality",
        "issue": "High Quality & Efficacy",
        "polarity": "positive",
        "keywords": ["great quality", "fantastic", "amazing results", "soft skin", "love the smell", "works wonders", "very soothing"],
    },
    {
        "aspect": "Price & Value",
        "issue": "Great Value for Money",
        "polarity": "positive",
        "keywords": ["great price", "great value", "worth every penny", "affordable", "bargain"],
    },
]

_NEGATED_STARTERS = ("no ", "not ", "never ", "without ", "cannot ", "won't ", "doesn't ", "didn't ", "does not ", "did not ")
_NEGATION_RE = re.compile(
    r"(?:^|[.!?;,]\s*|[^a-z])(?:no|not|never|without|zero|neither|nor|hardly|wasn't|isn't|didn't|doesn't|don't|couldn't)\s+(?:\w+\s+){0,2}$"
)
_CRITICAL_DEFECT_TERMS = [
    "rash", "allergic", "burn", "burning", "broken", "danger", "terrible",
    "leaked", "leaking", "spilled", "unsealed", "expired", "fraud", "scam",
    "counterfeit", "never arrived", "redness", "itching",
]


def _compile_kw_pattern(kw: str) -> re.Pattern:
    """Compile word-boundary regex for keyword/phrase to eliminate partial substring hits."""
    escaped = re.escape(kw).replace(r"\ ", r"\s+")
    return re.compile(rf"\b{escaped}\b")


_ASPECT_PATTERNS: Dict[str, List[tuple[str, re.Pattern]]] = {
    aspect: [(kw, _compile_kw_pattern(kw)) for kw in kws]
    for aspect, kws in ASPECT_KEYWORDS.items()
}

_RULE_PATTERNS: List[Dict[str, Any]] = [
    {
        **rule,
        "patterns": [(kw, _compile_kw_pattern(kw)) for kw in rule["keywords"]],
    }
    for rule in ISSUE_RULES
]

_CRITICAL_PATTERNS: List[tuple[str, re.Pattern]] = [
    (term, _compile_kw_pattern(term)) for term in _CRITICAL_DEFECT_TERMS
]


def _matches_pattern(text_lower: str, kw: str, pat: re.Pattern, check_negation: bool = False) -> bool:
    """Match pattern on word boundaries, skipping negated clauses when requested."""
    skip_neg_guard = kw.startswith(_NEGATED_STARTERS)
    for match in pat.finditer(text_lower):
        if check_negation and not skip_neg_guard:
            prefix = text_lower[max(0, match.start() - 28):match.start()]
            if _NEGATION_RE.search(prefix):
                continue
        return True
    return False


def _negative_action_for_aspect(primary_aspect: str, detected_issue: str, has_allergen_signal: bool) -> str:
    """Return domain-specific operational remediation tailored to each negative aspect."""
    if primary_aspect == "Delivery":
        return "Audit carrier logistics & fulfillment time to reduce transit delays."
    if primary_aspect == "Packaging":
        return "Inspect bottle cap sealing integrity and pump mechanism quality."
    if primary_aspect == "Customer Service":
        return "Streamline customer support response protocol and return processing."
    if primary_aspect == "Price & Value":
        return "Review pricing tier positioning and emphasize cost-benefit value propositions."
    if primary_aspect == "Usability & Application":
        return "Refine application instructions, dispenser flow, and texture absorption balance."
    if primary_aspect == "Performance":
        return "Audit formula longevity claims and benchmark active concentration performance."
    if "Reaction" in detected_issue or has_allergen_signal:
        return "Escalate to QA team to audit batch formulation and allergen warnings."
    if "Counterfeit" in detected_issue:
        return "Verify marketplace seller authorization and lot-level seal authenticity."
    if "Odor" in detected_issue:
        return "Audit fragrance stability, preservative batch freshness, and storage temperature."
    if "Texture" in detected_issue:
        return "Review material softness, exfoliant grit size, and skin-feel specifications."
    if "Durability" in detected_issue:
        return "Reinforce stitching/construction tolerances and inspect supplier material grade."
    if "Described" in detected_issue:
        return "Update product PDP imagery, shade swatches, and dimensional specifications."
    return "Review recurring product quality complaints and conduct batch inspection."


_GENERIC_STOPWORDS = {
    "product", "products", "item", "items", "amazon", "bought", "buy", "purchase", "purchased",
    "just", "really", "like", "used", "using", "use", "ordered", "got", "one", "two", "good",
    "great", "love", "time", "don", "didn", "doesn", "won", "would", "could", "also", "even",
    "much", "way", "make", "made", "definitely", "thing", "things", "years", "months",
    "did", "work", "worked", "works", "working", "received", "arrived", "come", "came",
    "said", "says", "looking", "tried",
}


def extract_top_negative_phrases(texts: List[str], top_k: int = 5) -> List[str]:
    """
    Extract data-driven recurring complaint terms/bigrams from a collection of negative reviews
    using lightweight local n-gram counts weighted against filler tokens.
    """
    clean_docs = [re.sub(r"<[^>]+>", " ", str(t)).lower() for t in texts if str(t).strip()]
    if not clean_docs:
        return []

    try:
        from sklearn.feature_extraction.text import CountVectorizer

        min_df = 2 if len(clean_docs) >= 6 else 1
        vec = CountVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            min_df=min_df,
            token_pattern=r"(?u)\b[a-z]{3,}\b",
            max_features=300,
        )
        mat = vec.fit_transform(clean_docs)
        freqs = mat.sum(axis=0).A1
        vocab = vec.get_feature_names_out()

        scored = []
        for term, cnt in zip(vocab, freqs):
            parts = term.split()
            if all(p in _GENERIC_STOPWORDS for p in parts):
                continue
            if len(parts) == 2 and (parts[0] in _GENERIC_STOPWORDS and parts[1] in _GENERIC_STOPWORDS):
                continue
            # Prefer informative bigrams slightly over isolated unigrams
            weight = float(cnt) * (1.35 if len(parts) == 2 else 1.0)
            scored.append((term, int(cnt), weight))

        scored.sort(key=lambda x: x[2], reverse=True)
        selected = []
        for term, _, _ in scored:
            if any(term in existing or existing in term for existing in selected):
                continue
            selected.append(term)
            if len(selected) >= top_k:
                break
        return selected
    except Exception:
        return []


def extract_aspects_and_issues(text: str, sentiment: str = "neutral", rating: float = 3.0) -> Dict[str, Any]:
    """
    Analyzes review text to detect:
    - Primary and secondary aspects
    - Specific pain-point issue type
    - Priority (HIGH, MEDIUM, LOW)
    - Actionable business recommendation
    """
    text_lower = str(text).lower()

    # 1. Detect aspects by word-boundary keyword match
    detected_aspects = []
    for aspect, pats in _ASPECT_PATTERNS.items():
        if any(_matches_pattern(text_lower, kw, pat, check_negation=False) for kw, pat in pats):
            detected_aspects.append(aspect)

    primary_aspect = detected_aspects[0] if detected_aspects else "Product Quality"

    # 2. Detect specific root-cause issue (checking negative negation clauses cleanly)
    detected_issue = "General Feedback"
    detected_issue_polarity = "neutral"
    for rule in _RULE_PATTERNS:
        use_neg_guard = rule.get("polarity") == "negative"
        if any(_matches_pattern(text_lower, kw, pat, check_negation=use_neg_guard) for kw, pat in rule["patterns"]):
            detected_issue = rule["issue"]
            detected_issue_polarity = rule.get("polarity", "neutral")
            primary_aspect = rule["aspect"]
            if primary_aspect not in detected_aspects:
                detected_aspects.insert(0, primary_aspect)
            break

    # 3. Determine Polarity & Independent Defect/Safety Escalation
    try:
        num_rating = float(rating) if rating is not None else 3.0
    except (TypeError, ValueError):
        num_rating = 3.0

    sent_norm = str(sentiment or "neutral").lower()
    is_negative = sent_norm == "negative" or num_rating <= 2.0
    is_positive = sent_norm == "positive" or num_rating >= 4.0

    has_negative_issue = detected_issue_polarity == "negative"
    has_critical_term = any(
        _matches_pattern(text_lower, kw, pat, check_negation=True)
        for kw, pat in _CRITICAL_PATTERNS
    )
    has_allergen_signal = any(
        _matches_pattern(text_lower, kw, pat, check_negation=True)
        for kw, pat in _CRITICAL_PATTERNS
        if kw in ("rash", "allergic", "burn", "burning", "redness", "itching")
    )

    needs_remediation = is_negative or has_negative_issue or has_critical_term

    if has_critical_term or (is_negative and ("Reaction" in detected_issue or "Leak" in detected_issue or "Defective" in detected_issue)):
        priority = "HIGH"
    elif needs_remediation:
        priority = "MEDIUM"
    else:
        priority = "LOW"

    # 4. Actionable Business Recommendations
    if needs_remediation:
        action = _negative_action_for_aspect(primary_aspect, detected_issue, has_allergen_signal)
    elif is_positive:
        if primary_aspect == "Product Quality":
            action = "Leverage high customer praise in brand testimonials and ad creatives."
        elif primary_aspect == "Price & Value":
            action = "Promote high-value bundles and customer loyalty rewards."
        elif primary_aspect == "Usability & Application":
            action = "Highlight smooth application & fast absorption in product PDP copy."
        elif primary_aspect == "Performance":
            action = "Feature verified wear-time & efficacy results in category messaging."
        else:
            action = "Maintain consistent quality standards and inventory fulfillment."
    else:
        action = "Monitor feedback trends for emerging customer sentiment shifts."

    return {
        "primary_aspect": primary_aspect,
        "all_aspects": detected_aspects if detected_aspects else ["General"],
        "issue": detected_issue,
        "priority": priority,
        "suggested_action": action,
    }
