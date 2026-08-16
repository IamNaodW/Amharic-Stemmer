"""
tokenize.py
-----------

Simple tokenizer for Amharic text.
"""

import re


_ETHIOPIC_PUNCT = "፡።፣፤፥፦፧፨"

_LATIN_PUNCT = ".,!?;:\"'()[]{}"

_STRIP_CHARS = _ETHIOPIC_PUNCT + _LATIN_PUNCT

_TOKEN_SPLIT_RE = re.compile(r"\s+")


def tokenize(text: str) -> list[str]:
    """
    Split text into word tokens and remove punctuation
    surrounding each token.
    """

    text = text.strip()

    if not text:
        return []

    raw_tokens = _TOKEN_SPLIT_RE.split(text)

    tokens = []

    for token in raw_tokens:

        cleaned = token.strip(_STRIP_CHARS)

        if cleaned:
            tokens.append(cleaned)

    return tokens