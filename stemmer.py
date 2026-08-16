from dataclasses import dataclass, field
from typing import Optional

from normalize import normalize
from affixes import PREFIXES, SUFFIXES, NEGATIVE_CIRCUMFIX
from fusion import restore_after_suffix, resolve_implicit_fusion, try_plural_defusion

MIN_STEM_LENGTH = 2
MAX_PREFIX_STRIPS = 2
MAX_SUFFIX_STRIPS = 4


@dataclass
class StemResult:
    original: str
    normalized: str
    stem: str
    prefixes_removed: list = field(default_factory=list)
    suffixes_removed: list = field(default_factory=list)


def remove_prefix(word, prefix):
    if not word.startswith(prefix):
        return None
    remainder = word[len(prefix):]
    if len(remainder) < MIN_STEM_LENGTH:
        return None
    return remainder


def remove_suffix(word, suffix):
    if not word.endswith(suffix):
        return None
    remainder = word[:-len(suffix)]
    if len(remainder) < MIN_STEM_LENGTH:
        return None
    return remainder


def strip_negative_circumfix(word):
    for prefix, suffix in NEGATIVE_CIRCUMFIX:
        if not word.startswith(prefix):
            continue
        if not word.endswith(suffix):
            continue
        remainder = word[len(prefix):len(word) - len(suffix)]
        if len(remainder) < MIN_STEM_LENGTH:
            continue
        return remainder, prefix, suffix
    return word, None, None


def strip_prefixes(word):
    current = word
    removed = []
    for _ in range(MAX_PREFIX_STRIPS):
        matched = False
        for prefix in PREFIXES:
            remainder = remove_prefix(current, prefix)
            if remainder is None:
                continue
            current = remainder
            removed.append(prefix)
            matched = True
            break
        if not matched:
            break
    return current, removed


def strip_suffixes(word, lexicon=None, aggressive_fusion=False):
    current = word
    removed = []
    # A single character we just restored via fusion — see below for why
    # this needs to be protected from the generic suffix list on the very
    # next pass only.
    protected_char = None

    for _ in range(MAX_SUFFIX_STRIPS):
        matched = False
        fusion_applied = False

        # 1. Generic suffix list FIRST, longest match first. This must run
        #    before the dedicated plural detector below: the plural
        #    suffix's own base character ዎ (as in literal ዎች/ኦች, e.g.
        #    ተማሪዎች with no fusion involved) happens to itself be an
        #    order-7 character in its row, purely coincidentally — so if
        #    the defusion detector ran first it would misidentify ዎ as a
        #    FUSED root consonant and wrongly "restore" it, turning
        #    ተማሪዎች into ተማሪው instead of ተማሪ. Checking the exact literal
        #    suffix first avoids that collision entirely.
        for suffix in SUFFIXES:
            if suffix == protected_char:
                # Don't let a single-character generic suffix (like
                # standalone "ት" meaning "her") re-consume the exact
                # character we just restored via fusion on the previous
                # pass — that's what caused አሸነጉሊት to get over-stripped
                # down to አሸነጉሊ before this guard existed.
                continue
            remainder = remove_suffix(current, suffix)
            if remainder is None:
                continue
            restored = restore_after_suffix(remainder, suffix)
            fusion_applied = (restored != remainder)
            current = restored
            removed.append(suffix)
            matched = True
            break

        if not matched:
            # 2. Dedicated plural-fusion detector: [order-7 char][ች], e.g.
            #    አያቶች -> አያት. Only tried once nothing literal matched —
            #    see the note above for why the order matters.
            plural_result = try_plural_defusion(current, MIN_STEM_LENGTH)
            if plural_result is not None:
                current = plural_result
                removed.append("(plural fusion)")
                matched = True
                fusion_applied = True

        if not matched:
            # 3. Fully-absorbed fusion with no residual suffix character at
            #    all, e.g. አሸንጉሊቶቿ -> ...ች (her dolls -> ...s, still needs
            #    a further plural-defusion pass, which is exactly why this
            #    lives INSIDE the loop now rather than running once at the
            #    very end after the loop had already finished — running it
            #    only once meant it could never hand its result back to the
            #    plural detector above.
            implicit_result = resolve_implicit_fusion(
                current, lexicon=lexicon,
                force=(aggressive_fusion and lexicon is None),
            )
            if implicit_result != current:
                current = implicit_result
                removed.append("(implicit fusion)")
                matched = True
                fusion_applied = True

        if not matched:
            break

        protected_char = current[-1] if fusion_applied else None

    return current, removed


def stem_word(word, lexicon=None, aggressive_fusion=False):
    original = word
    normalized = normalize(original)
    current = normalized
    prefixes_removed = []
    suffixes_removed = []

    current, neg_prefix, neg_suffix = strip_negative_circumfix(current)
    if neg_prefix is not None:
        prefixes_removed.append(neg_prefix)
        suffixes_removed.append(neg_suffix)

    current, removed_prefixes = strip_prefixes(current)
    prefixes_removed.extend(removed_prefixes)

    current, removed_suffixes = strip_suffixes(
        current, lexicon=lexicon, aggressive_fusion=aggressive_fusion,
    )
    suffixes_removed.extend(removed_suffixes)

    return StemResult(
        original=original, normalized=normalized, stem=current,
        prefixes_removed=prefixes_removed, suffixes_removed=suffixes_removed,
    )
    