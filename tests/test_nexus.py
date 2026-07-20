"""
Comprehensive Test Suite for NEXUS Terminal Engine
"""

import unittest
from nexus_terminal.types import StatusEnum, ToolTag, FORBIDDEN_COMPLIANCE_TERMS
from nexus_terminal.adapters.market_data import get_price_history
from nexus_terminal.adapters.fundamentals import get_fundamentals
from nexus_terminal.adapters.shareholding import get_shareholding
from nexus_terminal.adapters.peer_resolver import resolve_peers
from nexus_terminal.adapters.sector_news import get_sector_news
from nexus_terminal.engines.red_flags import scan_red_flags
from nexus_terminal.engines.scorecard import compute_scorecard
from nexus_terminal.orchestrator.sequence_gatekeeper import SequenceGatekeeper
from nexus_terminal.orchestrator.citation_validator import CitationValidator
from nexus_terminal.orchestrator.compliance_filter import ComplianceFilter
from nexus_terminal.agent.agent import NexusAnalysisAgent

class TestNexusTerminal(unittest.TestCase):

    def test_market_data_adapter(self):
        envelope = get_price_history("RELIANCE")
        self.assertEqual(envelope.tool, ToolTag.PRICE_HISTORY.value)
        self.assertIn("close", envelope.data)
        self.assertEqual(envelope.status, StatusEnum.PASS)

    def test_price_conflict_detection(self):
        # INFY in database has >1.5% divergence
        envelope = get_price_history("INFY")
        self.assertEqual(envelope.status, StatusEnum.CONFLICT)
        self.assertTrue(envelope.data["has_conflict"])

    def test_compliance_filter(self):
        compliant, terms = ComplianceFilter.inspect("This stock is a strong buy with target price 3000")
        self.assertFalse(compliant)
        self.assertIn("buy", terms)
        self.assertIn("target price", terms)

        clean, terms_clean = ComplianceFilter.inspect("Trading at PE ratio of 25.4 [get_fundamentals].")
        self.assertTrue(clean)

    def test_red_flags_scanner(self):
        fund = {"debt_to_equity": 0.38, "ocf_to_pat_ratio": 1.15}
        share = {"promoter_pledge_pct": 0.0, "promoter_change_qoq_pct": 0.0}
        price = {"has_conflict": False}
        
        flags = scan_red_flags("RELIANCE", fund, share, price)
        self.assertEqual(flags.tool, ToolTag.SCAN_RED_FLAGS.value)
        self.assertEqual(flags.status, StatusEnum.PASS)

    def test_scorecard_calculator(self):
        fund = {"pe_ratio": 25.4, "sales_cagr_3yr_pct": 14.5, "pat_cagr_3yr_pct": 12.1, "roe_pct": 9.8, "debt_to_equity": 0.38}
        price = {"close": 2850.5, "dma_50": 2810.2, "dma_200": 2720.4}
        flags = {"fail_count": 0, "warn_count": 0}

        scorecard = compute_scorecard("RELIANCE", fund, price, flags)
        self.assertEqual(scorecard.tool, ToolTag.COMPUTE_SCORECARD.value)
        self.assertGreaterEqual(scorecard.data["final_score"], 0.0)
        self.assertLessEqual(scorecard.data["final_score"], 10.0)

    def test_end_to_end_agent(self):
        agent = NexusAnalysisAgent()
        result = agent.analyze_symbol("RELIANCE")

        self.assertTrue(result["sequence_valid"])
        self.assertTrue(result["compliance_valid"])
        self.assertTrue(result["citation_valid"])
        self.assertIn("Valuation", result["report_markdown"])
        self.assertIn("Red Flags", result["report_markdown"])

if __name__ == "__main__":
    unittest.main()
