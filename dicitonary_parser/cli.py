"""Command-line interface for the dictionary parser."""

import argparse
import json
import logging
from dataclasses import asdict
from pathlib import Path

from .config import LANGUAGE_CATALOG, PDF_LANGUAGE_MAP
from .parser import DictionaryEntry, discover_pdfs, parse_pdf_entries

logger = logging.getLogger(__name__)


def main() -> None:
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description="Parse dictionary PDFs into individual DictionaryEntry JSON files.",
        prog="dicitonary-parser",
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path("."),
        help="Directory containing dictionary PDFs (default: current directory).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("."),
        help="Directory for output JSON files (default: current directory).",
    )
    parser.add_argument(
        "--languages-output",
        type=Path,
        default=Path("languages.json"),
        help="Output JSON path for Language[] metadata (default: languages.json).",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging.",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    # Validate input directory exists
    if not args.input_dir.exists():
        logger.error(f"Input directory does not exist: {args.input_dir}")
        logger.error("Please create the directory or specify a valid path with --input-dir")
        return
    
    if not args.input_dir.is_dir():
        logger.error(f"Path is not a directory: {args.input_dir}")
        return
    
    # Validate output directory exists (create if needed)
    if not args.output_dir.exists():
        try:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created output directory: {args.output_dir}")
        except Exception as e:
            logger.error(f"Failed to create output directory {args.output_dir}: {e}")
            return

    try:
        pdf_files = list(discover_pdfs(args.input_dir))
        
        if not pdf_files:
            logger.warning(f"No PDF files found in {args.input_dir}")
            logger.info("Expected PDF files:")
            for lang in LANGUAGE_CATALOG:
                logger.info(f"  - {lang['sourcePdf']} ({lang['name']})")
            return
        
        logger.info(f"Found {len(pdf_files)} PDF file(s) to process")
        processed_count = 0
        
        for pdf_path in pdf_files:
            language_code = PDF_LANGUAGE_MAP.get(pdf_path.name, "unknown")
            
            try:
                entries, _ = parse_pdf_entries(pdf_path, language_code, 1)

                if not entries:
                    logger.warning(f"{pdf_path.name}: no entries parsed")
                    continue
                
                # Write individual dictionary file
                output_filename = f"{language_code}_entries.json"
                output_path = args.output_dir / output_filename
                try:
                    with output_path.open("w", encoding="utf-8") as f:
                        json.dump(
                            [asdict(entry) for entry in entries],
                            f,
                            ensure_ascii=False,
                            indent=2,
                        )
                    logger.info(
                        f"{pdf_path.name}: parsed and wrote {len(entries)} entries to {output_filename}"
                    )
                    processed_count += 1
                except Exception as e:
                    logger.error(f"Failed to write entries to {output_path}: {e}")
                    continue
            except Exception as e:
                logger.error(f"Failed to parse {pdf_path.name}: {e}")
                continue

        # Write languages metadata
        languages = [
            {
                "id": lang["id"],
                "code": lang["code"],
                "name": lang["name"],
                "nativeName": lang["nativeName"],
                "description": lang["description"],
            }
            for lang in LANGUAGE_CATALOG
        ]
        try:
            with args.languages_output.open("w", encoding="utf-8") as f:
                json.dump(languages, f, ensure_ascii=False, indent=2)
            logger.info(f"Wrote {len(languages)} languages to {args.languages_output}")
        except Exception as e:
            logger.error(f"Failed to write languages to {args.languages_output}: {e}")
        
        if processed_count > 0:
            logger.info(f"Successfully processed {processed_count} dictionary/ies")
        else:
            logger.warning("No dictionaries were successfully processed")
            
    except Exception as e:
        logger.error(f"Unexpected error during parsing: {e}")
        raise


if __name__ == "__main__":
    main()
