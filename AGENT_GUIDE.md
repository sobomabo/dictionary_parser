"""Guide: How AI Agents Can Use the Dictionary Parser Module

This document outlines practical ways Claude or other AI agents can leverage
the dictionary parser module for various tasks.
"""

# ============================================================================
# 1. DATA EXTRACTION & PROCESSING PIPELINE
# ============================================================================

"""
An agent could create a data extraction pipeline to process dictionaries
and prepare data for downstream applications.
"""

from pathlib import Path
from dicitonary_parser import parse_pdf_entries, discover_pdfs, LANGUAGE_CATALOG
import json

def extract_and_augment_dictionary_data():
    """Extract dictionary data and augment with additional metadata."""
    
    all_data = {}
    
    for pdf_path in discover_pdfs(Path(".")):
        lang_code = next(
            (lang["code"] for lang in LANGUAGE_CATALOG if lang["sourcePdf"] == pdf_path.name),
            "unknown"
        )
        
        entries, _ = parse_pdf_entries(pdf_path, lang_code)
        
        # Augment with metadata
        all_data[lang_code] = {
            "language": next(l["name"] for l in LANGUAGE_CATALOG if l["code"] == lang_code),
            "total_entries": len(entries),
            "entries": [
                {
                    "word": e.word,
                    "pos": e.pos,
                    "definitions": e.definitions,
                    "has_etymology": e.etymology is not None,
                    "has_cross_refs": e.crossReferences is not None,
                }
                for e in entries
            ]
        }
    
    return all_data


# ============================================================================
# 2. SEMANTIC SEARCH & RETRIEVAL
# ============================================================================

"""
An agent could build a semantic search system by loading dictionary data
and creating embeddings or inverted indices.
"""

def build_word_search_index():
    """Build a searchable index of all dictionary words."""
    
    index = {}
    
    for pdf_path in discover_pdfs(Path(".")):
        lang_code = next(
            (lang["code"] for lang in LANGUAGE_CATALOG if lang["sourcePdf"] == pdf_path.name),
            "unknown"
        )
        
        entries, _ = parse_pdf_entries(pdf_path, lang_code)
        
        for entry in entries:
            # Create searchable index
            key = f"{entry.word.lower()}_{lang_code}"
            index[key] = {
                "word": entry.word,
                "language": lang_code,
                "definitions": entry.definitions,
                "pos": entry.pos,
                "cross_refs": entry.crossReferences or [],
            }
    
    return index


def search_dictionary(index, query: str, language: str = None):
    """Search the dictionary index."""
    query_lower = query.lower()
    results = []
    
    for key, entry in index.items():
        if language and not key.endswith(f"_{language}"):
            continue
        
        # Match by word
        if query_lower in entry["word"].lower():
            results.append(entry)
        # Match by definition
        elif any(query_lower in d.lower() for d in entry["definitions"]):
            results.append(entry)
    
    return results


# ============================================================================
# 3. NLP & TEXT ANALYSIS
# ============================================================================

"""
An agent could use the dictionary data for natural language processing tasks.
"""

def analyze_language_patterns():
    """Analyze patterns in dictionary entries."""
    
    from collections import Counter
    
    stats = {}
    
    for pdf_path in discover_pdfs(Path(".")):
        lang_code = next(
            (lang["code"] for lang in LANGUAGE_CATALOG if lang["sourcePdf"] == pdf_path.name),
            "unknown"
        )
        
        entries, _ = parse_pdf_entries(pdf_path, lang_code)
        
        # Collect statistics
        pos_distribution = Counter(e.pos for e in entries)
        avg_definitions = sum(len(e.definitions) for e in entries) / len(entries)
        entries_with_etymology = sum(1 for e in entries if e.etymology)
        entries_with_refs = sum(1 for e in entries if e.crossReferences)
        
        stats[lang_code] = {
            "total_entries": len(entries),
            "unique_pos": dict(pos_distribution),
            "avg_definitions_per_entry": round(avg_definitions, 2),
            "entries_with_etymology": entries_with_etymology,
            "entries_with_crossreferences": entries_with_refs,
            "avg_word_length": round(sum(len(e.word) for e in entries) / len(entries), 2),
        }
    
    return stats


# ============================================================================
# 4. MACHINE LEARNING DATA PREPARATION
# ============================================================================

"""
An agent could prepare dictionary data for training ML models.
"""

def prepare_ml_dataset(output_file: str = "ml_dataset.jsonl"):
    """Prepare training data for ML models (e.g., word embeddings, POS tagging)."""
    
    with open(output_file, "w", encoding="utf-8") as f:
        for pdf_path in discover_pdfs(Path(".")):
            lang_code = next(
                (lang["code"] for lang in LANGUAGE_CATALOG if lang["sourcePdf"] == pdf_path.name),
                "unknown"
            )
            
            entries, _ = parse_pdf_entries(pdf_path, lang_code)
            
            for entry in entries:
                # Create examples for ML training
                example = {
                    "text": entry.word,
                    "language": lang_code,
                    "pos": entry.pos,
                    "definition": entry.definitions[0] if entry.definitions else "",
                    "num_definitions": len(entry.definitions),
                    "has_etymology": entry.etymology is not None,
                    "has_cross_refs": entry.crossReferences is not None,
                }
                f.write(json.dumps(example) + "\n")
    
    print(f"ML dataset written to {output_file}")


# ============================================================================
# 5. KNOWLEDGE BASE / INFORMATION RETRIEVAL
# ============================================================================

"""
An agent could build a knowledge base for question-answering systems.
"""

class DictionaryKnowledgeBase:
    """Simple knowledge base built from dictionary data."""
    
    def __init__(self):
        self.entries = {}
        self.definitions_index = {}
        self._build()
    
    def _build(self):
        """Build the knowledge base from all dictionaries."""
        for pdf_path in discover_pdfs(Path(".")):
            lang_code = next(
                (lang["code"] for lang in LANGUAGE_CATALOG if lang["sourcePdf"] == pdf_path.name),
                "unknown"
            )
            
            entries, _ = parse_pdf_entries(pdf_path, lang_code)
            
            for entry in entries:
                key = f"{entry.word}_{lang_code}"
                self.entries[key] = entry
                
                # Index definitions for searching
                for i, defn in enumerate(entry.definitions):
                    self.definitions_index.setdefault(defn.lower(), []).append((key, i))
    
    def lookup_word(self, word: str, language: str = None):
        """Look up a word in the knowledge base."""
        if language:
            key = f"{word}_{language}"
            return self.entries.get(key)
        else:
            # Return all matches across languages
            matches = []
            for key, entry in self.entries.items():
                if entry.word.lower() == word.lower():
                    matches.append(entry)
            return matches
    
    def search_definition(self, query: str):
        """Search by definition."""
        results = []
        query_lower = query.lower()
        
        for definition, matches in self.definitions_index.items():
            if query_lower in definition:
                for key, idx in matches:
                    results.append({
                        "entry": self.entries[key],
                        "definition": definition
                    })
        
        return results[:10]  # Limit to 10 results


# ============================================================================
# 6. DATA QUALITY & VALIDATION
# ============================================================================

"""
An agent could validate and assess data quality of parsed dictionaries.
"""

def validate_dictionary_data():
    """Validate parsed dictionary data for quality issues."""
    
    issues = {}
    
    for pdf_path in discover_pdfs(Path(".")):
        lang_code = next(
            (lang["code"] for lang in LANGUAGE_CATALOG if lang["sourcePdf"] == pdf_path.name),
            "unknown"
        )
        
        entries, _ = parse_pdf_entries(pdf_path, lang_code)
        lang_issues = {
            "empty_definitions": 0,
            "missing_pos": 0,
            "very_short_words": 0,
            "very_long_definitions": 0,
            "entries_without_etymology": 0,
        }
        
        for entry in entries:
            if not entry.definitions or all(len(d.strip()) == 0 for d in entry.definitions):
                lang_issues["empty_definitions"] += 1
            if not entry.pos or entry.pos == "unknown":
                lang_issues["missing_pos"] += 1
            if len(entry.word) < 2:
                lang_issues["very_short_words"] += 1
            if any(len(d) > 500 for d in entry.definitions):
                lang_issues["very_long_definitions"] += 1
            if not entry.etymology:
                lang_issues["entries_without_etymology"] += 1
        
        issues[lang_code] = lang_issues
    
    return issues


# ============================================================================
# 7. COMPARISON & BILINGUAL ANALYSIS
# ============================================================================

"""
An agent could compare entries across dictionaries to find translations
or similar concepts.
"""

def find_similar_entries():
    """Find similar entries across different language dictionaries."""
    
    all_entries = {}
    
    for pdf_path in discover_pdfs(Path(".")):
        lang_code = next(
            (lang["code"] for lang in LANGUAGE_CATALOG if lang["sourcePdf"] == pdf_path.name),
            "unknown"
        )
        
        entries, _ = parse_pdf_entries(pdf_path, lang_code)
        all_entries[lang_code] = {e.word: e for e in entries}
    
    # Example: Find words that might have similar meanings
    similarities = {}
    
    for lang1 in all_entries:
        for lang2 in all_entries:
            if lang1 >= lang2:  # Avoid duplicates
                continue
            
            for word1, entry1 in all_entries[lang1].items():
                for word2, entry2 in all_entries[lang2].items():
                    # Simple heuristic: similar POS and some definition overlap
                    if entry1.pos == entry2.pos:
                        def1_words = set(" ".join(entry1.definitions).lower().split())
                        def2_words = set(" ".join(entry2.definitions).lower().split())
                        overlap = len(def1_words & def2_words)
                        
                        if overlap > 2:  # Significant overlap
                            key = f"{lang1}-{lang2}"
                            if key not in similarities:
                                similarities[key] = []
                            similarities[key].append({
                                "word1": word1,
                                "word2": word2,
                                "overlap_score": overlap,
                            })
    
    return similarities


# ============================================================================
# 8. CUSTOM FILTERING & TRANSFORMATION
# ============================================================================

"""
An agent could filter, transform, and reorganize dictionary data
for specific use cases.
"""

def filter_and_export_by_criteria(criteria_func, output_file: str):
    """Filter entries by custom criteria and export."""
    
    filtered_data = []
    
    for pdf_path in discover_pdfs(Path(".")):
        lang_code = next(
            (lang["code"] for lang in LANGUAGE_CATALOG if lang["sourcePdf"] == pdf_path.name),
            "unknown"
        )
        
        entries, _ = parse_pdf_entries(pdf_path, lang_code)
        
        for entry in entries:
            if criteria_func(entry):
                filtered_data.append(entry)
    
    # Export
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(
            [
                {
                    "word": e.word,
                    "pos": e.pos,
                    "definitions": e.definitions,
                    "language": e.languageCode,
                    "has_etymology": e.etymology is not None,
                }
                for e in filtered_data
            ],
            f,
            ensure_ascii=False,
            indent=2,
        )
    
    print(f"Exported {len(filtered_data)} entries to {output_file}")
    return filtered_data


# Example criteria functions
def nouns_only(entry):
    """Filter for nouns."""
    return entry.pos.lower().startswith("n")


def entries_with_cross_refs(entry):
    """Filter for entries with cross-references."""
    return entry.crossReferences is not None and len(entry.crossReferences) > 0


def long_definitions(entry):
    """Filter for entries with multiple definitions."""
    return len(entry.definitions) > 2


# ============================================================================
# PRACTICAL USAGE EXAMPLES FOR AGENTS
# ============================================================================

if __name__ == "__main__":
    # Example 1: Build search index
    print("=== Building Search Index ===")
    search_index = build_word_search_index()
    print(f"Index size: {len(search_index)} entries")
    
    # Example 2: Search
    print("\n=== Searching Dictionary ===")
    results = search_dictionary(search_index, "father")
    print(f"Found {len(results)} results for 'father'")
    for r in results[:3]:
        print(f"  {r['word']}: {r['definitions'][0]}")
    
    # Example 3: Analyze patterns
    print("\n=== Language Statistics ===")
    stats = analyze_language_patterns()
    for lang, data in stats.items():
        print(f"{lang}: {data['total_entries']} entries, "
              f"{data['avg_definitions_per_entry']} avg definitions")
    
    # Example 4: Validate data
    print("\n=== Data Quality ===")
    issues = validate_dictionary_data()
    for lang, lang_issues in issues.items():
        print(f"{lang}: {lang_issues}")
    
    # Example 5: Export filtered data
    print("\n=== Exporting Nouns Only ===")
    filter_and_export_by_criteria(nouns_only, "nouns_only.json")
    
    # Example 6: Knowledge Base
    print("\n=== Knowledge Base Lookup ===")
    kb = DictionaryKnowledgeBase()
    word_matches = kb.lookup_word("aba")
    print(f"Found {len(word_matches) if isinstance(word_matches, list) else 1} match(es) for 'aba'")
