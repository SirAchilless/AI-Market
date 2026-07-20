"""
Tool Router - Dispatches tool requests to data adapters and rule engines while maintaining audit trail.
"""

from typing import Dict, Any, List
from ..types import ToolTag, ToolResponseEnvelope
from ..adapters.market_data import get_price_history
from ..adapters.fundamentals import get_fundamentals
from ..adapters.shareholding import get_shareholding
from ..adapters.peer_resolver import resolve_peers
from ..adapters.sector_news import get_sector_news
from ..engines.red_flags import scan_red_flags
from ..engines.scorecard import compute_scorecard

class ToolRouter:
    def __init__(self):
        self.audit_log: Dict[str, List[ToolResponseEnvelope]] = {}

    def dispatch(self, tool_name: str, symbol: str, session_id: str = "default_session", kwargs: Dict[str, Any] = None) -> ToolResponseEnvelope:
        if kwargs is None:
            kwargs = {}

        if tool_name == ToolTag.PRICE_HISTORY.value or tool_name == "get_price_history":
            envelope = get_price_history(symbol, session_id)
        elif tool_name == ToolTag.FUNDAMENTALS.value or tool_name == "get_fundamentals":
            envelope = get_fundamentals(symbol, session_id)
        elif tool_name == ToolTag.SHAREHOLDING.value or tool_name == "get_shareholding":
            envelope = get_shareholding(symbol, session_id)
        elif tool_name == ToolTag.RESOLVE_PEERS.value or tool_name == "resolve_peers":
            envelope = resolve_peers(symbol, session_id)
        elif tool_name == ToolTag.SECTOR_NEWS.value or tool_name == "get_sector_news":
            envelope = get_sector_news(symbol, session_id)
        elif tool_name == ToolTag.SCAN_RED_FLAGS.value or tool_name == "scan_red_flags":
            # Requires prior tool outputs
            fund = kwargs.get("fundamentals", {})
            share = kwargs.get("shareholding", {})
            price = kwargs.get("price_data", {})
            envelope = scan_red_flags(symbol, fund, share, price, session_id)
        elif tool_name == ToolTag.COMPUTE_SCORECARD.value or tool_name == "compute_scorecard":
            fund = kwargs.get("fundamentals", {})
            price = kwargs.get("price_data", {})
            flags = kwargs.get("red_flags", {})
            envelope = compute_scorecard(symbol, fund, price, flags, session_id)
        else:
            raise ValueError(f"Unknown or unsupported tool name: {tool_name}")

        # Persist to audit log
        if session_id not in self.audit_log:
            self.audit_log[session_id] = []
        self.audit_log[session_id].append(envelope)

        return envelope

    def get_session_audit_log(self, session_id: str) -> List[ToolResponseEnvelope]:
        return self.audit_log.get(session_id, [])
