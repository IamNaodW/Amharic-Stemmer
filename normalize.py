_MERGE_GROUPS = [
    (
        ["ሐ", "ሑ", "ሒ", "ሓ", "ሔ", "ሕ", "ሖ"],
        ["ሀ", "ሁ", "ሂ", "ሃ", "ሄ", "ህ", "ሆ"],
    ),
    (
        ["ኀ", "ኁ", "ኂ", "ኃ", "ኄ", "ኅ", "ኆ"],
        ["ሀ", "ሁ", "ሂ", "ሃ", "ሄ", "ህ", "ሆ"],
    ),
    (
        ["ሠ", "ሡ", "ሢ", "ሣ", "ሤ", "ሥ", "ሦ"],
        ["ሰ", "ሱ", "ሲ", "ሳ", "ሴ", "ስ", "ሶ"],
    ),
    (
        ["ዐ", "ዑ", "ዒ", "ዓ", "ዔ", "ዕ", "ዖ"],
        ["አ", "ኡ", "ኢ", "ኣ", "ኤ", "እ", "ኦ"],
    ),
    (
        ["ፀ", "ፁ", "ፂ", "ፃ", "ፄ", "ፅ", "ፆ"],
        ["ጸ", "ጹ", "ጺ", "ጻ", "ጼ", "ጽ", "ጾ"],
    ),
]

NORMALIZATION_MAP = {}

for variants, canonical in _MERGE_GROUPS:
    for variant, target in zip(variants, canonical):
        NORMALIZATION_MAP[variant] = target


def normalize(word: str) -> str:
    return "".join(
        NORMALIZATION_MAP.get(char, char)
        for char in word
    )