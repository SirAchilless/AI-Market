"""
NEXUS Analysis Agent - Generates grounded, cited research output for Indian Equities.
"""

import uuid
from typing import Dict, Any, List
from ..orchestrator.router import ToolRouter
from ..orchestrator.sequence_gatekeeper import SequenceGatekeeper
from ..orchestrator.citation_validator import CitationValidator
from ..orchestrator.compliance_filter import ComplianceFilter
from ..types import ToolTag, StatusEnum

SYSTEM_DISCLAIMER = "NEXUS Terminal provides research output, not investment advice."

class NexusAnalysisAgent:
    def __init__(self):
        self.router = ToolRouter()

    def analyze_symbol(self, symbol: str) -> Dict[str, Any]:
        session_id = f"session_{uuid.uuid4().hex[:8]}"
        sym = symbol.upper().strip().replace(".NS", "")

        # 1. Dispatch Stage 1 Required Data Tools
        p_env = self.router.dispatch("get_price_history", sym, session_id)
        f_env = self.router.dispatch("get_fundamentals", sym, session_id)
        s_env = self.router.dispatch("get_shareholding", sym, session_id)
        r_env = self.router.dispatch("resolve_peers", sym, session_id)
        n_env = self.router.dispatch("get_sector_news", sym, session_id)

        # 2. Dispatch Stage 2 Rules and Scoring Engines
        rf_env = self.router.dispatch(
            "scan_red_flags",
            sym,
            session_id,
            kwargs={
                "fundamentals": f_env.data,
                "shareholding": s_env.data,
                "price_data": p_env.data
            }
        )

        sc_env = self.router.dispatch(
            "compute_scorecard",
            sym,
            session_id,
            kwargs={
                "fundamentals": f_env.data,
                "price_data": p_env.data,
                "red_flags": rf_env.data
            }
        )

        # Audit history & sequence verification
        audit_log = self.router.get_session_audit_log(session_id)
        sequence_ok = SequenceGatekeeper.validate_tool_execution(audit_log)

        # Build Sectioned Analysis Text
        p = p_env.data
        f = f_env.data
        s = s_env.data
        r = r_env.data
        n = n_env.data
        rf = rf_env.data
        sc = sc_env.data

        lines = []

        # Header bar info
        lines.append(f"### NEXUS Terminal Stock Research: {sym}.NS")
        lines.append(f"*{SYSTEM_DISCLAIMER}*\n")

        # Section 1: Valuation
        lines.append("#### Valuation")
        lines.append(f"- Trading at P/E ratio of {f['pe_ratio']} and Price-to-Book ratio of {f['pb_ratio']} [get_fundamentals].")
        peer_list_str = ", ".join(r["peer_symbols"])
        lines.append(f"- Peer group in {r['industry']} ({r['market_cap_tier']}) includes {peer_list_str} [resolve_peers].")

        # Section 2: Growth
        lines.append("\n#### Growth")
        lines.append(f"- Delivered 3-year sales CAGR of {f['sales_cagr_3yr_pct']}% and PAT CAGR of {f['pat_cagr_3yr_pct']}% [get_fundamentals].")
        lines.append(f"- TTM Earnings Per Share (EPS) stands at {f['eps_ttm']} [get_fundamentals].")

        # Section 3: Financial Health
        lines.append("\n#### Financial Health")
        lines.append(f"- Return on Equity (ROE) is {f['roe_pct']}% and ROCE is {f['roce_pct']}% with Debt-to-Equity of {f['debt_to_equity']} [get_fundamentals].")
        lines.append(f"- Operating Cash Flow to PAT ratio stands at {f['ocf_to_pat_ratio']} [get_fundamentals].")
        lines.append(f"- Promoter ownership is {s['promoter_holding_pct']}% with {s['promoter_pledge_pct']}% pledge ratio [get_shareholding].")

        # Section 4: Momentum
        lines.append("\n#### Momentum")
        if p.get("has_conflict"):
            lines.append(f"- CONFLICT: NSE price {p['nse_price']} vs Yahoo price {p['yahoo_price']} shows divergence of {p['divergence_pct']}% [get_price_history].")
        else:
            lines.append(f"- Closing price is {p['close']} with 50-DMA at {p['dma_50']} and 200-DMA at {p['dma_200']} [get_price_history].")
        lines.append(f"- 52-week high is {p['52w_high']} and 52-week low is {p['52w_low']} [get_price_history].")

        # Section 5: Red Flags
        lines.append("\n#### Red Flags")
        for check in rf["checks"]:
            if check["status"] == StatusEnum.NA.value:
                lines.append(f"- {check['check']}: not available [scan_red_flags].")
            else:
                lines.append(f"- {check['check']} ({check['status']}): {check['explanation']} [scan_red_flags].")

        # Section 6: Sector Context
        lines.append("\n#### Sector Context")
        articles = n.get("articles", [])
        if not articles:
            lines.append("- Sector context unavailable [get_sector_news].")
        else:
            for art in articles:
                lines.append(f"- {art['title']} ({art['date']}): {art['snippet']} [get_sector_news].")

        # Final Scorecard Close
        lines.append(f"\nScorecard Verdict: {sc['final_score']} / 10 [compute_scorecard].")

        report_text = "\n".join(lines)

        # Run Compliance and Citation Validators
        compliant, compliance_errors = ComplianceFilter.inspect(report_text)
        cited, citation_errors = CitationValidator.validate_text(report_text, audit_log)

        return {
            "session_id": session_id,
            "symbol": sym,
            "sequence_valid": sequence_ok,
            "compliance_valid": compliant,
            "citation_valid": cited,
            "compliance_errors": compliance_errors,
            "citation_errors": citation_errors,
            "report_markdown": report_text,
            "scorecard_verdict": sc['final_score'],
            "audit_log": [envelope.to_dict() for envelope in audit_log]
        }
