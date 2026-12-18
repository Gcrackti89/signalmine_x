# SignalMine X — LangGraph Workflow
# Compiled workflow with interrupt/checkpoint, thread_id management

from __future__ import annotations

from typing import Any

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

# ──────────────────────────────────────────────────────────────────────
# Node functions (imported from src.graph.nodes)
# ──────────────────────────────────────────────────────────────────────
from src.graph.nodes import (
    corpus_quality_node,
    ingest_and_redact_node,
    validate_workspace_node,
)
from src.graph.state import SignalMineState

# ──────────────────────────────────────────────────────────────────────
# Workflow construction
# ──────────────────────────────────────────────────────────────────────

def build_workflow(checkpoint_db_path: str = "data/checkpoints.sqlite") -> Any:
    """Build and return the compiled LangGraph workflow.

    Workflow nodes in order:
    validate_workspace -> ingest_and_redact -> corpus_quality -> signal_extraction
    evidence_grounding -> evidence_graph -> methodology_bias -> contradiction_retrieval
    adversarial_critic -> synthesis_quality_gate -> human_calibration_interrupt
    final_research_brief -> telemetry_export
    """
    workflow = StateGraph(SignalMineState)

    # Add nodes
    workflow.add_node("validate_workspace", validate_workspace_node)
    workflow.add_node("ingest_and_redact", ingest_and_redact_node)
    workflow.add_node("corpus_quality", corpus_quality_node)

    # Edge: start -> validate -> ingest -> quality -> signals
    workflow.add_edge(START, "validate_workspace")
    workflow.add_edge("validate_workspace", "ingest_and_redact")
    workflow.add_edge("ingest_and_redact", "corpus_quality")

    # For now, connect corpus_quality -> END (simplified workflow)
    # Full node pipeline will be connected as nodes are implemented
    workflow.add_edge("corpus_quality", END)

    # Add checkpoint saver
    from pathlib import Path

    Path(checkpoint_db_path).parent.mkdir(parents=True, exist_ok=True)
    saver_context = SqliteSaver.from_conn_string(checkpoint_db_path)
    with saver_context as checkpoint_saver:
        return workflow.compile(checkpointer=checkpoint_saver)