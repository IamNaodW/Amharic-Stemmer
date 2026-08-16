"""
tokenize.py
-----------
Minimal tokenizer for Amharic input text. Splits on whitespace and strips
both Ethiopic punctuation (፡ ። ፣ ፤ ፥ ፦ ፧ ፨) and common Latin punctuation
from token edges, so the stemmer receives clean word forms whether the
input is a single word or a full sentence copy-pasted from real text.
"""

import re

_ETHIOPIC_PUNCT = "፡።፣፤፥፦፧፨"
_LATIN_PUNCT = ".,!?;:\"'()[]{}"
_STRIP_CHARS = _ETHIOPIC_PUNCT + _LATIN_PUNCT

_TOKEN_SPLIT_RE = re.compile(r"\s+")


def tokenize(text: str) -> list[str]:
    """Split arbitrary Amharic text into cleaned word tokens."""
    raw_tokens = _TOKEN_SPLIT_RE.split(text.strip())
    tokens = []
    for tok in raw_tokens:
        cleaned = tok.strip(_STRIP_CHARS)
        if cleaned:
            tokens.append(cleaned)
    return tokens
