"""
lexicon.py
----------

Utilities for loading and using a stem lexicon.
"""


def load_lexicon(path: str) -> set[str]:
    """
    Load one known stem per line.
    """

    with open(path, encoding="utf-8") as file:

        return {
            line.strip()
            for line in file
            if line.strip()
        }


def is_known_stem(stem: str, lexicon: set[str] | None) -> bool:
    """
    Return True if the stem exists in the lexicon.
    """

    if lexicon is None:
        return False

    return stem in lexicon