"""
Scorecard Engine - Deterministic weighted sub-scores and overall score (0 - 10).
"""

from datetime import datetime, timezone
from typing import Dict, Any
from ..types import StatusEnum, ToolResponseEnvelope, ToolTag

def compute_scorecard(
    symbol: str,
    fundamentals_data: Dict[str, Any],
    price_data: Dict[str, Any],
    red_flag_data: Dict[str, Any],
    session_id: str = "default_session"
) -> ToolResponseEnvelope:
    now_str = datetime.now(timezone.utc).isoformat()

    # 1. Valuation Sub-score (0 to 10) based on PE ratio
    pe = fundamentals_data.get("pe_ratio", 20.0)
    if pe <= 15.0:
        val_score = 9.0
    elif pe <= 25.0:
        val_score = 7.0
    elif pe <= 35.0:
        val_score = 5.0
    else:
        val_score = 3.0

    # 2. Growth Sub-score (0 to 10) based on 3-year sales/PAT CAGR
    sales_cagr = fundamentals_data.get("sales_cagr_3yr_pct", 10.0)
    pat_cagr = fundamentals_data.get("pat_cagr_3yr_pct", 10.0)
    avg_cagr = (sales_cagr + pat_cagr) / 2.0
    if avg_cagr >= 15.0:
        growth_score = 9.0
    elif avg_cagr >= 10.0:
        growth_score = 7.5
    elif avg_cagr >= 5.0:
        growth_score = 5.5
    else:
        growth_score = 3.0

    # 3. Financial Health & Quality Sub-score (0 to 10) based on ROE & D/E & OCF/PAT
    roe = fundamentals_data.get("roe_pct", 15.0)
    de = fundamentals_data.get("debt_to_equity", 0.5)
    health_base = 5.0
    if roe > 20.0:
        health_base += 2.5
    elif roe > 12.0:
        health_base += 1.5

    if de < 0.5:
        health_base += 2.5
    elif de < 1.0:
        health_base += 1.0

    health_score = min(10.0, max(0.0, health_base))

    # 4. Momentum Sub-score (0 to 10) based on price position vs DMAs
    close_p = price_data.get("close", 1000.0)
    dma50 = price_data.get("dma_50", 980.0)
    dma200 = price_data.get("dma_200", 920.0)
    
    if close_p > dma50 and dma50 > dma200:
        mom_score = 8.5
    elif close_p > dma200:
        mom_score = 6.5
    else:
        mom_score = 4.0

    # Red flag penalty deduction
    fail_count = red_flag_data.get("fail_count", 0)
    warn_count = red_flag_data.get("warn_count", 0)
    penalty = (fail_count * 2.0) + (warn_count * 0.5)

    # Weighted composite score
    raw_composite = (val_score * 0.25) + (growth_score * 0.25) + (health_score * 0.30) + (mom_score * 0.20) - penalty
    final_score = round(min(10.0, max(0.0, raw_composite)), 1)

    data = {
        "symbol": symbol.upper(),
        "final_score": final_score,
        "sub_scores": {
            "valuation": val_score,
            "growth": growth_score,
            "financial_health": health_score,
            "momentum": mom_score
        },
        "penalties_applied": penalty,
        "as_of_timestamp": now_str
    }

    return ToolResponseEnvelope(
        tool=ToolTag.COMPUTE_SCORECARD.value,
        timestamp=now_str,
        status=StatusEnum.PASS,
        data=data,
        source="Deterministic Weighted Scorecard Engine v1.0",
        session_id=session_id
    )
