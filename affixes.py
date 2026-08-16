NOUN_PREFIXES = [
    "እንደ",
    "እስከ",
    "ስለ",
    "በእ",
    "በ",
    "ለ",
    "ከ",
    "የ",
]

VERB_PREFIXES = [
    "አል",
    "አይ",
    "እየ",
    "ይ",
    "ት",
    "እ",
    "ን",
]

PREFIXES = sorted(
    set(NOUN_PREFIXES + VERB_PREFIXES),
    key=len,
    reverse=True,
)

NEGATIVE_CIRCUMFIX = [
    ("አል", "ም"),
    ("አይ", "ም"),
]

POSSESSIVE_SUFFIXES = [
    "ችኋችሁ",
    "አችን",
    "ችን",
    "ችሁ",
    "ቸው",
    "ዬ",
    "ህ",
    "ሽ",
    "ው",
    "ዋ",
]

NOUN_SUFFIXES = [
    "ዎቹ",
    "ኦቹ",
    # ዎች/ኦች cover the UNFUSED plural case (stem already ends in a
    # vowel-bearing character, e.g. ተማሪ + ዎች -> ተማሪዎች). The FUSED case
    # (stem ends in a bare consonant, e.g. አያት -> አያቶች) is now handled
    # generally by fusion.try_plural_defusion(), which works across every
    # consonant row instead of needing one hardcoded entry per row (this
    # used to list "ቶች"/"ታች" here, which only covered the ት-row and
    # missed cases like አያቶች where the fused consonant is ች's own row).
    "ዎች",
    "ኦች",
    "ም",
    "ን",
]

VERB_OBJECT_SUFFIXES = [
    "ችኋቸው",
    "ኋቸው",
    "ችሁት",
    "አቸው",
    "ናቸው",
    "ኝም",
    "ህም",
    "ችሁ",
    "ኝ",
    "ህ",
    "ሽ",
    "ው",
    "ት",
    "ን",
]

AMBIGUOUS_SUFFIXES = [
    "ና",
]

SUFFIXES = sorted(
    set(
        POSSESSIVE_SUFFIXES
        + NOUN_SUFFIXES
        + VERB_OBJECT_SUFFIXES
    ),
    key=len,
    reverse=True,
)