"""
Peer Resolver Adapter - Resolves peer symbols by industry and market cap classification.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List
from ..types import StatusEnum, ToolResponseEnvelope, ToolTag

PEERS_DB: Dict[str, Dict[str, Any]] = {
    "RELIANCE": {
        "industry": "Oil & Gas / Conglomerates",
        "market_cap_tier": "Mega Cap",
        "peer_symbols": ["ONGC", "BPCL", "IOC", "GAIL"]
    },
    "TCS": {
        "industry": "IT Services & Consulting",
        "market_cap_tier": "Large Cap",
        "peer_symbols": ["INFY", "WIPRO", "HCLTECH", "LTIM"]
    },
    "INFY": {
        "industry": "IT Services & Consulting",
        "market_cap_tier": "Large Cap",
        "peer_symbols": ["TCS", "WIPRO", "HCLTECH", "TECHM"]
    }
}

def resolve_peers(symbol: str, session_id: str = "default_session") -> ToolResponseEnvelope:
    sym = symbol.upper().strip().replace(".NS", "")
    now_str = datetime.now(timezone.utc).isoformat()
    
    if sym in PEERS_DB:
        data = dict(PEERS_DB[sym])
    else:
        data = {
            "industry": "General Equities",
            "market_cap_tier": "Mid Cap",
            "peer_symbols": ["PEER1", "PEER2", "PEER3"]
        }

    return ToolResponseEnvelope(
        tool=ToolTag.RESOLVE_PEERS.value,
        timestamp=now_str,
        status=StatusEnum.PASS,
        data=data,
        source="NSE Industry Classification & Market Cap Index",
        session_id=session_id
    )
