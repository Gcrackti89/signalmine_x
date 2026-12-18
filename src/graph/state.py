# SignalMine X — LangGraph State Contract
# TypedDict-backed state with serializable values only.

from __future__ import annotations

from typing import Any, Literal

# ──────────────────────────────────────────────────────────────────────
# Core state types
# ──────────────────────────────────────────────────────────────────────

WorkspaceID = str
ThreadID = str
HypothesisID = str

# Literal status values per Section 7 of project.txt
Status = Literal["READY", "RUNNING", "INTERRUPTED", "COMPLETED", "FAILED"]

# ──────────────────────────────────────────────────────────────────────
# Primary state TypedDict
# ──────────────────────────────────────────────────────────────────────

class SignalMineState(dict[str, Any]):
    """Typed state for the SignalMine X LangGraph workflow.

    Contains all serializable values. Non-serializable objects (API keys, file bytes,
    NetworkX graphs) are stored outside state; state contains only identifiers and
    JSON-compatible summaries.

    The same thread_id is used to resume after an interrupt. A node containing
    interrupt() is restarted from the beginning when resumed.
    """

    # Identity & provenance
    workspace_id: WorkspaceID
    thread_id: ThreadID

    # Hypothesis & research context
    hypothesis: dict[str, Any] | None
    research_question: str
    target_segment: str
    sampling_notes: dict[str, Any]

    # Consent & data provenance
    consent_confirmed: bool
    source_manifest: list[dict[str, Any]]
    raw_chunks: list[dict[str, Any]]

    # Processing pipeline outputs
    redaction_report: dict[str, Any] | None
    corpus_quality: dict[str, Any] | None
    extracted_signals: list[dict[str, Any]]
    rejected_signals: list[dict[str, Any]]
    evidence_items: list[dict[str, Any]]
    evidence_graph_json: dict[str, Any] | None

    # Methodology & bias
    methodology_findings: list[dict[str, Any]]
    contradiction_candidates: list[dict[str, Any]]
    critic_findings: list[dict[str, Any]]

    # Validation & retry
    validation_errors: list[dict[str, Any]]
    retry_count: int

    # Human calibration
    human_calibration_payload: dict[str, Any] | None
    human_decisions: list[dict[str, Any]]
    final_report: dict[str, Any] | None

    # Telemetry & execution tracking
    telemetry: dict[str, Any]
    run_log: list[dict[str, Any]]

    # Global status
    status: Status

    # Custom __setitem__ to ensure status is always valid
    def __setitem__(self, key: str, value: Any) -> None:
        valid_statuses = {"READY", "RUNNING", "INTERRUPTED", "COMPLETED", "FAILED"}
        if key == "status" and value not in valid_statuses:
            raise ValueError(
                f"Invalid status: {value}. "
                "Must be one of READY, RUNNING, INTERRUPTED, COMPLETED, FAILED"
            )
        super().__setitem__(key, value)


# ──────────────────────────────────────────────────────────────────────
# Default state initializer
# ──────────────────────────────────────────────────────────────────────

def default_state(
    workspace_id: str,
    thread_id: str,
    research_question: str,
    target_segment: str,
) -> SignalMineState:
    """Create a default state for a new workflow run."""
    return SignalMineState(
        workspace_id=workspace_id,
        thread_id=thread_id,
        research_question=research_question,
        target_segment=target_segment,
        sampling_notes={},
        consent_confirmed=False,
        source_manifest=[],
        raw_chunks=[],
        redaction_report=None,
        corpus_quality=None,
        extracted_signals=[],
        rejected_signals=[],
        evidence_items=[],
        evidence_graph_json=None,
        methodology_findings=[],
        contradiction_candidates=[],
        critic_findings=[],
        validation_errors=[],
        retry_count=0,
        human_calibration_payload=None,
        human_decisions=[],
        final_report=None,
        telemetry={
            "deterministic_ops": 0,
            "fast_model_calls": 0,
            "reasoning_model_calls": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "prompt_tokens": None,
            "completion_tokens": None,
            "total_tokens": None,
            "naive_baseline_tokens": None,
            "runtime_seconds": 0.0,
            "manual_baseline_minutes": None,
            "actual_workflow_minutes": None,
            "measured_minutes_saved": None,
            "metric_source": "not_measured",
        },
        run_log=[],
        status="READY",
    )