"""
fusion.py
---------
Handles Amharic consonant-vowel "order" fusion at stem/suffix boundaries.

BACKGROUND: Ge'ez script encodes each consonant in 7 vowel "orders" as
distinct characters in one row, e.g. the ት (t) row:
    ተ(0,ä) ቱ(1,u) ቲ(2,i) ታ(3,a) ቴ(4,e) ት(5,bare) ቶ(6,o)
plus an 8th labialized slot (index 7, e.g. ቷ "twa") for many rows.

The Unicode Ethiopic block assigns these systematically: each consonant row
occupies 8 consecutive code points starting at U+1200, so row/order can be
recovered by arithmetic instead of a lookup table.

WHY THIS MATTERS FOR STEMMING: many Amharic nouns end in the "bare" (order
5, vowel-less) form of their final consonant in citation form — e.g. ጎረቤት
(neighbor), ቤት (house), ልጅ (child). When certain suffixes attach, that bare
consonant fuses with the suffix's initial vowel into a DIFFERENT character
in the same row, rather than the suffix appearing as a separate glyph:

    ጎረቤት + -አችን (our)  -> ጎረቤታችን   (ት -> ታ, order5 -> order3, "ችን" left visible)
    ቤት    + -ው (the/his) -> ቤቱ        (ት -> ቱ, order5 -> order1, NO separate
                                        character remains for the suffix at all)

The first pattern (residual suffix characters still visible) is handled by
FUSION_SUFFIX_RESTORE below and is safe to apply by default — it only fires
right after a real suffix substring was matched and stripped. The second
pattern (the suffix vanishes entirely into the vowel change) is handled by
resolve_implicit_fusion() and is inherently riskier, since plenty of words
simply end in an order-1 or order-7 character natively, with no fusion
involved at all. It's opt-in for that reason — see stemmer.py.
"""

_BASE = 0x1200
_BLOCK_END = 0x137F
_ROW_WIDTH = 8
_BARE_ORDER = 5  # sixth order = vowel-less consonant

# Suffixes whose underlying form starts with a vowel and, when attached to a
# bare-consonant-final stem, fuse into it — leaving a visible residual
# suffix substring, but changing the stem's final character's vowel order.
# Maps: suffix string -> expected order index of the fused character.
FUSION_SUFFIX_RESTORE = {
    "ችን": 3,  # our:      bare(5) + a-initial -> order3 (ta-type)
    "ቸው": 3,  # their:    bare(5) + a-initial -> order3
    "ው": 1,   # the/his:  bare(5) + u-initial  -> order1 (tu-type)
    "ዋ": 7,   # the/her:  bare(5) + wa-initial -> order7 (labialized, twa-type)
}

# Order indices that CAN plausibly result from a fully-absorbed (no residual
# character) fusion, for use by resolve_implicit_fusion(). Deliberately
# excludes order3 ("a"-final) because that's an extremely common native
# word-final vowel unrelated to any suffix, and including it produces far
# too many false positives.
IMPLICIT_FUSION_ORDERS = {1, 7}


def char_row_order(ch: str):
    """Return (row, order) for a Ge'ez character, or None if out of range."""
    cp = ord(ch)
    if not (_BASE <= cp <= _BLOCK_END):
        return None
    offset = cp - _BASE
    row, order = divmod(offset, _ROW_WIDTH)
    return row, order


def bare_form(ch: str) -> str:
    """Return the order-5 (bare consonant) character in ch's row."""
    row_order = char_row_order(ch)
    if row_order is None:
        return ch
    row, _ = row_order
    return chr(_BASE + row * _ROW_WIDTH + _BARE_ORDER)


def restore_after_suffix(stem: str, stripped_suffix: str) -> str:
    """
    After stripping stripped_suffix from a word, check whether the new
    stem's final character is in the vowel order that suffix is known to
    fuse into. If so, restore it to the bare (order5) form. Otherwise
    return the stem unchanged — this is what prevents misfiring on stems
    that were never fused in the first place (e.g. መኪና + ው -> መኪና, correctly
    left alone, since ና's order doesn't match the ው fusion pattern).
    """
    if not stem or stripped_suffix not in FUSION_SUFFIX_RESTORE:
        return stem
    expected_order = FUSION_SUFFIX_RESTORE[stripped_suffix]
    row_order = char_row_order(stem[-1])
    if row_order is None or row_order[1] != expected_order:
        return stem
    return stem[:-1] + bare_form(stem[-1])


def resolve_implicit_fusion(word: str, lexicon=None, force: bool = False):
    """
    Attempt to detect a fully-absorbed suffix fusion with NO residual
    character (e.g. ቤቱ -> ቤት, where -ው left no separate glyph at all).

    This is opt-in: without a lexicon to confirm the restored form is a
    real word, or force=True, it does nothing, because order-1/order-7
    word-final characters are common enough on their own that blind
    restoration causes more errors than it fixes.

    Returns the (possibly) restored word.
    """
    if not word:
        return word
    row_order = char_row_order(word[-1])
    if row_order is None or row_order[1] not in IMPLICIT_FUSION_ORDERS:
        return word
    candidate = word[:-1] + bare_form(word[-1])
    if lexicon is not None:
        if candidate in lexicon and word not in lexicon:
            return candidate
        return word
    if force:
        return candidate
    return word
