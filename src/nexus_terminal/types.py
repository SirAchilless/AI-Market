"""
Types and Schemas for NEXUS Terminal
"""

from enum import Enum
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass, field

class StatusEnum(str, Enum):
    PASS = "PASS"
    WARN = "WARN"
    FAIL = "FAIL"
    NA = "NA"
    CONFLICT = "CONFLICT"

class ToolTag(str, Enum):
    PRICE_HISTORY = "[get_price_history]"
    FUNDAMENTALS = "[get_fundamentals]"
    SHAREHOLDING = "[get_shareholding]"
    RESOLVE_PEERS = "[resolve_peers]"
    SECTOR_NEWS = "[get_sector_news]"
    SCAN_RED_FLAGS = "[scan_red_flags]"
    COMPUTE_SCORECARD = "[compute_scorecard]"

@dataclass
class ToolResponseEnvelope:
    tool: str
    timestamp: str
    status: StatusEnum
    data: Dict[str, Any]
    source: str
    session_id: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tool": self.tool,
            "timestamp": self.timestamp,
            "status": self.status.value,
            "data": self.data,
            "source": self.source,
            "session_id": self.session_id
        }

FORBIDDEN_COMPLIANCE_TERMS = [
    "recommend",
    "recommendation",
    "buy",
    "sell",
    "target price",
    "price target",
    "outperform",
    "underperform",
    "strong buy",
    "strong sell",
    "portfolio allocation",
    "accumulate",
    "multi-bagger",
    "multibagger",
]
