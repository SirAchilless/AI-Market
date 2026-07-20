"""
Sequence Gatekeeper - Enforces mandatory tool execution order per FR-5 and rules.md §5.
"""

from typing import List, Set
from ..types import ToolTag, ToolResponseEnvelope

STAGE_1_REQUIRED_TOOLS: Set[str] = {
    ToolTag.PRICE_HISTORY.value,
    ToolTag.FUNDAMENTALS.value,
    ToolTag.SHAREHOLDING.value,
    ToolTag.RESOLVE_PEERS.value
}

STAGE_2_REQUIRED_TOOLS: Set[str] = {
    ToolTag.SCAN_RED_FLAGS.value,
    ToolTag.COMPUTE_SCORECARD.value
}

class SequenceGatekeeper:
    @staticmethod
    def validate_tool_execution(history: List[ToolResponseEnvelope]) -> bool:
        called_tools = [envelope.tool for envelope in history]
        
        # Check Stage 1 completion
        for required in STAGE_1_REQUIRED_TOOLS:
            if required not in called_tools:
                return False

        # Stage 2 tools must appear after Stage 1 tools
        stage_1_indices = [i for i, t in enumerate(called_tools) if t in STAGE_1_REQUIRED_TOOLS]
        max_stage_1_index = max(stage_1_indices) if stage_1_indices else -1

        for stage_2_tool in STAGE_2_REQUIRED_TOOLS:
            if stage_2_tool in called_tools:
                index = called_tools.index(stage_2_tool)
                if index < max_stage_1_index:
                    return False

        return True

    @staticmethod
    def get_missing_stage_1_tools(history: List[ToolResponseEnvelope]) -> List[str]:
        called_tools = {envelope.tool for envelope in history}
        return [tool for tool in STAGE_1_REQUIRED_TOOLS if tool not in called_tools]
