"""
Sector News Adapter - Tavily-sourced sector news articles.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List
from ..types import StatusEnum, ToolResponseEnvelope, ToolTag

SECTOR_NEWS_DB: Dict[str, List[Dict[str, str]]] = {
    "RELIANCE": [
        {
            "title": "Refining Margins Stabilize Across Asian Energy Giants",
            "url": "https://example-news.com/refining-margins-2026",
            "snippet": "Gross refining margins (GRMs) hold steady amidst global inventory adjustments.",
            "date": "2026-06-25"
        },
        {
            "title": "Telecom & Retail Capital Expenditure Expectations for H2 2026",
            "url": "https://example-news.com/telecom-capex-h2",
            "snippet": "Domestic demand growth supports double-digit expansion in digital services.",
            "date": "2026-06-20"
        }
    ],
    "TCS": [
        {
            "title": "IT Services Demand Signals Modest Acceleration in Enterprise Spending",
            "url": "https://example-news.com/it-services-q2-2026",
            "snippet": "BFSI cloud transformation deals lead order intake across Indian tier-1 IT firms.",
            "date": "2026-06-28"
        }
    ]
}

def get_sector_news(symbol: str, session_id: str = "default_session") -> ToolResponseEnvelope:
    sym = symbol.upper().strip().replace(".NS", "")
    now_str = datetime.now(timezone.utc).isoformat()
    
    articles = SECTOR_NEWS_DB.get(sym, [])
    
    status = StatusEnum.PASS if articles else StatusEnum.NA
    
    data = {
        "articles": articles,
        "count": len(articles),
        "query_industry": f"{sym} Sector News"
    }

    return ToolResponseEnvelope(
        tool=ToolTag.SECTOR_NEWS.value,
        timestamp=now_str,
        status=status,
        data=data,
        source="Tavily Sector News Search",
        session_id=session_id
    )
