"""
stemmer.py
----------
An iterative, longest-match, rule-based Amharic stemmer.

Design (matches the approach used in published Amharic/Tigrinya/Afaan Oromo
stemmers):
    1. Normalize the word (fold homophone Fidel variants).
    2. Check the negative circumfix pair first (አል-...-ም / አይ-...-ም), since
       stripping the prefix and suffix independently, in the wrong order,
       can produce an invalid remainder.
    3. Iteratively strip prefixes: at each step, try the longest matching
       prefix in the rule table; stop when no prefix matches or the
       remaining string would drop below MIN_STEM_LENGTH.
    4. Iteratively strip suffixes the same way.
    5. (Optional hook) verify the candidate stem against a reference
       dictionary; if it's not a real stem, back off one step. This is
       stubbed here — plug in a lexicon set when you have one.

Returns both the stem and the list of affixes removed, so you can inspect
*why* a word was stemmed the way it was — essential for debugging rule
conflicts and for computing over-/under-stemming error rates later.
"""

from dataclasses import dataclass, field
from typing import Optional

from normalize import normalize
from affixes import PREFIXES, SUFFIXES, NEGATIVE_CIRCUMFIX
from fusion import restore_after_suffix, resolve_implicit_fusion

MIN_STEM_LENGTH = 2  # in Fidel characters (each is a whole syllable)
MAX_PREFIX_STRIPS = 2
MAX_SUFFIX_STRIPS = 3


@dataclass
class StemResult:
    original: str
    normalized: str
    stem: str
    prefixes_removed: list = field(default_factory=list)
    suffixes_removed: list = field(default_factory=list)


def _strip_negative_circumfix(word: str) -> tuple[str, Optional[str], Optional[str]]:
    """Check the negative prefix/suffix pair as a single combined rule."""
    for pre, suf in NEGATIVE_CIRCUMFIX:
        if word.startswith(pre) and word.endswith(suf):
            remainder = word[len(pre):len(word) - len(suf)]
            if len(remainder) >= MIN_STEM_LENGTH:
                return remainder, pre, suf
    return word, None, None


def _strip_longest(word: str, affix_list, from_start: bool):
    """Try the longest matching affix from affix_list. Returns (remainder, affix_or_None)."""
    for affix in affix_list:  # already sorted longest-first
        if from_start and word.startswith(affix):
            remainder = word[len(affix):]
        elif not from_start and word.endswith(affix):
            remainder = word[: len(word) - len(affix)]
        else:
            continue
        if len(remainder) >= MIN_STEM_LENGTH:
            return remainder, affix
    return word, None


def is_valid_stem(stem: str, lexicon: Optional[set] = None) -> bool:
    """
    Dictionary-verification hook. Without a lexicon this always returns True
    (pure affix-stripping mode). Pass a set of known stems/roots to enable
    dictionary-backed verification, which published Amharic/Tigrinya
    stemmers use to reduce over-stemming.
    """
    if lexicon is None:
        return True
    return stem in lexicon


def stem_word(word: str, lexicon: Optional[set] = None, aggressive_fusion: bool = False) -> StemResult:
    original = word
    word = normalize(word)

    prefixes_removed = []
    suffixes_removed = []

    # Step 1: negative circumfix, checked before generic stripping
    word, neg_pre, neg_suf = _strip_negative_circumfix(word)
    if neg_pre:
        prefixes_removed.append(neg_pre)
        suffixes_removed.append(neg_suf)

    # Step 2: iterative prefix stripping
    for _ in range(MAX_PREFIX_STRIPS):
        # If the word as it stands is already a confirmed real stem, don't
        # strip further — this is what prevents cases like ትምህርት (a noun
        # that happens to start with a syllable that's also a verb prefix)
        # from being over-stripped.
        if lexicon is not None and is_valid_stem(word, lexicon):
            break
        new_word, affix = _strip_longest(word, PREFIXES, from_start=True)
        if affix is None:
            break
        word = new_word
        prefixes_removed.append(affix)

    # Step 3: iterative suffix stripping
    for _ in range(MAX_SUFFIX_STRIPS):
        if lexicon is not None and is_valid_stem(word, lexicon):
            break
        new_word, affix = _strip_longest(word, SUFFIXES, from_start=False)
        if affix is None:
            break
        word = new_word
        # Reverse any consonant-vowel fusion the suffix's removal exposed
        # (e.g. ጎረቤታ -> ጎረቤት after stripping "ችን") — safe by default since
        # it only fires immediately after a real suffix substring matched.
        restored = restore_after_suffix(word, affix)
        suffixes_removed.append(affix)
        if restored != word:
            # A fusion fix was applied — this is a strong signal we've hit
            # the real root (e.g. ጎረቤት), so stop rather than risk the next
            # iteration matching the restored final consonant against an
            # unrelated suffix rule (ት also happens to be a valid suffix
            # meaning "her", which caused exactly this over-strip before
            # this guard was added).
            word = restored
            break
        word = restored

    # Step 4 (opt-in): fully-absorbed fusion with no residual suffix
    # character at all (e.g. ቤቱ -> ቤት). Riskier, so only applied when a
    # lexicon is available to confirm the restored form, or when explicitly
    # requested via aggressive_fusion=True.
    if lexicon is not None or aggressive_fusion:
        restored = resolve_implicit_fusion(word, lexicon=lexicon, force=aggressive_fusion and lexicon is None)
        if restored != word:
            suffixes_removed.append("(implicit fusion)")
            word = restored

    return StemResult(
        original=original,
        normalized=normalize(original),
        stem=word,
        prefixes_removed=prefixes_removed,
        suffixes_removed=suffixes_removed,
    )
