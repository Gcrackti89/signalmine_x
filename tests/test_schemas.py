from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from src.schemas import (
    HumanDecision,
    Hypothesis,
    SourceDocument,
    TelemetryMetrics,
)


def test_source_document_accepts_valid_data():
    source = SourceDocument(
        source_id="source-1",
        filename="synthetic.txt",
        mime_type="text/plain",
        source_hash="a" * 64,
        imported_at=datetime.now(UTC),
        source_kind="synthetic",
        consent_status="confirmed",
        sampling_metadata={"segment": "independent shops"},
    )
    assert source.source_id == "source-1"


def test_strict_schema_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        SourceDocument(
            source_id="source-1",
            filename="synthetic.txt",
            mime_type="text/plain",
            source_hash="a" * 64,
            imported_at=datetime.now(UTC),
            source_kind="synthetic",
            consent_status="confirmed",
            unknown_field=True,
        )


def test_hypothesis_accepts_valid_data():
    hypothesis = Hypothesis(
        hypothesis_id="hyp-1",
        statement="Independent shops need a scheduling assistant.",
        target_segment="Independent shop operators",
        research_question="How do operators manage scheduling today?",
        created_at=datetime.now(UTC),
        assumptions=["Operators have recurring staff schedules."],
        expected_supporting_signals=["reduced scheduling time"],
        expected_counter_signals=["willingness to use existing tools"],
    )
    assert hypothesis.hypothesis_id == "hyp-1"


def test_human_decision_requires_rationale_for_override():
    with pytest.raises(ValidationError):
        HumanDecision(
            decision_id="decision-1",
            hypothesis_id="hyp-1",
            action="MARK_UNCERTAIN",
            rationale="",
            created_at=datetime.now(UTC),
        )


def test_human_decision_accepts_relevant_action_without_rationale():
    decision = HumanDecision(
        decision_id="decision-2",
        evidence_id="evidence-1",
        action="ACCEPT_AS_RELEVANT",
        rationale="",
        created_at=datetime.now(UTC),
    )
    assert decision.action == "ACCEPT_AS_RELEVANT"


def test_missing_model_tokens_remain_unknown():
    telemetry = TelemetryMetrics(
        prompt_tokens=None,
        completion_tokens=None,
        total_tokens=None,
    )
    assert telemetry.prompt_tokens is None
