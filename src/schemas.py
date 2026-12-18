from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_default=True)


class SourceDocument(StrictModel):
    source_id: str = Field(min_length=1)
    filename: str = Field(min_length=1)
    mime_type: str = Field(min_length=1)
    source_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    imported_at: datetime
    source_kind: Literal["upload", "synthetic", "public"]
    consent_status: Literal["confirmed", "not_confirmed", "withdrawn"]
    sampling_metadata: dict[str, object] = Field(default_factory=dict)


class ChunkRecord(StrictModel):
    chunk_id: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    locator: str = Field(min_length=1)
    speaker: str | None = None
    text_redacted: str
    start_offset: int = Field(ge=0)
    end_offset: int = Field(ge=0)
    token_estimate: int = Field(ge=0)
    content_hash: str = Field(pattern=r"^[a-f0-9]{64}$")

    @field_validator("end_offset")
    @classmethod
    def validate_offsets(cls, end_offset: int, info) -> int:
        start_offset = info.data.get("start_offset")
        if start_offset is not None and end_offset < start_offset:
            raise ValueError("end_offset must be greater than or equal to start_offset")
        return end_offset


class Hypothesis(StrictModel):
    hypothesis_id: str = Field(min_length=1)
    statement: str = Field(min_length=1)
    target_segment: str = Field(min_length=1)
    research_question: str = Field(min_length=1)
    created_at: datetime
    assumptions: list[str] = Field(default_factory=list)
    expected_supporting_signals: list[str] = Field(default_factory=list)
    expected_counter_signals: list[str] = Field(default_factory=list)


class CustomerSignal(StrictModel):
    signal_id: str = Field(min_length=1)
    signal_type: Literal[
        "pain_point",
        "current_workaround",
        "frequency",
        "severity",
        "cost_or_time_impact",
        "willingness_to_pay",
        "buying_trigger",
        "desired_outcome",
        "objection",
        "feature_request",
        "segment",
    ]
    normalized_label: str = Field(min_length=1)
    raw_customer_language: str = Field(min_length=1)
    exact_quote: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    chunk_id: str = Field(min_length=1)
    start_offset: int = Field(ge=0)
    end_offset: int = Field(ge=0)
    segment: str = Field(min_length=1)
    stance: Literal["supports", "contradicts", "neutral", "unclear"]
    explicitness: Literal["explicit", "inferred"]
    frequency_context: str | None = None
    severity_context: str | None = None
    wtp_context: str | None = None
    evidence_ids: list[str] = Field(default_factory=list)
    extraction_notes: str = Field(min_length=1)


class EvidenceItem(StrictModel):
    evidence_id: str = Field(min_length=1)
    signal_id: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    chunk_id: str = Field(min_length=1)
    exact_quote: str = Field(min_length=1)
    locator: str = Field(min_length=1)
    stance: Literal["supports", "contradicts", "neutral", "unclear"]
    validation_status: Literal["validated", "rejected", "pending"]
    source_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    evidence_quality_flags: list[str] = Field(default_factory=list)


class BiasFinding(StrictModel):
    finding_id: str = Field(min_length=1)
    category: str = Field(min_length=1)
    severity: Literal["low", "medium", "high"]
    source_id: str = Field(min_length=1)
    chunk_id: str = Field(min_length=1)
    exact_quote: str = Field(min_length=1)
    explanation: str = Field(min_length=1)
    neutral_rewrite: str = Field(min_length=1)
    confidence_label: Literal["observed", "likely", "uncertain"]
    evidence_ids: list[str] = Field(default_factory=list)


class ContradictionCandidate(StrictModel):
    contradiction_id: str = Field(min_length=1)
    hypothesis_id: str = Field(min_length=1)
    supporting_evidence_ids: list[str] = Field(default_factory=list)
    contradicting_evidence_ids: list[str] = Field(default_factory=list)
    relation_type: Literal["support", "contradiction", "neutral", "uncertain"]
    segment_scope: str = Field(min_length=1)
    time_scope: str | None = None
    explanation: str = Field(min_length=1)
    uncertainty_notes: str = Field(min_length=1)


class HumanDecision(StrictModel):
    decision_id: str = Field(min_length=1)
    hypothesis_id: str | None = None
    evidence_id: str | None = None
    action: Literal[
        "ACCEPT_AS_RELEVANT",
        "REJECT_AS_IRRELEVANT",
        "MARK_UNCERTAIN",
        "ADD_CONTEXT",
    ]
    rationale: str = Field(default="")
    founder_context: str | None = None
    importance_weight: float = Field(default=1.0, ge=0.0, le=2.0)
    created_at: datetime
    reviewer_label: str = Field(default="founder")

    @field_validator("rationale")
    @classmethod
    def rationale_required_for_overrides(cls, value: str, info) -> str:
        action = info.data.get("action")
        if action in {"REJECT_AS_IRRELEVANT", "MARK_UNCERTAIN", "ADD_CONTEXT"}:
            if not value.strip():
                raise ValueError("a rationale is required for this action")
        return value

    @field_validator("evidence_id")
    @classmethod
    def require_hypothesis_or_evidence(cls, evidence_id: str | None, info) -> str | None:
        if evidence_id is None and info.data.get("hypothesis_id") is None:
            raise ValueError("either hypothesis_id or evidence_id is required")
        return evidence_id


class ResearchBrief(StrictModel):
    executive_summary: str = Field(min_length=1)
    hypotheses: list[dict[str, object]] = Field(default_factory=list)
    evidence_matrix: list[dict[str, object]] = Field(default_factory=list)
    contradictions: list[dict[str, object]] = Field(default_factory=list)
    segment_findings: list[dict[str, object]] = Field(default_factory=list)
    methodology_risks: list[dict[str, object]] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    experiment_options: list[dict[str, object]] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    human_decision_trace: list[HumanDecision] = Field(default_factory=list)
    citation_index: list[str] = Field(default_factory=list)


class TelemetryMetrics(StrictModel):
    deterministic_ops: int = Field(default=0, ge=0)
    fast_model_calls: int = Field(default=0, ge=0)
    reasoning_model_calls: int = Field(default=0, ge=0)
    cache_hits: int = Field(default=0, ge=0)
    cache_misses: int = Field(default=0, ge=0)
    prompt_tokens: int | None = Field(default=None, ge=0)
    completion_tokens: int | None = Field(default=None, ge=0)
    total_tokens: int | None = Field(default=None, ge=0)
    naive_baseline_tokens: int | None = Field(default=None, ge=0)
    runtime_seconds: float = Field(default=0.0, ge=0.0)
    manual_baseline_minutes: float | None = Field(default=None, ge=0.0)
    actual_workflow_minutes: float | None = Field(default=None, ge=0.0)
    measured_minutes_saved: float | None = None
    metric_source: Literal[
        "not_measured",
        "sdk_usage_metadata",
        "synthetic_fixture",
        "local_timer",
    ] = "not_measured"
