import re
import string
from typing import List

import nltk

# Download required NLTK data silently
nltk.download("punkt", quiet=True)
nltk.download("stopwords", quiet=True)
nltk.download("punkt_tab", quiet=True)

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

STOP_WORDS = set(stopwords.words("english"))

# Extra domain stop-words we don't want polluting skill matching
EXTRA_STOP = {
    "experience", "work", "working", "worked", "years", "year",
    "etc", "using", "used", "use", "ability", "skills", "skill",
    "knowledge", "understanding", "strong", "good", "excellent",
    "proficient", "familiar", "team", "environment", "development",
    "including", "related", "also", "well", "must", "will", "can",
    "need", "required", "preferred", "plus", "bonus",
}

ALL_STOP_WORDS = STOP_WORDS | EXTRA_STOP


def clean_text(text: str) -> str:
    """
    Basic text cleaning:
    - Normalise whitespace
    - Remove URLs
    - Remove excessive special characters (keep alphanumerics + common separators)
    """
    if not text:
        return ""
    # Collapse unicode whitespace
    text = re.sub(r"\s+", " ", text)
    # Remove URLs
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    # Remove non-printable chars
    text = re.sub(r"[^\x20-\x7E]", " ", text)
    return text.strip()


def remove_stopwords(tokens: List[str]) -> List[str]:
    """Remove stop-words from a token list."""
    return [t for t in tokens if t.lower() not in ALL_STOP_WORDS]


def tokenize(text: str) -> List[str]:
    """Tokenize text into lower-case word tokens, stripping punctuation."""
    try:
        tokens = word_tokenize(text.lower())
    except Exception:
        tokens = text.lower().split()
    # Keep only alphabetic / alphanumeric tokens (allow things like 'c++', 'vue.js')
    tokens = [t for t in tokens if re.match(r"[a-z][a-z0-9+#.]*", t)]
    return tokens


def preprocess(text: str, remove_stops: bool = True) -> List[str]:
    """Full pipeline: clean → tokenize → (optionally) remove stop-words."""
    text = clean_text(text)
    tokens = tokenize(text)
    if remove_stops:
        tokens = remove_stopwords(tokens)
    return tokens


def normalize_whitespace(text: str) -> str:
    """Collapse all whitespace runs to single spaces and strip edges."""
    return re.sub(r"\s+", " ", text).strip()


def extract_sentences(text: str) -> List[str]:
    """Split text into sentences."""
    try:
        from nltk.tokenize import sent_tokenize
        return sent_tokenize(text)
    except Exception:
        # Fallback: split on common sentence endings
        return re.split(r"(?<=[.!?])\s+", text)
