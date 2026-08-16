"""
normalize.py
------------
Amharic (Ge'ez/Fidel) character normalization.

Amharic script has several consonant series that are historically distinct
but phonetically merged in modern Amharic pronunciation. Amharic text in the
wild is inconsistently spelled across these variants (e.g. someone might
write "ሰላም" or, less commonly in modern text, mix in "ሠ" forms). If you don't
fold these together BEFORE running affix-stripping rules, identical words
will fail to match each other and your rules will silently miss cases.

Each row below is a full "order" series (7 characters per consonant, one per
vowel: ä, u, i, a, e, ə/none, o), in Unicode Ethiopic block order.

Merges applied here (standard in Amharic NLP preprocessing):
    ሐ-series (H) and ኀ-series (x) -> ሀ-series (h)
    ሠ-series (ś)                   -> ሰ-series (s)
    ዐ-series (ayn)                 -> አ-series (glottal stop)
    ፀ-series                       -> ጸ-series

NOTE: this is a starting point. Amharic orthography also has other known
sources of variation (e.g. ቨ vs ቬ style loan-sound spellings, numeral forms,
punctuation like ፡ ። vs latin punctuation). Extend NORMALIZATION_MAP as you
encounter more cases in your corpus.
"""

_MERGE_GROUPS = [
    # (variant series...) -> canonical series
    (
        ["ሐ", "ሑ", "ሒ", "ሓ", "ሔ", "ሕ", "ሖ"],  # H-series
        ["ሀ", "ሁ", "ሂ", "ሃ", "ሄ", "ህ", "ሆ"],  # -> h-series
    ),
    (
        ["ኀ", "ኁ", "ኂ", "ኃ", "ኄ", "ኅ", "ኆ"],  # x-series
        ["ሀ", "ሁ", "ሂ", "ሃ", "ሄ", "ህ", "ሆ"],  # -> h-series
    ),
    (
        ["ሠ", "ሡ", "ሢ", "ሣ", "ሤ", "ሥ", "ሦ"],  # ś-series
        ["ሰ", "ሱ", "ሲ", "ሳ", "ሴ", "ስ", "ሶ"],  # -> s-series
    ),
    (
        ["ዐ", "ዑ", "ዒ", "ዓ", "ዔ", "ዕ", "ዖ"],  # ayn-series
        ["አ", "ኡ", "ኢ", "ኣ", "ኤ", "እ", "ኦ"],  # -> glottal-series
    ),
    (
        ["ፀ", "ፁ", "ፂ", "ፃ", "ፄ", "ፅ", "ፆ"],  # ts'a variant
        ["ጸ", "ጹ", "ጺ", "ጻ", "ጼ", "ጽ", "ጾ"],  # -> canonical ts'a
    ),
]

NORMALIZATION_MAP = {}
for variants, canonical in _MERGE_GROUPS:
    for v_char, c_char in zip(variants, canonical):
        NORMALIZATION_MAP[v_char] = c_char


def normalize(word: str) -> str:
    """Fold known homophone character variants to a canonical form."""
    return "".join(NORMALIZATION_MAP.get(ch, ch) for ch in word)
