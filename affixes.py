"""
affixes.py
----------
Rule tables for the stemmer. These are a STARTING POINT, not a finished
linguistic resource — validate and expand them against your own labeled
corpus. Sort order within each list matters: the stemmer tries LONGEST
matches first so a short affix doesn't get stripped when a longer, more
specific one actually applies (classic longest-match stemming strategy).

Sources of the categories: standard descriptions of Amharic verb subject/
tense-agreement prefixes, negative circumfixes, object/possessive pronoun
suffixes, and prepositional clitics (be-, le-, ke-, ye-, ende-, sile-,
eske-) that attach directly to nouns.
"""

# --- Prepositional / relative clitic prefixes attached to nouns ---------
NOUN_PREFIXES = [
    "እንደ",   # ende- : like/as
    "ስለ",    # sile- : about/because of
    "እስከ",   # eske- : until
    "በእ",    # be + glottal-initial noun contraction
    "በ",     # be-   : in/by/with
    "ለ",     # le-   : for/to
    "ከ",     # ke-   : from
    "የ",     # ye-   : genitive/possessive "of"
]

# --- Verb subject/aspect prefixes ----------------------------------------
VERB_PREFIXES = [
    "አል",    # negative perfect (paired with -ም suffix, see NEGATIVE_CIRCUMFIX)
    "አይ",    # negative imperfect (paired with -ም suffix)
    "እየ",    # progressive/gerundive marker
    "ይ",     # 3rd person imperfect subject prefix
    "ት",     # 2nd person / 3rd fem imperfect subject prefix
    "እ",     # 1st person singular imperfect subject prefix
    "ን",     # 1st person plural imperfect subject prefix
]

PREFIXES = sorted(set(NOUN_PREFIXES + VERB_PREFIXES), key=len, reverse=True)

# --- Negative circumfix pairs: prefix ... suffix stripped together -------
NEGATIVE_CIRCUMFIX = [
    ("አል", "ም"),
    ("አይ", "ም"),
]

# --- Object pronoun suffixes on verbs -------------------------------------
OBJECT_SUFFIXES = [
    "ችኋቸው",  # you(pl) ... them (stacked agreement, illustrative of stacking)
    "ኋቸው",
    "ችሁት",
    "አቸው",
    "ናቸው",
    "ኝም",
    "ህም",
    "ችሁ",
    "ኝ",     # me
    "ህ",     # you (masc. sg.)
    "ሽ",     # you (fem. sg.)
    "ው",     # him/it
    "ት",     # her (verb object)
    "ን",     # us / accusative marker (context-dependent — see notes)
]

# --- Possessive pronoun suffixes on nouns ---------------------------------
POSSESSIVE_SUFFIXES = [
    "ችኋችሁ",
    "አችን",
    "ችን",   # our
    "ችሁ",   # your (pl.)
    "ቸው",   # their
    "ዬ",     # my
    "ህ",     # your (masc. sg.)
    "ሽ",     # your (fem. sg.)
    "ው",     # his
    "ዋ",     # her
]

# --- Other noun/clause suffixes -------------------------------------------
OTHER_SUFFIXES = [
    "ዎች",    # plural
    "ኦች",    # plural (variant)
    "ም",     # "also/too" (also appears in negative circumfix)
    "ን",     # accusative/object marker
]

# --- Suffixes excluded from default stripping: genuinely ambiguous ---------
# "ና" ("and", coordinating conjunction cliticized to a noun, e.g. ልጅና "child
# and...") is NOT included in SUFFIXES by default. Many common, unrelated
# nouns simply end in ና as part of the root (መኪና "car", ጀበና "jebena"), and
# nothing at the single-word level distinguishes these from a real "and"
# clitic — it misfires far more often than it helps. If you need it, apply
# it only with lexicon verification on, or only at phrase-boundary tokens
# where you have evidence of coordination (e.g. a following word).
AMBIGUOUS_SUFFIXES = [
    "ና",
]

# --- Definite article suffixes, including fused plural+definite forms -----
DEFINITE_SUFFIXES = [
    "ዎቹ",    # "the ...s" — plural (ዎች) + definite (ኡ) fused, e.g. ተማሪዎቹ
    "ኦቹ",    # variant fused form
    "ው",     # "the" (masc. singular) — overlaps with possessive "his"; ambiguous without context/lexicon
    "ዋ",     # "the" (fem. singular) — overlaps with possessive "her"
]

SUFFIXES = sorted(
    set(OBJECT_SUFFIXES + POSSESSIVE_SUFFIXES + OTHER_SUFFIXES + DEFINITE_SUFFIXES),
    key=len,
    reverse=True,
)
