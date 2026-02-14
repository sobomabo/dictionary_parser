"""Example usage of the dictionary parser module in another project."""

from pathlib import Path
from dicitonary_parser import (
    DictionaryEntry,
    parse_pdf_entries,
    discover_pdfs,
    LANGUAGE_CATALOG,
)


def example_1_parse_single_pdf():
    """Example 1: Parse a single PDF file."""
    print("=== Example 1: Parse a single PDF ===")
    
    pdf_path = Path("Kirike_Okrika_dictionary.pdf")
    if pdf_path.exists():
        entries, next_id = parse_pdf_entries(pdf_path, language_code="okr")
        print(f"Parsed {len(entries)} entries")
        
        # Show first 3 entries
        for entry in entries[:3]:
            print(f"  {entry.word} ({entry.pos}): {entry.definitions[0]}")


def example_2_parse_all_pdfs():
    """Example 2: Parse all PDFs in a directory."""
    print("\n=== Example 2: Parse all PDFs ===")
    
    for pdf_path in discover_pdfs(Path(".")):
        language_code = "unknown"
        for lang in LANGUAGE_CATALOG:
            if lang["sourcePdf"] == pdf_path.name:
                language_code = lang["code"]
                break
        
        entries, _ = parse_pdf_entries(pdf_path, language_code)
        print(f"{pdf_path.name}: {len(entries)} entries")


def example_3_access_language_catalog():
    """Example 3: Access language catalog."""
    print("\n=== Example 3: Language Catalog ===")
    
    for lang in LANGUAGE_CATALOG:
        print(f"\nLanguage: {lang['name']} ({lang['nativeName']})")
        print(f"  Code: {lang['code']}")
        print(f"  Description: {lang['description']}")


def example_4_create_entry_programmatically():
    """Example 4: Create a dictionary entry programmatically."""
    print("\n=== Example 4: Create Entry ===")
    
    entry = DictionaryEntry(
        id=100,
        languageCode="okr",
        word="example",
        pos="n",
        category="okr",
        definitions=["a thing characteristic of its kind", "an instance illustrating a rule"],
        usage=["This is an example of good practice"],
        etymology="[from Latin exemplum]",
        crossReferences=["illustration", "sample"],
    )
    
    print(f"Created entry: {entry.word}")
    print(f"  POS: {entry.pos}")
    print(f"  Definitions: {entry.definitions}")
    print(f"  Etymology: {entry.etymology}")
    print(f"  Cross-references: {entry.crossReferences}")


if __name__ == "__main__":
    example_1_parse_single_pdf()
    example_2_parse_all_pdfs()
    example_3_access_language_catalog()
    example_4_create_entry_programmatically()
