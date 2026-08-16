"""
stem_cli.py
-----------
General-purpose entry point: stems whatever Amharic word(s) or sentence(s)
you give it.

Usage:
    # Single word or quoted sentence as an argument
    python3 stem_cli.py "በቤታችን እንደምንም ተማርን"

    # Interactive mode — type words/sentences, one per line, Ctrl+D to exit
    python3 stem_cli.py

    # From a text file, one line at a time
    python3 stem_cli.py --file mytext.txt

Optional dictionary verification:
    python3 stem_cli.py --lexicon stems.txt "ትምህርታችንን"
    (stems.txt: one known valid stem per line — enables the over-stemming
    back-off described in stemmer.py / README.md)
"""

import argparse
import sys

from stemmer import stem_word
from tokenize import tokenize


def load_lexicon(path: str) -> set:
    with open(path, encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}


def stem_line(line: str, lexicon, aggressive_fusion=False) -> None:
    for token in tokenize(line):
        result = stem_word(token, lexicon=lexicon, aggressive_fusion=aggressive_fusion)
        affixes = result.prefixes_removed + result.suffixes_removed
        affix_note = f"  (removed: {', '.join(affixes)})" if affixes else ""
        print(f"{result.original}  ->  {result.stem}{affix_note}")


def main():
    parser = argparse.ArgumentParser(description="Stem Amharic word(s) or sentence(s).")
    parser.add_argument("text", nargs="?", help="A word or sentence to stem. If omitted, reads interactively.")
    parser.add_argument("--file", help="Path to a text file to stem, one line at a time.")
    parser.add_argument("--lexicon", help="Path to a newline-delimited list of known valid stems, "
                                           "enabling dictionary-backed over-stemming correction.")
    parser.add_argument("--aggressive-fusion", action="store_true",
                         help="Attempt to reverse fully-absorbed suffix fusion (e.g. ቤቱ -> ቤት) even "
                              "without a lexicon to confirm it. Higher risk of false positives — "
                              "see fusion.py for why.")
    args = parser.parse_args()

    lexicon = load_lexicon(args.lexicon) if args.lexicon else None

    if args.file:
        with open(args.file, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    stem_line(line, lexicon, args.aggressive_fusion)
        return

    if args.text:
        stem_line(args.text, lexicon, args.aggressive_fusion)
        return

    # Interactive mode
    print("Enter Amharic word(s) or a sentence (Ctrl+D to exit):")
    try:
        for line in sys.stdin:
            if line.strip():
                stem_line(line, lexicon, args.aggressive_fusion)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
