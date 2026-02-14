"""Dictionary parser module for parsing dictionary PDFs into structured data."""

from .config import LANGUAGE_CATALOG, PDF_LANGUAGE_MAP
from .parser import (
    DictionaryEntry,
    detect_entry_start,
    discover_pdfs,
    normalize_line,
    parse_cross_references,
    parse_etymology,
    parse_pdf_entries,
    split_definitions,
)

__version__ = "1.0.0"

__all__ = [
    "DictionaryEntry",
    "parse_pdf_entries",
    "discover_pdfs",
    "normalize_line",
    "detect_entry_start",
    "parse_cross_references",
    "parse_etymology",
    "split_definitions",
    "LANGUAGE_CATALOG",
    "PDF_LANGUAGE_MAP",
]
