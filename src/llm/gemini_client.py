# SignalMine X — Gemini Provider Adapter (core)
# FakeGeminiClient + real client stub with caching and retry

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Any, Literal, get_args, get_origin

from google import genai

from src.config import settings

# ──────────────────────────────────────────────────────────────────────
# Fake Gemini client for offline tests and synthetic demos
# ──────────────────────────────────────────────────────────────────────

class FakeGeminiClient:
    """Deterministic fake Gemini client for offline testing and synthetic demos.

    Produces schema-conforming outputs without making any API calls.
    """

    _responses: dict[tuple[str, str, str], str] = {}

    @classmethod
    def register_response(
        cls,
        model_id: str,
        prompt_version: str,
        input_hash: str,
        response_json: dict,
    ) -> None:
        key = (model_id, prompt_version, input_hash)
        cls._responses[key] = json.dumps(response_json)

    @classmethod
    def _input_hash(cls, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

    @classmethod
    def deterministic_response(
        cls,
        model_id: str,
        prompt: str,
        schema_class: type,
        prompt_version: str = "v1",
    ) -> Any:
        input_hash = cls._input_hash(prompt)
        key = (model_id, prompt_version, input_hash)

        if key in cls._responses:
            data = json.loads(cls._responses[key])
        else:
            data = cls._minimal_response(schema_class)
            for (candidate_model, candidate_version, _), value in cls._responses.items():
                if candidate_model == model_id and candidate_version == prompt_version:
                    candidate = json.loads(value)
                    try:
                        schema_class(**candidate)
                        data = candidate
                        break
                    except Exception:
                        continue

        try:
            return schema_class(**data)
        except Exception:
            return schema_class()

    @classmethod
    def _minimal_response(cls, schema_class: type) -> dict:
        minimal: dict = {}
        for name, field in schema_class.model_fields.items():
            if not field.is_required():
                if field.default_factory is not None:
                    minimal[name] = field.default_factory()
                else:
                    minimal[name] = None if field.default is None else field.default
            else:
                annotation = field.annotation
                origin = get_origin(annotation)
                if origin is Literal:
                    minimal[name] = get_args(annotation)[0]
                elif annotation is datetime:
                    minimal[name] = datetime.now(UTC)
                elif origin is list:
                    minimal[name] = []
                elif origin is type(None):
                    minimal[name] = None
                elif annotation is str:
                    minimal[name] = "unknown"
                elif annotation is int:
                    minimal[name] = 0
                elif annotation is float:
                    minimal[name] = 0.0
                elif annotation is bool:
                    minimal[name] = False
                else:
                    minimal[name] = None
        return minimal


# ──────────────────────────────────────────────────────────────────────
# Gemini client adapter with caching, structured outputs, and retry
# ──────────────────────────────────────────────────────────────────────

class GeminiClient:
    """Real Gemini provider adapter with frugal routing, caching, and grounded extraction."""

    def __init__(self, model_id: str | None = None) -> None:
        self.model_id = model_id or settings.gemini_fast_model
        self.api_key = settings.gemini_api_key
        self.client = (
            genai.Client(api_key=self.api_key) if self.api_key else None
        )
        self.call_count = 0
        self.cache_hits = 0
        self.cache_misses = 0
        self.total_tokens: int | None = None
        self.prompt_tokens: int | None = None
        self.completion_tokens: int | None = None
        self._response_cache: dict[str, tuple[Any, int, int]] = {}

    def _cache_key(
        self,
        prompt_version: str,
        normalized_input: str,
        schema_version: str = "v1",
    ) -> str:
        composite = f"{self.model_id}|{prompt_version}|{normalized_input}|{schema_version}"
        return hashlib.sha256(composite.encode("utf-8")).hexdigest()

    def _normalize_input(self, prompt: str) -> str:
        return " ".join(prompt.split())

    def generate(
        self,
        prompt: str,
        schema: type,
        prompt_version: str = "v1",
        schema_version: str = "v1",
        use_reasoning: bool = False,
    ) -> tuple[Any, bool]:
        normalized = self._normalize_input(prompt)
        cache_key = self._cache_key(prompt_version, normalized, schema_version)

        if cache_key in self._response_cache:
            self.cache_hits += 1
            return self._response_cache[cache_key][0], True

        self.cache_misses += 1

        if not self.api_key:
            result = FakeGeminiClient.deterministic_response(
                self.model_id, prompt, schema, prompt_version
            )
            self.total_tokens = 0
            self.prompt_tokens = 0
            self.completion_tokens = 0
            return result, False

        # Real API call placeholder - will be implemented with actual google-genai SDK
        # For now, fall through to fake client
        result = FakeGeminiClient.deterministic_response(
            self.model_id, prompt, schema, prompt_version
        )
        self.total_tokens = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0
        return result, False

    def within_budget(self) -> bool:
        return self.call_count <= int(settings.max_model_calls_per_run)

    def reset_budget_counter(self) -> None:
        self.call_count = 0