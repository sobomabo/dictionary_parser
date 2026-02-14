"""Core dictionary parsing logic."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional

from pypdf import PdfReader

from .config import (
    CF_PATTERN,
    CID_PATTERN,
    EQ_PATTERN,
    HEADER_PATTERNS,
    HEADWORD_STOPWORDS,
    NOISE_LINE_PATTERNS,
    PDF_LANGUAGE_MAP,
    POS_SUFFIX_TOKENS,
    POS_TOKENS,
    SPACE_PATTERN,
)

logger = logging.getLogger(__name__)


@dataclass
class DictionaryEntry:
    """Represents a single dictionary entry."""

    id: int
    languageCode: str
    word: str
    pos: str
    category: str
    definitions: list[str]
    usage: list[str]
    etymology: Optional[str] = None
    crossReferences: Optional[list[str]] = None


def normalize_line(line: str) -> str:
    """Normalize a line by removing special characters and normalizing whitespace."""
    line = line.replace("\u00ad", "")
    line = CID_PATTERN.sub("", line)
    line = line.replace("\t", " ")
    line = SPACE_PATTERN.sub(" ", line).strip()
    return line


def is_noise_line(line: str) -> bool:
    """Check if a line is noise that should be skipped."""
    if not line:
        return True
    for pat in NOISE_LINE_PATTERNS:
        if pat.search(line):
            return True
    return False


def detect_entry_start(line: str) -> Optional[tuple[str, str, str]]:
    """Detect if a line is the start of a dictionary entry.
    
    Returns a tuple of (word, pos, gloss) if detected, None otherwise.
    """
    tokens = line.split()
    if len(tokens) < 3:
        return None

    pos_idx = -1
    for i, tok in enumerate(tokens):
        if tok.lower() in POS_TOKENS:
            pos_idx = i
            break

    if pos_idx <= 0:
        return None

    # Dictionary headwords are typically short; this avoids prose false positives.
    if pos_idx > 3:
        return None

    word = " ".join(tokens[:pos_idx]).strip(",:;")
    if len(word) > 48:
        return None
    if any(ch in word for ch in ".!?"):
        return None
    if word[0].isdigit():
        return None
    ascii_only = all(ord(ch) < 128 for ch in word)
    word_tokens = [re.sub(r"[^A-Za-z'-]", "", t).lower() for t in word.split()]
    word_tokens = [t for t in word_tokens if t]
    if ascii_only and word_tokens and all(t in HEADWORD_STOPWORDS for t in word_tokens):
        return None
    raw_tokens = [t.strip(",:;") for t in word.split() if t.strip(",:;")]
    if ascii_only and raw_tokens and all(t[:1].isupper() for t in raw_tokens):
        return None

    pos_tokens = [tokens[pos_idx]]
    j = pos_idx + 1
    while j < len(tokens):
        normalized = tokens[j].lower().strip(",:;")
        if normalized in POS_SUFFIX_TOKENS:
            pos_tokens.append(tokens[j].strip(",:;"))
            j += 1
            continue
        break

    gloss = " ".join(tokens[j:]).strip()
    if not word or not gloss:
        return None
    return word, " ".join(pos_tokens), gloss


def parse_cross_references(text: str) -> list[str]:
    """Extract cross-references from a text string."""
    refs = []
    for match in CF_PATTERN.findall(text):
        value = normalize_line(match).strip(".")
        if value:
            refs.append(value)
    for match in EQ_PATTERN.findall(text):
        value = normalize_line(match).strip(".")
        if value:
            refs.append(value)
    seen: set[str] = set()
    out: list[str] = []
    for ref in refs:
        if ref not in seen:
            seen.add(ref)
            out.append(ref)
    return out


def parse_etymology(text: str) -> Optional[str]:
    """Extract etymology information from a text string."""
    bracketed = re.findall(r"\[([^\]]+)\]", text)
    for item in bracketed:
        lowered = item.lower()
        if "<" in item or "english" in lowered or "igbo" in lowered:
            return normalize_line(item)
    return None


def split_definitions(gloss: str) -> list[str]:
    """Split a gloss string into individual definitions."""
    parts = [normalize_line(p) for p in re.split(r"\s*;\s*", gloss) if normalize_line(p)]
    return parts or [normalize_line(gloss)]


def parse_pdf_entries(
    pdf_path: Path, language_code: str, start_id: int = 1
) -> tuple[list[DictionaryEntry], int]:
    """Parse dictionary entries from a PDF file with error handling and deduplication.
    
    Args:
        pdf_path: Path to the PDF file to parse
        language_code: Language code for the entries (e.g., "okr", "iby")
        start_id: Starting ID for entries (default: 1)
    
    Returns:
        A tuple of (list of DictionaryEntry objects, next_id for continuation)
    """
    entries: list[DictionaryEntry] = []
    entries_dict: dict[tuple[str, str], DictionaryEntry] = {}  # (word, language) -> Entry for dedup
    current: Optional[DictionaryEntry] = None
    next_id = start_id

    try:
        reader = PdfReader(str(pdf_path))
    except Exception as e:
        logger.error(f"Failed to read PDF {pdf_path}: {e}")
        return entries, next_id

    body_started = pdf_path.name == "Dictionary_of_Kolokuma_Izon.pdf"
    require_header_on_page = pdf_path.name in {
        "Kirike_Okrika_dictionary.pdf",
        "Ibani_Dictionary.pdf",
    }

    for page_num, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception as e:
            logger.warning(f"Failed to extract text from page {page_num} in {pdf_path}: {e}")
            continue
        if not text:
            continue

        lines = text.splitlines()
        page_has_header = any(pattern.search(text) for pattern in HEADER_PATTERNS)
        if page_has_header:
            body_started = True
        if require_header_on_page and not page_has_header:
            continue
        if not body_started and pdf_path.name != "Kalabari_Dictionary.pdf":
            continue

        for raw_line in lines:
            line = normalize_line(raw_line)
            if is_noise_line(line):
                continue

            # Kalabari fallback format: "word : gloss"
            if ":" in line and len(line.split()) > 2 and pdf_path.name == "Kalabari_Dictionary.pdf":
                left, right = [normalize_line(x) for x in line.split(":", 1)]
                if left and right and len(left) <= 40:
                    pos_match = re.search(r"\b(pron|n|v|adj|adv|conj|prep)\.?\b", right, re.IGNORECASE)
                    pos = pos_match.group(1) if pos_match else "unknown"
                    defs = split_definitions(right)
                    if not defs:
                        continue
                    cross_refs = parse_cross_references(right)

                    entry_key = (left, language_code)
                    if entry_key in entries_dict:
                        # Merge with existing entry
                        existing = entries_dict[entry_key]
                        existing.definitions = list(dict.fromkeys(existing.definitions + defs))
                        if cross_refs:
                            if existing.crossReferences:
                                existing.crossReferences = list(
                                    dict.fromkeys(existing.crossReferences + cross_refs)
                                )
                            else:
                                existing.crossReferences = cross_refs if cross_refs else None
                        logger.debug(f"Merged duplicate entry for '{left}' in {language_code}")
                        current = existing
                    else:
                        entry = DictionaryEntry(
                            id=next_id,
                            languageCode=language_code,
                            word=left,
                            pos=pos,
                            category=language_code,
                            definitions=defs,
                            usage=[],
                            etymology=parse_etymology(right),
                            crossReferences=cross_refs if cross_refs else None,
                        )
                        entries.append(entry)
                        entries_dict[entry_key] = entry
                        current = entry
                        next_id += 1
                    continue

            detected = detect_entry_start(line)
            if detected:
                word, pos, gloss = detected
                defs = split_definitions(gloss)
                if not defs:
                    continue
                cross_refs = parse_cross_references(gloss)

                entry_key = (word, language_code)
                if entry_key in entries_dict:
                    # Merge with existing entry
                    existing = entries_dict[entry_key]
                    existing.definitions = list(dict.fromkeys(existing.definitions + defs))
                    if cross_refs:
                        if existing.crossReferences:
                            existing.crossReferences = list(
                                dict.fromkeys(existing.crossReferences + cross_refs)
                            )
                        else:
                            existing.crossReferences = cross_refs if cross_refs else None
                    logger.debug(f"Merged duplicate entry for '{word}' in {language_code}")
                    current = existing
                else:
                    entry = DictionaryEntry(
                        id=next_id,
                        languageCode=language_code,
                        word=word,
                        pos=pos,
                        category=language_code,
                        definitions=defs,
                        usage=[],
                        etymology=parse_etymology(gloss),
                        crossReferences=cross_refs if cross_refs else None,
                    )
                    entries.append(entry)
                    entries_dict[entry_key] = entry
                    current = entry
                    next_id += 1
                continue

            # Continuation line for previous definition.
            if current is not None:
                current.definitions[-1] = normalize_line(f"{current.definitions[-1]} {line}")

    return entries, next_id


def discover_pdfs(input_dir: Path) -> Iterable[Path]:
    """Discover PDF files in input directory, yielding known dictionaries first.
    
    Args:
        input_dir: Directory to search for PDFs
        
    Yields:
        Path objects for discovered PDF files
        
    Logs:
        Warning if directory doesn't exist or no PDFs are found
    """
    try:
        if not input_dir.exists():
            logger.error(f"Input directory does not exist: {input_dir}")
            return
        
        if not input_dir.is_dir():
            logger.error(f"Path is not a directory: {input_dir}")
            return
        
        ordered_names = list(PDF_LANGUAGE_MAP.keys())
        discovered = {p.name: p for p in input_dir.glob("*.pdf")}
        
        if not discovered:
            logger.warning(f"No PDF files found in {input_dir}")
            return
        
        # Yield known dictionaries first
        for name in ordered_names:
            if name in discovered:
                yield discovered[name]
        
        # Then yield any unknown PDFs
        for path in sorted(input_dir.glob("*.pdf")):
            if path.name not in PDF_LANGUAGE_MAP:
                yield path
    except Exception as e:
        logger.error(f"Error discovering PDFs in {input_dir}: {e}")
