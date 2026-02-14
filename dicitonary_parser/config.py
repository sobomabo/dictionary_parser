"""Configuration and constants for the dictionary parser."""

import re

LANGUAGE_CATALOG = [
    {
        "id": 1,
        "code": "okr",
        "name": "Kirike (Okrika)",
        "nativeName": "Kirike",
        "description": "Dictionary entries sourced from the Kirike/Okrika dictionary PDF.",
        "sourcePdf": "Kirike_Okrika_dictionary.pdf",
    },
    {
        "id": 2,
        "code": "iby",
        "name": "Ibani (Bonny)",
        "nativeName": "Ibani",
        "description": "Dictionary entries sourced from the Ibani dictionary PDF.",
        "sourcePdf": "Ibani_Dictionary.pdf",
    },
    {
        "id": 3,
        "code": "ijc",
        "name": "Kolokuma Izon",
        "nativeName": "Izon",
        "description": "Dictionary entries sourced from the Kolokuma Izon dictionary PDF.",
        "sourcePdf": "Dictionary_of_Kolokuma_Izon.pdf",
    },
    {
        "id": 4,
        "code": "ijn",
        "name": "Kalabari",
        "nativeName": "Kalabari",
        "description": "Dictionary entries sourced from the Kalabari dictionary PDF.",
        "sourcePdf": "Kalabari_Dictionary.pdf",
    },
]

PDF_LANGUAGE_MAP = {lang["sourcePdf"]: lang["code"] for lang in LANGUAGE_CATALOG}

POS_TOKENS = {
    "n",
    "n.",
    "v",
    "v.",
    "a.",
    "adj",
    "adj.",
    "adv",
    "adv.",
    "int",
    "int.",
    "pron",
    "pron.",
    "num",
    "num.",
    "pp",
    "pp.",
    "prep",
    "prep.",
    "conj",
    "conj.",
    "pref",
    "pref.",
    "excl",
    "excl.",
    "slang",
    "id",
    "id.",
    "p.n.",
    "n.pl.",
    "n.a.",
    "v.p.",
    "v.a.",
    "v.t.",
    "v.i.",
    "v.cs.",
    "enc.",
}

POS_SUFFIX_TOKENS = {"f", "m", "pl", "fm", "cs", "acc", "tr", "intr", "t", "i", "a"}

HEADER_PATTERNS = (
    re.compile(r"PoS", re.IGNORECASE),
    re.compile(r"English gloss", re.IGNORECASE),
    re.compile(r"Gloss", re.IGNORECASE),
)

NOISE_LINE_PATTERNS = (
    re.compile(r"^\s*Dictionary of", re.IGNORECASE),
    re.compile(r"^\s*Kirike dictionary", re.IGNORECASE),
    re.compile(r"^\s*KALABARI DICTIONARY", re.IGNORECASE),
    re.compile(r"^\s*\d+\s*$"),
    re.compile(r"^\s*[A-Z]\s*$"),
)

CID_PATTERN = re.compile(r"\(cid:\d+\)")
SPACE_PATTERN = re.compile(r"\s+")
CF_PATTERN = re.compile(r"\bcf\.\s*([^\];,)]+)", re.IGNORECASE)
EQ_PATTERN = re.compile(r"=\s*([^\];,)]+)")

HEADWORD_STOPWORDS = {
    "a",
    "an",
    "and",
    "as",
    "at",
    "be",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "with",
}
