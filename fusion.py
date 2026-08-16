"""
fusion.py
---------

General Amharic consonant-vowel fusion restoration.

WHY A GENERAL RULE INSTEAD OF HARDCODED CHARACTERS:

Ge'ez encodes each consonant in 7 (or 8) vowel "orders" as separate
characters in one row, e.g. the ት-row:
    ተ(0,ä) ቱ(1,u) ቲ(2,i) ታ(3,a) ቴ(4,e) ት(5,bare) ቶ(6,o) ቷ(7,twa)

When a stem ends in the bare (order-5) form of ANY consonant and a
vowel-initial suffix attaches, the same fusion process happens — but
which literal characters are involved depends on which consonant row the
stem happens to end in:

    አያት (grandparent, ends in bare ት)     + -አችን -> ታ/ት fusion
    አያቶች (grandparents, ends in bare ች)  + -አችን -> ቻ/ች fusion, giving አያቶቻችን

Hardcoding "if word ends in ታ, restore to ት" only covers the ት-row. It
silently does nothing for every other consonant row, which is exactly
what caused አያቶቻችን to under-stem to አያቶቻ instead of አያት — the same a-order
fusion happened, just on a different row, and a single-character check
can't generalize to that.

The fix: compute (row, order) for any character via Unicode arithmetic —
the Ethiopic block assigns each consonant row 8 consecutive code points
starting at U+1200 — and restore to the SAME row's bare form, regardless
of which consonant it is.
"""

_BASE = 0x1200
_BLOCK_END = 0x137F
_ROW_WIDTH = 8

# 0-indexed order positions within a row:
ORDER_1ST = 0   # ä
ORDER_2ND = 1   # u
ORDER_3RD = 2   # i
ORDER_4TH = 3   # a
ORDER_5TH = 4   # e
ORDER_BARE = 5  # ə / vowel-less — the "citation form" most stems end in
ORDER_7TH = 6   # o
ORDER_LABIAL = 7  # wa (not present for every row)

# Suffixes whose underlying form starts with the vowel "a" (historically
# -አ...) and therefore fuse a preceding bare-consonant stem-final letter
# into that consonant's order-4 ("a") form, e.g. ት -> ታ, ች -> ቻ.
A_INITIAL_FUSION_SUFFIXES = {"ችን", "አችን", "ችሁ", "ችኋችሁ", "ቸው"}

# Order positions that can plausibly result from a FULLY absorbed fusion
# (no residual suffix character left at all). Split into two tiers:
#
# SAFE_IMPLICIT_FUSION_ORDERS (on by default, no lexicon needed): word-final
# LABIALIZED (order-7, e.g. ቷ/ቿ) characters. These are rare as genuine
# native word-final segments — labialized consonants mostly occur
# word-medially in Amharic (ኳስ, ጓደኛ) — so a word-final one is a strong,
# fairly unambiguous signal that -ዋ ("her"/"the", fem.) fused in with no
# residue, e.g. ቤቷ -> ቤት, አሸንጉሊቶቿ -> ...ች (which then needs a further
# plural-defusion pass, see stemmer.py).
#
# RISKY_IMPLICIT_FUSION_ORDERS (opt-in, lexicon or aggressive_fusion only):
# word-final order-2 ("u") characters. These ARE common as genuine native
# word-final vowels unrelated to any suffix, so guessing without
# confirmation causes real false positives (this is the ቤቱ case).
SAFE_IMPLICIT_FUSION_ORDERS = {ORDER_LABIAL}
RISKY_IMPLICIT_FUSION_ORDERS = {ORDER_2ND}


def char_row_order(ch: str):
    """Return (row, order) for a Ge'ez character, or None if out of range."""
    cp = ord(ch)
    if not (_BASE <= cp <= _BLOCK_END):
        return None
    offset = cp - _BASE
    return divmod(offset, _ROW_WIDTH)


def bare_form(ch: str) -> str:
    """Return the order-5 (bare consonant) character in ch's row."""
    row_order = char_row_order(ch)
    if row_order is None:
        return ch
    row, _ = row_order
    return chr(_BASE + row * _ROW_WIDTH + ORDER_BARE)


def restore_after_suffix(word: str, suffix: str) -> str:
    """
    Reverse consonant-vowel fusion exposed by stripping `suffix` from the
    end of a word, generalized across every Ge'ez consonant row.
    """
    if not word:
        return word

    # --- a-initial suffixes: stem-final bare consonant -> order-4 ("a") ---
    if suffix in A_INITIAL_FUSION_SUFFIXES:
        row_order = char_row_order(word[-1])
        if row_order is not None and row_order[1] == ORDER_4TH:
            return word[:-1] + bare_form(word[-1])

    return word


def try_plural_defusion(word: str, min_stem_length: int = 2):
    """
    Dedicated detector for the fused plural pattern: stem-final bare
    consonant + -ኦች/-ዎች (plural) fuses to [order-7 "o" char] + ች, with NO
    separate character for the plural's own vowel — e.g.:

        አያት (grandparent) + plural -> አያቶች   (ት -> ቶ, ች left visible)
        ልጅ  (child)        + plural -> ልጆች    (ጅ -> ጆ, ች left visible)

    This only fires on the specific two-character signature
    [any order-7 char][ች] — not on ordinary words/verbs that happen to end
    in ች on their own (extremely common, e.g. 3rd-person-feminine verb
    conjugation), which is why this is a dedicated pattern check rather
    than adding a bare "ች" to the generic suffix list.

    Returns the defused word, or None if the pattern doesn't match.
    """
    if len(word) < 2 or word[-1] != "ች":
        return None
    row_order = char_row_order(word[-2])
    if row_order is None or row_order[1] != ORDER_7TH:
        return None
    restored = word[:-2] + bare_form(word[-2])
    if len(restored) < min_stem_length:
        return None
    return restored


def resolve_implicit_fusion(word: str, lexicon=None, force: bool = False) -> str:
    """
    Restore fully-absorbed suffix fusion where NO residual character marks
    the suffix at all (e.g. ቤቱ -> ቤት for -ው, or ቤቷ -> ቤት for -ዋ), for any
    consonant row.

    Word-final labialized (order-7) characters are resolved by default —
    see SAFE_IMPLICIT_FUSION_ORDERS above for why that's low-risk. Word-final
    "u" (order-2) characters remain opt-in via a lexicon or force=True,
    since those are genuinely ambiguous with ordinary native vocabulary.
    """
    if not word:
        return word
    row_order = char_row_order(word[-1])
    if row_order is None:
        return word
    order = row_order[1]

    if order in SAFE_IMPLICIT_FUSION_ORDERS:
        return word[:-1] + bare_form(word[-1])

    if order in RISKY_IMPLICIT_FUSION_ORDERS:
        candidate = word[:-1] + bare_form(word[-1])
        if lexicon is not None:
            if candidate in lexicon and word not in lexicon:
                return candidate
            return word
        if force:
            return candidate

    return word