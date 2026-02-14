# Place Dictionary PDFs Here

This directory is where the dictionary PDF files should be placed for parsing.

## Supported Dictionaries

Place the following PDF files in this directory:

- `Kirike_Okrika_dictionary.pdf` - Kirike (Okrika) dictionary
- `Ibani_Dictionary.pdf` - Ibani (Bonny) dictionary  
- `Dictionary_of_Kolokuma_Izon.pdf` - Kolokuma Izon dictionary
- `Kalabari_Dictionary.pdf` - Kalabari dictionary

## Usage

Once you've placed the PDF files here, run:

```bash
# From the parent directory
python -m dicitonary_parser --input-dir pdfs --output-dir output
```

Or from within this directory:

```bash
python -m dicitonary_parser
```

The parser will:
1. Auto-detect available PDFs
2. Parse each dictionary separately
3. Generate `{language_code}_entries.json` files
4. Create a `languages.json` metadata file

## Notes

- PDF files are NOT tracked in git (see .gitignore)
- The parser handles missing PDFs gracefully and will only process available files
- Each PDF is parsed independently with deduplication within that dictionary
