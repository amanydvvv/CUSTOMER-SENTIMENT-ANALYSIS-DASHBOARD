import pandas as pd
import re
import nltk
from nltk.corpus import stopwords

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

_RE_HTML = re.compile(r'<[^>]+>')
_RE_URL = re.compile(r'http\S+|www\S+|https\S+', flags=re.MULTILINE)
_RE_NON_ALPHA = re.compile(r'[^a-z\s]')
_RE_SPACES = re.compile(r'\s+')

_NEGATION_MAP = {
    "don't": "do not", "doesn't": "does not", "didn't": "did not",
    "can't": "cannot", "couldn't": "could not", "won't": "will not",
    "wouldn't": "would not", "aren't": "are not", "isn't": "is not",
    "wasn't": "was not", "weren't": "were not", "hasn't": "has not",
    "haven't": "have not", "hadn't": "had not", "shouldn't": "should not",
    "mightn't": "might not", "mustn't": "must not",
}
_NEGATION_RE = re.compile("|".join(re.escape(k) for k in _NEGATION_MAP))

_RETENTION_WORDS = frozenset({
    'no', 'not', 'nor', 'against', 'but',
    'do', 'does', 'did', 'is', 'are', 'was', 'were',
    'has', 'have', 'had', 'should', 'could', 'would',
    'might', 'must', 'can', 'will',
})
_CUSTOM_STOP_WORDS = frozenset(stopwords.words('english')) - _RETENTION_WORDS


def clean_text(text):
    """
    Stateless text cleaner. Safe to apply before or after splitting.
    Expands common negation contractions before stripping punctuation
    so that 'don't' -> 'do not' is preserved as a meaningful signal.
    """
    if pd.isna(text):
        return ""
    text = str(text).lower()
    text = _RE_HTML.sub(' ', text)
    text = _RE_URL.sub(' ', text)
    if "'" in text:
        text = _NEGATION_RE.sub(lambda m: _NEGATION_MAP[m.group(0)], text)
    text = _RE_NON_ALPHA.sub(' ', text)
    text = _RE_SPACES.sub(' ', text).strip()

    filtered = [w for w in text.split() if w not in _CUSTOM_STOP_WORDS]
    return " ".join(filtered)


def preprocess_df(df):
    """
    Accepts a DataFrame with at minimum columns: text (raw combined text),
    sentiment (label). Optionally accepts any of the standardized schema
    columns (review_id, title, rating, product, category, price, date,
    helpful_votes, source) which are preserved but not used for modelling.

    Key guarantee: deduplication is performed on clean_text BEFORE this
    function returns, so callers can safely split immediately after.
    """
    # Build combined raw text if separate Review/Summary columns exist
    # (legacy path — kept for backward compatibility)
    if 'Review' in df.columns and 'Summary' in df.columns:
        df = df.copy()
        df['Review'] = df['Review'].fillna("")
        df['Summary'] = df['Summary'].fillna("")
        if 'text' not in df.columns:
            df['text'] = df['Review'] + " " + df['Summary']

    # Drop rows with empty raw text
    if 'text' in df.columns:
        df = df[df['text'].str.strip() != ""]

    # Drop rows with missing sentiment label
    if 'Sentiment' in df.columns and 'sentiment' not in df.columns:
        df = df.rename(columns={'Sentiment': 'sentiment'})
    if 'sentiment' in df.columns:
        df = df.dropna(subset=['sentiment'])

    # Apply text cleaning
    df = df.copy()
    df['clean_text'] = df['text'].apply(clean_text)
    df = df[df['clean_text'].str.strip() != ""]

    # ── CRITICAL FIX ──────────────────────────────────────────────────────────
    # Deduplicate on clean_text BEFORE any split.
    # The old pipeline used drop_duplicates() on full rows, which left
    # thousands of near-identical clean_text strings crossing train/test.
    df = df.drop_duplicates(subset=['clean_text'])
    # ─────────────────────────────────────────────────────────────────────────

    df = df.reset_index(drop=True)
    return df
