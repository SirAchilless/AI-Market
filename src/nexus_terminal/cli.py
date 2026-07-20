"""
NEXUS Terminal CLI Runner - Command line interface for equity research.
"""

import sys
import argparse
from .agent.agent import NexusAnalysisAgent

def main():
    parser = argparse.ArgumentParser(description="NEXUS Terminal Equity Analysis Runner")
    parser.add_argument("symbol", nargs="?", default="RELIANCE", help="NSE Stock Symbol (e.g., RELIANCE, TCS, INFY)")
    args = parser.parse_args()

    agent = NexusAnalysisAgent()
    print(f"\n[NEXUS Terminal] Initiating Live Stock Session for {args.symbol.upper()}...\n")
    result = agent.analyze_symbol(args.symbol)

    print("================================================================================")
    print(result["report_markdown"])
    print("================================================================================")
    print(f"\nSequence Gatekeeper Valid: {result['sequence_valid']}")
    print(f"Compliance Filter Valid:   {result['compliance_valid']}")
    print(f"Citation Validator Valid:  {result['citation_valid']}")

if __name__ == "__main__":
    main()
