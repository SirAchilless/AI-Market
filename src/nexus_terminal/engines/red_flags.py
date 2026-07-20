"""
Red Flag Scanner Engine - Deterministic diagnostic checks (PASS / WARN / FAIL / NA).
"""

from datetime import datetime, timezone
from typing import Dict, Any, List
from ..types import StatusEnum, ToolResponseEnvelope, ToolTag

def scan_red_flags(
    symbol: str,
    fundamentals_data: Dict[str, Any],
    shareholding_data: Dict[str, Any],
    price_data: Dict[str, Any],
    session_id: str = "default_session"
) -> ToolResponseEnvelope:
    now_str = datetime.now(timezone.utc).isoformat()
    
    checks: List[Dict[str, Any]] = []

    # Check 1: Promoter Pledge
    pledge = shareholding_data.get("promoter_pledge_pct")
    if pledge is None:
        checks.append({
            "check": "Promoter Pledge Ratio",
            "status": StatusEnum.NA.value,
            "metric_value": "not available",
            "explanation": "Promoter pledge percentage data is not available."
        })
    elif pledge > 50.0:
        checks.append({
            "check": "Promoter Pledge Ratio",
            "status": StatusEnum.FAIL.value,
            "metric_value": f"{pledge}%",
            "explanation": f"High promoter pledge ratio of {pledge}% (>50% threshold)."
        })
    elif pledge > 25.0:
        checks.append({
            "check": "Promoter Pledge Ratio",
            "status": StatusEnum.WARN.value,
            "metric_value": f"{pledge}%",
            "explanation": f"Elevated promoter pledge ratio of {pledge}% (>25% threshold)."
        })
    else:
        checks.append({
            "check": "Promoter Pledge Ratio",
            "status": StatusEnum.PASS.value,
            "metric_value": f"{pledge}%",
            "explanation": f"Promoter pledge is low/zero at {pledge}%."
        })

    # Check 2: Debt to Equity Ratio
    de = fundamentals_data.get("debt_to_equity")
    if de is None:
        checks.append({
            "check": "Leverage (D/E Ratio)",
            "status": StatusEnum.NA.value,
            "metric_value": "not available",
            "explanation": "Debt to equity ratio data is not available."
        })
    elif de > 2.0:
        checks.append({
            "check": "Leverage (D/E Ratio)",
            "status": StatusEnum.FAIL.value,
            "metric_value": f"{de}",
            "explanation": f"High financial leverage with Debt/Equity of {de} (>2.0 threshold)."
        })
    elif de > 1.5:
        checks.append({
            "check": "Leverage (D/E Ratio)",
            "status": StatusEnum.WARN.value,
            "metric_value": f"{de}",
            "explanation": f"Moderate financial leverage with Debt/Equity of {de} (>1.5 threshold)."
        })
    else:
        checks.append({
            "check": "Leverage (D/E Ratio)",
            "status": StatusEnum.PASS.value,
            "metric_value": f"{de}",
            "explanation": f"Healthy leverage profile with Debt/Equity of {de}."
        })

    # Check 3: Cash Conversion (OCF to PAT Ratio)
    ocf_pat = fundamentals_data.get("ocf_to_pat_ratio")
    if ocf_pat is None:
        checks.append({
            "check": "Operating Cash Flow to PAT",
            "status": StatusEnum.NA.value,
            "metric_value": "not available",
            "explanation": "OCF to PAT ratio data is not available."
        })
    elif ocf_pat < 0.5:
        checks.append({
            "check": "Operating Cash Flow to PAT",
            "status": StatusEnum.FAIL.value,
            "metric_value": f"{ocf_pat}",
            "explanation": f"Poor cash flow conversion with OCF/PAT ratio of {ocf_pat} (<0.5 threshold)."
        })
    elif ocf_pat < 0.7:
        checks.append({
            "check": "Operating Cash Flow to PAT",
            "status": StatusEnum.WARN.value,
            "metric_value": f"{ocf_pat}",
            "explanation": f"Sub-par cash flow conversion with OCF/PAT ratio of {ocf_pat} (<0.7 threshold)."
        })
    else:
        checks.append({
            "check": "Operating Cash Flow to PAT",
            "status": StatusEnum.PASS.value,
            "metric_value": f"{ocf_pat}",
            "explanation": f"Strong earnings-to-cash conversion with OCF/PAT ratio of {ocf_pat}."
        })

    # Check 4: Promoter Holding Stability (QoQ Stake Delta)
    prom_change = shareholding_data.get("promoter_change_qoq_pct")
    if prom_change is None:
        checks.append({
            "check": "Promoter Stake QoQ Delta",
            "status": StatusEnum.NA.value,
            "metric_value": "not available",
            "explanation": "Promoter stake change data is not available."
        })
    elif prom_change < -2.0:
        checks.append({
            "check": "Promoter Stake QoQ Delta",
            "status": StatusEnum.WARN.value,
            "metric_value": f"{prom_change}%",
            "explanation": f"Promoter stake decreased by {prom_change}% QoQ (>2% drop threshold)."
        })
    else:
        checks.append({
            "check": "Promoter Stake QoQ Delta",
            "status": StatusEnum.PASS.value,
            "metric_value": f"{prom_change}%",
            "explanation": f"Promoter stake change stable at {prom_change}% QoQ."
        })

    # Check 5: Price Source Divergence
    if price_data.get("has_conflict"):
        divergence = price_data.get("divergence_pct", 0)
        checks.append({
            "check": "Exchange vs Data Vendor Price Conflict",
            "status": StatusEnum.CONFLICT.value,
            "metric_value": f"{divergence}% divergence",
            "explanation": f"NSE and Yahoo price divergence is {divergence}% (>1.5% conflict threshold)."
        })
    else:
        checks.append({
            "check": "Exchange vs Data Vendor Price Conflict",
            "status": StatusEnum.PASS.value,
            "metric_value": "0.0% divergence",
            "explanation": "No significant price divergence between NSE and Yahoo."
        })

    # Overall diagnostic status
    has_fail = any(c["status"] == StatusEnum.FAIL.value for c in checks)
    has_warn = any(c["status"] == StatusEnum.WARN.value for c in checks)
    has_conflict = any(c["status"] == StatusEnum.CONFLICT.value for c in checks)

    if has_fail:
        overall_status = StatusEnum.FAIL
    elif has_conflict:
        overall_status = StatusEnum.CONFLICT
    elif has_warn:
        overall_status = StatusEnum.WARN
    else:
        overall_status = StatusEnum.PASS

    data = {
        "checks": checks,
        "total_checks": len(checks),
        "pass_count": sum(1 for c in checks if c["status"] == StatusEnum.PASS.value),
        "warn_count": sum(1 for c in checks if c["status"] == StatusEnum.WARN.value),
        "fail_count": sum(1 for c in checks if c["status"] == StatusEnum.FAIL.value),
        "na_count": sum(1 for c in checks if c["status"] == StatusEnum.NA.value),
        "conflict_count": sum(1 for c in checks if c["status"] == StatusEnum.CONFLICT.value)
    }

    return ToolResponseEnvelope(
        tool=ToolTag.SCAN_RED_FLAGS.value,
        timestamp=now_str,
        status=overall_status,
        data=data,
        source="Deterministic Red Flag Scanner Engine v1.0",
        session_id=session_id
    )
