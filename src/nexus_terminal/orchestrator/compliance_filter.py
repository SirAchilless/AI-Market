"""
Compliance Filter - Server-side SEBI advisory term blocklist per requirements.md §3.4.
"""

import re
from typing import List, Tuple
from ..types import FORBIDDEN_COMPLIANCE_TERMS

class ComplianceFilter:
    @staticmethod
    def inspect(text: str) -> Tuple[bool, List[str]]:
        violations = []
        text_lower = text.lower()

        for term in FORBIDDEN_COMPLIANCE_TERMS:
            pattern = r"\b" + re.escape(term) + r"\b"
            if re.search(pattern, text_lower):
                violations.append(term)

        is_compliant = len(violations) == 0
        return is_compliant, violations
