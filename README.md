# Amharic Stemmer — First-Pass Scaffold

An iterative, longest-match, rule-based affix-stripping stemmer for Amharic,
following the design pattern used in published Amharic/Tigrinya/Afaan Oromo
stemmers (normalize → strip prefixes → strip suffixes → optional dictionary
verification).

## Files

- `normalize.py` — folds historically-distinct but phonetically-merged Ge'ez
  character series (ሐ/ኀ→ሀ, ሠ→ሰ, ዐ→አ, ፀ→ጸ) so identical words match
  consistently before affix rules are applied.
- `affixes.py` — categorized prefix/suffix rule tables (prepositional
  clitics, verb subject/aspect prefixes, negative circumfix, object and
  possessive pronoun suffixes, plural/case markers). **Starting point only.**
- `stemmer.py` — the stripping algorithm itself, plus an `is_valid_stem`
  dictionary-verification hook (no-op until you supply a lexicon).
- `test_stemmer.py` — a handful of worked examples with expected rough
  segmentations, for sanity-checking, not a gold-standard evaluation set.

## Known limitation, demonstrated on purpose

Try `python3 stem_cli.py "ትምህርት ቤት"` (no lexicon): the stemmer incorrectly
strips `ት` off `ትምህርት` ("education/school"), a noun that happens to start
with a syllable that's also a verb subject prefix, corrupting the stem to
`ምህር`. This is a genuine over-stemming failure caused by having no
part-of-speech awareness and no dictionary to check against.

Now run `python3 stem_cli.py --lexicon example_lexicon.txt "ትምህርት ቤት"` — with
even a tiny reference lexicon, the algorithm checks whether the *current*
word is already a confirmed real stem before attempting to strip it further,
and correctly leaves `ትምህርት` alone. This dictionary-backed back-off is the
single highest-leverage addition you can make; scale `example_lexicon.txt`
up with real stems from your corpus and accuracy will improve substantially.

No rule-based system covers every word — expect it to make more mistakes on
words it's never effectively seen a matching lexicon entry for. "Works for
any word" here means: never crashes, always returns a best-effort stem, and
tells you exactly which affixes it removed so you can audit the result.

### A limitation no affix list can fix: internal (broken) plurals

Words like `መምህራኑ` ("the teachers") won't stem correctly no matter how many
suffixes you add, because Amharic plurals aren't always formed by suffixing
— some nouns change shape internally (መምህር → መምህራን, a root-pattern change,
not an affix). Affix-stripping is structurally blind to this. If your
project needs to handle these, that's the concrete argument for eventually
moving toward root-pattern extraction (see "Next steps" above) rather than
continuing to grow the affix tables.

## Next steps, roughly in priority order

1. **Get a real corpus** to mine actual affix frequencies from (news text is
   most available for Amharic) — replace the hand-guessed affix lists with
   ones ranked/validated by real usage.
2. **Build a small gold-standard test set** (50-200 words, hand-segmented)
   so you can compute over-stemming index, under-stemming index, and correct-
   stemming rate — not just eyeball outputs like the current test file does.
3. **Add a stem/root lexicon** to enable the dictionary-verification hook —
   this is the single highest-leverage addition for reducing over-stemming,
   per the literature on this exact language.
4. **Decide whether to go further into root-pattern extraction.** Research
   on Amharic IR found root-based representations outperform stem-based ones
   for retrieval tasks, but it's a meaningfully harder build (needs a
   root/pattern lexicon and template-matching, not just affix stripping).
   Treat this stemmer as a solid milestone, not necessarily the final scope.
5. **Handle reduplication/gemination** in frequentative verb forms — not yet
   covered here and will trip up the current rules on those verb classes.

## Consonant-vowel fusion (added after real testing)

Amharic stem-final "bare" consonants (like the ት in ጎረቤት, "neighbor") fuse
with certain suffix-initial vowels into a different character in the same
row — see `fusion.py` for the full explanation. Two tiers are handled:

- **Safe, on by default**: when a suffix substring is still visibly matched
  (e.g. `ችን`, `ቸው`, `ው`, `ዋ`), the stemmer checks whether the resulting
  stem's final character is in the expected fused vowel order and restores
  it to bare form. `ጎረቤታችን` → `ጎረቤት` this way.
- **Opt-in, riskier**: when the suffix is fully absorbed with no residual
  character at all (e.g. `ቤቱ` → `ቤት`, where `-ው` leaves no separate glyph),
  pass `--aggressive-fusion` on the CLI or `aggressive_fusion=True` to
  `stem_word()`. This is off by default because plenty of words natively
  end in that same vowel order with no fusion involved — it's a genuine
  guess without a lexicon to confirm the restored form is real.

## Usage

### As a library
```python
from stemmer import stem_word

result = stem_word("በቤታችን")
print(result.stem, result.prefixes_removed, result.suffixes_removed)
```

### As a general-purpose CLI (handles any word or full sentence)
```bash
# One-off word or sentence
python3 stem_cli.py "በቤታችን ውስጥ አዲስ መጽሐፍ አለ።"

# Interactive mode — type anything, one line at a time, Ctrl+D to exit
python3 stem_cli.py

# A whole text file, one line at a time
python3 stem_cli.py --file mytext.txt

# With dictionary-backed over-stemming correction
python3 stem_cli.py --lexicon example_lexicon.txt "ትምህርት ቤት"
```

`tokenize.py` strips Ethiopic punctuation (፡ ። ፣ ፤ ፥ ፦ ፧ ፨) and common Latin
punctuation from token edges, so pasted sentences work directly, not just
single clean words.
