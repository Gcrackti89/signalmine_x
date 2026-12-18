# SignalMine X — Gemini Frugal Router (minimal)
# Tiered model routing: Tier 0 (Python), Tier 1 (Flash-Lite), Tier 2 (Flash if free)

from __future__ import annotations

from src.config import settings

TIER_1_MODEL = settings.gemini_fast_model or "gemini-3.5-flash-lite"
TIER_2_MODEL = settings.gemini_reasoning_model or "gemini-3.8-flash"
MAX_REFLECTION_LOOPS = settings.max_reflection_loops


def is_reasoning_allowed() -> bool:
    """Return True only if reasoning model free-tier quota is confirmed."""
    return bool(settings.gemini_allow_reasoning and TIER_2_MODEL)


def select_model(node: str, use_reasoning: bool = False) -> str:
    """Return the model ID for a given graph node."""
    if use_reasoning and is_reasoning_allowed():
        return TIER_2_MODEL
    return TIER_1_MODEL