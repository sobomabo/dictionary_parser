# Dictionary Parser

A Python module for parsing dictionary PDFs into structured JSON data.

## Installation

Install as a local package:

```bash
pip install -e .
```

## Usage as a Module

```python
from pathlib import Path
from dicitonary_parser import parse_pdf_entries, discover_pdfs, DictionaryEntry

# Parse a single PDF file
pdf_path = Path("Kirike_Okrika_dictionary.pdf")
entries, next_id = parse_pdf_entries(pdf_path, language_code="okr")

# Access entry data
for entry in entries:
    print(f"{entry.word} ({entry.pos}): {entry.definitions}")

# Discover and parse all PDFs in a directory
from dicitonary_parser import discover_pdfs

input_dir = Path("./dictionaries")
for pdf_path in discover_pdfs(input_dir):
    entries, _ = parse_pdf_entries(pdf_path, language_code="okr", start_id=1)
    print(f"Parsed {len(entries)} entries from {pdf_path.name}")
```

## Command Line Usage

Parse all dictionary PDFs:

```bash
python -m dicitonary_parser --input-dir ./pdfs --output-dir ./output -v
```

Options:
- `--input-dir`: Directory containing PDF files (default: current directory)
- `--output-dir`: Output directory for JSON files (default: current directory)
- `--languages-output`: Path for language metadata (default: languages.json)
- `--verbose` / `-v`: Enable verbose logging

## Output Format

Each dictionary generates a separate JSON file with entries:

```json
[
  {
    "id": 1,
    "languageCode": "okr",
    "word": "example",
    "pos": "n",
    "category": "okr",
    "definitions": ["a thing characteristic of its kind", "something serving for illustration"],
    "usage": [],
    "etymology": "[from Latin exemplum]",
    "crossReferences": ["sample", "illustration"]
  }
]
```

## API Reference

### `DictionaryEntry`

Dataclass representing a dictionary entry.

**Attributes:**
- `id: int` - Unique identifier
- `languageCode: str` - Language code (e.g., 'okr', 'iby')
- `word: str` - The headword
- `pos: str` - Part of speech
- `category: str` - Dictionary category
- `definitions: list[str]` - List of definitions
- `usage: list[str]` - Usage examples
- `etymology: Optional[str]` - Etymology information
- `crossReferences: Optional[list[str]]` - Related words

### `parse_pdf_entries(pdf_path, language_code, start_id=1)`

Parse entries from a PDF file.

**Parameters:**
- `pdf_path: Path` - Path to the PDF file
- `language_code: str` - Language code for the entries
- `start_id: int` - Starting ID for entries (default: 1)

**Returns:**
- Tuple of (list of DictionaryEntry, next_id for continuation)

### `discover_pdfs(input_dir)`

Discover PDF files in a directory.

**Parameters:**
- `input_dir: Path` - Directory to search

**Returns:**
- Iterator of Path objects for discovered PDFs

### `normalize_line(line)`

Normalize text by removing special characters and normalizing whitespace.

### `parse_cross_references(text)`

Extract cross-references from text.

### `parse_etymology(text)`

Extract etymology information from text.

### `split_definitions(gloss)`

Split a gloss string into individual definitions.

### `detect_entry_start(line)`

Detect if a line is the start of a dictionary entry.

**Returns:**
- Tuple of (word, pos, gloss) if detected, None otherwise

## Project Structure

```
dicitonary_parser/
├── __init__.py           # Public API
├── __main__.py           # CLI entry point
├── config.py             # Configuration and constants
├── parser.py             # Core parsing logic
└── cli.py                # Command-line interface
```

## Supported Dictionaries

- Kirike (Okrika) - `okr`
- Ibani (Bonny) - `iby`
- Kolokuma Izon - `ijc`
- Kalabari - `ijn`

## Features

- **Automatic Deduplication**: Duplicate entries within a dictionary are merged
- **Error Handling**: Gracefully handles corrupt or unreadable PDFs
- **Per-Dictionary Output**: Each dictionary generates its own JSON file
- **Metadata Extraction**: Extracts definitions, cross-references, and etymology
- **Logging**: Comprehensive logging for debugging and monitoring
