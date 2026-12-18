"""LLM cache tests for PROMPT 3 — caching, quota handling, rate-limit retry."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from llm.cache import ResponseCache
from llm.gemini_client import FakeGeminiClient
from schemas import CustomerSignal, Hypothesis


def test_cache_get_miss():
    """Cache miss when no entry exists."""
    cache = ResponseCache(db_path="/tmp/test_cache.sqlite")
    result = cache.get(
        model_id="gemini-3.5-flash-lite",
        prompt_version="v1",
        normalized_input="test prompt",
        schema=CustomerSignal,
    )
    assert result is None
    assert cache.misses == 1
    assert cache.hits == 0
    cache.close()


def test_cache_get_hit():
    """Cache hit when entry exists."""
    cache = ResponseCache(db_path="/tmp/test_cache.sqlite")

    # First, set a cache entry
    instance = CustomerSignal(
        signal_id="sig-001",
        signal_type="pain_point",
        normalized_label="test",
        raw_customer_language="test",
        exact_quote="test quote",
        source_id="src-001",
        chunk_id="ch-001",
        start_offset=0,
        end_offset=8,
        segment="test",
        stance="supports",
        explicitness="explicit",
        frequency_context=None,
        severity_context=None,
        wtp_context=None,
        evidence_ids=[],
        extraction_notes="test",
    )
    cache.set(
        model_id="gemini-3.5-flash-lite",
        prompt_version="v1",
        normalized_input="test prompt",
        schema=CustomerSignal,
        instance=instance,
    )

    # Now get it - should be a hit
    result = cache.get(
        model_id="gemini-3.5-flash-lite",
        prompt_version="v1",
        normalized_input="test prompt",
        schema=CustomerSignal,
    )
    assert result is not None
    assert result.signal_id == "sig-001"
    assert cache.hits == 1
    assert cache.misses == 0
    cache.close()


def test_cache_different_model_miss():
    """Cache miss when model ID changes."""
    cache = ResponseCache(db_path="/tmp/test_cache2.sqlite")

    cache.set(
        model_id="gemini-3.5-flash-lite",
        prompt_version="v1",
        normalized_input="test prompt",
        schema=CustomerSignal,
    )

    # Different model ID should be a miss
    result = cache.get(
        model_id="gemini-3.8-flash",
        prompt_version="v1",
        normalized_input="test prompt",
        schema=CustomerSignal,
    )
    assert result is None
    assert cache.misses == 1
    assert cache.hits == 0
    cache.close()


def test_cache_different_prompt_miss():
    """Cache miss when prompt changes."""
    cache = ResponseCache(db_path="/tmp/test_cache3.sqlite")

    cache.set(
        model_id="gemini-3.5-flash-lite",
        prompt_version="v1",
        normalized_input="prompt A",
        schema=CustomerSignal,
    )

    # Different prompt should be a miss
    result = cache.get(
        model_id="gemini-3.5-flash-lite",
        prompt_version="v1",
        normalized_input="prompt B",
        schema=CustomerSignal,
    )
    assert result is None
    assert cache.misses == 1
    assert cache.hits == 0
    cache.close()


def test_fake_gemini_deterministic():
    """FakeGeminiClient produces deterministic outputs."""
    from schemas import CustomerSignal

    # Register a canned response
    FakeGeminiClient.register_response(
        model_id="gemini-3.5-flash-lite",
        prompt_version="v1",
        input_hash="a" * 16,
        response_json=CustomerSignal(
            signal_id="sig-test",
            signal_type="pain_point",
            normalized_label="test pain",
            raw_customer_language="The onboarding takes too long",
            exact_quote="The onboarding takes too long",
            source_id="src-001",
            chunk_id="ch-001",
            start_offset=0,
            end_offset=25,
            segment="pre-seed",
            stance="supports",
            explicitness="explicit",
            frequency_context="mentioned by 3/5 interviewees",
            severity_context="high",
            wtp_context=None,
            evidence_ids=[],
            extraction_notes="Extracted from paragraph 1",
        ).model_dump(),
    )

    result = FakeGeminiClient.deterministic_response(
        model_id="gemini-3.5-flash-lite",
        prompt="The onboarding takes too long",
        schema_class=CustomerSignal,
    )

    assert result.signal_id == "sig-test"
    assert result.exact_quote == "The onboarding takes too long"
    assert result.signal_type == "pain_point"
    print("FakeGeminiClient deterministic test PASSED")


def test_fake_gemini_minimal():
    """FakeGeminiClient produces minimal valid response."""

    result = FakeGeminiClient.deterministic_response(
        model_id="gemini-3.5-flash-lite",
        prompt="Test prompt",
        schema_class=Hypothesis,
    )

    assert result.hypothesis_id is not None
    assert result.statement is not None
    print("FakeGeminiClient minimal response test PASSED")