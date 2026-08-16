"""
stem_cli.py
-----------

Command-line interface for the Amharic stemmer.

Examples:

    python stem_cli.py "በቤታችን"

    python stem_cli.py "ቤቶች"

    python stem_cli.py --lexicon stems.txt "ትምህርታችን"

    python stem_cli.py --file input.txt

    python stem_cli.py --aggressive-fusion "ቤቱ"
"""

import argparse
import sys

from stemmer import stem_word
from tokenize import tokenize
from lexicon import load_lexicon


def stem_line(
    line: str,
    lexicon: set[str] | None,
    aggressive_fusion: bool = False,
) -> None:

    tokens = tokenize(line)

    for token in tokens:

        result = stem_word(
            token,
            lexicon=lexicon,
            aggressive_fusion=aggressive_fusion,
        )

        removed = (
            result.prefixes_removed
            +
            result.suffixes_removed
        )

        if removed:

            note = f"  (removed: {', '.join(removed)})"

        else:

            note = ""

        print(
            f"{result.original} -> "
            f"{result.stem}"
            f"{note}"
        )


def main():

    parser = argparse.ArgumentParser(
        description="Stem Amharic words or sentences."
    )

    parser.add_argument(
        "text",
        nargs="?",
        help="Word or sentence to stem.",
    )

    parser.add_argument(
        "--file",
        help="Text file to stem.",
    )

    parser.add_argument(
        "--lexicon",
        help="File containing one valid stem per line.",
    )

    parser.add_argument(
        "--aggressive-fusion",
        action="store_true",
        help=(
            "Enable potentially risky fusion restoration "
            "without requiring lexicon confirmation."
        ),
    )

    args = parser.parse_args()

    lexicon = None

    if args.lexicon:

        try:

            lexicon = load_lexicon(args.lexicon)

        except FileNotFoundError:

            print(
                f"Error: lexicon file not found: {args.lexicon}",
                file=sys.stderr,
            )

            sys.exit(1)

    if args.file:

        try:

            with open(
                args.file,
                encoding="utf-8",
            ) as file:

                for line in file:

                    if line.strip():

                        stem_line(
                            line,
                            lexicon,
                            args.aggressive_fusion,
                        )

        except FileNotFoundError:

            print(
                f"Error: file not found: {args.file}",
                file=sys.stderr,
            )

            sys.exit(1)

        return

    if args.text:

        stem_line(
            args.text,
            lexicon,
            args.aggressive_fusion,
        )

        return

    print(
        "Enter Amharic word(s) or sentence "
        "(Ctrl+D to exit):"
    )

    try:

        for line in sys.stdin:

            if line.strip():

                stem_line(
                    line,
                    lexicon,
                    args.aggressive_fusion,
                )

    except KeyboardInterrupt:

        print()


if __name__ == "__main__":
    main()