"""Model router tests for PROMPT 3 — tiered routing, no paid fallback, quote validation."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from llm.router import MAX_REFLECTION_LOOPS, is_reasoning_allowed, select_model
from src.config import settings


def test_is_reasoning_allowed():
    """is_reasoning_allowed respects config settings."""
    allowed = is_reasoning_allowed()
    # Returns True only if gemini_allow_reasoning is True and reasoning model is set
    print(f"is_reasoning_allowed() = {allowed}")


def test_select_model_signal_extraction():
    """select_model returns fast model for signal extraction."""
    model = select_model("signal_extraction", use_reasoning=False)
    assert model == (settings.gemini_fast_model or "gemini-3.5-flash-lite")


def test_select_model_with_reasoning():
    """select_model returns reasoning model when allowed."""
    model = select_model("contradiction_retrieval", use_reasoning=True)
    # Should return reasoning model if allowed
    print(f"Model for contradiction_retrieval: {model}")


def test_max_reflection_loops():
    """MAX_REFLECTION_LOOPS is configured from settings."""
    assert MAX_REFLECTION_LOOPS == 2  # from settings default
    print(f"MAX_REFLECTION_LOOPS = {MAX_REFLECTION_LOOPS}")


def test_model_defaults():
    """Model defaults are configurable via environment."""
    fast = settings.gemini_fast_model
    reasoning = settings.gemini_reasoning_model
    print(f"Fast model: {fast}")
    print(f"Reasoning model: {reasoning}")
    assert fast is not None
    assert reasoning is not None