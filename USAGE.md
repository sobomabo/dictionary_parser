# Dictionary Parser Module - Usage Guide

## Quick Start

### Option 1: Use as a CLI Tool

```bash
# Run with default settings (current directory)
python -m dicitonary_parser

# Or with custom paths
python -m dicitonary_parser --input-dir ./pdfs --output-dir ./output -v
```

### Option 2: Use as a Python Module

```python
from dicitonary_parser import parse_pdf_entries, DictionaryEntry, LANGUAGE_CATALOG
from pathlib import Path

# Parse a single PDF
pdf_path = Path("Kirike_Okrika_dictionary.pdf")
entries, next_id = parse_pdf_entries(pdf_path, language_code="okr")

# Access entries
for entry in entries:
    print(f"{entry.word}: {entry.definitions[0]}")
```

## Package Structure

```
dicitonary_parser/
├── __init__.py           # Public API exports
├── __main__.py           # CLI entry point (for `python -m` execution)
├── config.py             # Configuration constants
├── parser.py             # Core parsing logic
└── cli.py                # Command-line interface
```

## Public API

### Classes

#### `DictionaryEntry`
A dataclass representing a single dictionary entry with the following fields:
- `id: int` - Unique identifier
- `languageCode: str` - Language code (e.g., 'okr', 'iby')
- `word: str` - The headword
- `pos: str` - Part of speech
- `category: str` - Dictionary category
- `definitions: list[str]` - List of definitions
- `usage: list[str]` - Usage examples
- `etymology: Optional[str]` - Etymology information
- `crossReferences: Optional[list[str]]` - Related words/cross-references

### Functions

#### `parse_pdf_entries(pdf_path, language_code, start_id=1)`
Parse dictionary entries from a PDF file.

**Example:**
```python
from pathlib import Path
from dicitonary_parser import parse_pdf_entries

pdf_path = Path("dictionary.pdf")
entries, next_id = parse_pdf_entries(pdf_path, "okr")
print(f"Parsed {len(entries)} entries")
```

#### `discover_pdfs(input_dir)`
Discover all PDF files in a directory.

**Example:**
```python
from pathlib import Path
from dicitonary_parser import discover_pdfs

for pdf_path in discover_pdfs(Path(".")):
    print(f"Found: {pdf_path.name}")
```

#### `normalize_line(line)`
Normalize text by removing special characters.

#### `detect_entry_start(line)`
Detect if a line is the start of a dictionary entry.

**Returns:** `(word, pos, gloss)` tuple or `None`

#### `parse_cross_references(text)`
Extract cross-references from text.

#### `parse_etymology(text)`
Extract etymology from text.

#### `split_definitions(gloss)`
Split definition text into separate definitions.

### Constants

#### `LANGUAGE_CATALOG`
List of supported languages with metadata:
```python
from dicitonary_parser import LANGUAGE_CATALOG

for lang in LANGUAGE_CATALOG:
    print(f"{lang['code']}: {lang['name']}")
```

#### `PDF_LANGUAGE_MAP`
Mapping from PDF filename to language code.

## Import Examples

### Import Everything You Need
```python
from dicitonary_parser import (
    DictionaryEntry,
    parse_pdf_entries,
    discover_pdfs,
    LANGUAGE_CATALOG,
)
```

### Import Specific Functions
```python
from dicitonary_parser import parse_pdf_entries
from pathlib import Path

entries, _ = parse_pdf_entries(Path("dict.pdf"), "okr")
```

### Create an Entry Programmatically
```python
from dicitonary_parser import DictionaryEntry

entry = DictionaryEntry(
    id=1,
    languageCode="okr",
    word="aba",
    pos="n",
    category="okr",
    definitions=["father"],
    usage=["Aba mi - my father"],
    etymology="[Original language]",
    crossReferences=["papa"]
)
```

## Integration in Another Project

### Step 1: Copy the Module
Copy the `dicitonary_parser/` directory to your project.

### Step 2: Install Dependencies
```bash
pip install pypdf
```

### Step 3: Import and Use
```python
from dicitonary_parser import parse_pdf_entries, DictionaryEntry
from pathlib import Path

# Now use in your code
pdf_path = Path("dictionary.pdf")
entries, _ = parse_pdf_entries(pdf_path, "okr")
```

### Alternative: Install as Package
```bash
# From the dictionary parser directory
pip install -e .

# Then import from anywhere
from dicitonary_parser import parse_pdf_entries
```

## Features

✅ **Per-Dictionary Parsing**: Each dictionary generates its own JSON file  
✅ **Automatic Deduplication**: Duplicate entries within a dictionary are merged  
✅ **Error Handling**: Gracefully handles corrupt or unreadable PDFs  
✅ **Comprehensive Logging**: Debug and monitor parsing with configurable logging  
✅ **Reusable Library**: Import and use in any Python project  
✅ **CLI Tool**: Run from command line without coding  

## Command Line Reference

```bash
python -m dicitonary_parser [OPTIONS]

Options:
  --input-dir DIR          Directory with PDFs (default: current directory)
  --output-dir DIR         Output directory (default: current directory)
  --languages-output FILE  Path for languages.json (default: languages.json)
  --verbose, -v            Enable debug logging
  --help                   Show help message
```

## Output Format

Each dictionary generates a JSON file with entries:

```json
[
  {
    "id": 1,
    "languageCode": "okr",
    "word": "aba",
    "pos": "n",
    "category": "okr",
    "definitions": ["father", "paternal figure"],
    "usage": ["usage example"],
    "etymology": "[Okrika origin]",
    "crossReferences": ["papa", "paternal"]
  },
  ...
]
```

## Troubleshooting

### Import Error: `ModuleNotFoundError: No module named 'dicitonary_parser'`

Make sure you're running from the correct directory:
```bash
cd /path/to/dicitonary_parser
python3 -c "from dicitonary_parser import DictionaryEntry"
```

Or install the package:
```bash
pip install -e .
```

### PDF Parsing Issues

Enable verbose logging to see what's happening:
```python
import logging
logging.basicConfig(level=logging.DEBUG)

from dicitonary_parser import parse_pdf_entries
entries, _ = parse_pdf_entries(pdf_path, "okr")
```

Or use the CLI:
```bash
python -m dicitonary_parser --verbose
```
