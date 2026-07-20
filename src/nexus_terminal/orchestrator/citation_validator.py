"""
Citation Validator - Validates verbatim numerical accuracy and citation tag coverage per rules.md §3.
"""

import re
from typing import List, Dict, Any, Tuple
from ..types import ToolTag, ToolResponseEnvelope

CITATION_TAG_REGEX = re.compile(r"\[(get_price_history|get_fundamentals|get_shareholding|resolve_peers|get_sector_news|scan_red_flags|compute_scorecard)(?:,[^\]]+)?\]")
NUMBER_REGEX = re.compile(r"\b\d+(?:\.\d+)?%?\b")

# Structural integers commonly present in section headings and metric names
ALLOWED_STRUCTURAL_NUMBERS = {"1", "2", "3", "50", "200", "52", "10"}

class CitationValidator:
    @staticmethod
    def extract_citations(text: str) -> List[str]:
        return CITATION_TAG_REGEX.findall(text)

    @staticmethod
    def validate_text(text: str, audit_log: List[ToolResponseEnvelope]) -> Tuple[bool, List[str]]:
        errors = []
        
        # 1. Check bullet sentences start with '-' and end with citation tags
        lines = [line.strip() for line in text.split("\n") if line.strip().startswith("-")]
        for line in lines:
            if not CITATION_TAG_REGEX.search(line):
                errors.append(f"Bullet missing mandatory citation tag: '{line}'")

        # 2. Extract logged numbers from tool responses for exact verbatim matching
        logged_numbers = set(ALLOWED_STRUCTURAL_NUMBERS)
        for envelope in audit_log:
            data = envelope.data
            CitationValidator._collect_numbers(data, logged_numbers)

        # 3. Check numbers in draft text against logged numbers
        found_numbers = NUMBER_REGEX.findall(text)
        for num_str in found_numbers:
            clean_num = num_str.rstrip("%")
            if clean_num not in logged_numbers:
                # Check float tolerance representation
                try:
                    num_val = float(clean_num)
                    matched = False
                    for logged_str in logged_numbers:
                        try:
                            if abs(float(logged_str) - num_val) < 0.0001:
                                matched = True
                                break
                        except ValueError:
                            continue
                    if not matched:
                        errors.append(f"Unverified or unlogged number '{num_str}' found in prose output.")
                except ValueError:
                    pass

        is_valid = len(errors) == 0
        return is_valid, errors

    @staticmethod
    def _collect_numbers(val: Any, num_set: set):
        if isinstance(val, (int, float)):
            num_set.add(str(val))
            num_set.add(f"{val:.2f}")
            num_set.add(f"{val:.1f}")
        elif isinstance(val, str):
            for n in NUMBER_REGEX.findall(val):
                num_set.add(n.rstrip("%"))
        elif isinstance(val, dict):
            for k, v in val.items():
                CitationValidator._collect_numbers(v, num_set)
        elif isinstance(val, list):
            for item in val:
                CitationValidator._collect_numbers(item, num_set)
