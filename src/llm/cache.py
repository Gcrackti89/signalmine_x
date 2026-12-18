# SignalMine X — Gemini Response Cache
# SQLite-backed cache with versioned SHA-256 cache keys.

from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any

from pydantic import TypeAdapter


class ResponseCache:
    """SQLite-backed cache for Gemini responses.

    Cache key: SHA256(model_id + prompt_version + normalized_input + schema_version).
    Stores: (validated_schema_instance, prompt_tokens, completion_tokens).
    """

    def __init__(self, db_path: str = "data/cache.sqlite") -> None:
        self.db_path = db_path
        self._conn: sqlite3.Connection | None = None
        self._init_db()
        self.hits = 0
        self.misses = 0

    def _init_db(self) -> None:
        """Initialize the cache database table."""
        path = Path(self.db_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(path))
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS response_cache (
                cache_key TEXT PRIMARY KEY,
                model_id TEXT NOT NULL,
                prompt_version TEXT NOT NULL,
                normalized_input_hash TEXT NOT NULL,
                schema_version TEXT NOT NULL,
                validated_json TEXT NOT NULL,
                prompt_tokens INTEGER DEFAULT 0,
                completion_tokens INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self._conn.commit()

    def _make_cache_key(
        self, model_id: str, prompt_version: str, normalized_input: str, schema_version: str = "v1"
    ) -> str:
        composite = f"{model_id}|{prompt_version}|{normalized_input}|{schema_version}"
        return hashlib.sha256(composite.encode("utf-8")).hexdigest()

    def get(
        self,
        model_id: str,
        prompt_version: str,
        normalized_input: str,
        schema: type,
        schema_version: str = "v1",
    ) -> Any | None:
        """Retrieve a cached response if available.

        Returns the validated Pydantic instance or None if not cached.
        """
        cache_key = self._make_cache_key(model_id, prompt_version, normalized_input, schema_version)
        row = self._conn.execute(
            "SELECT validated_json, prompt_tokens, completion_tokens "
            "FROM response_cache WHERE cache_key = ?",
            (cache_key,),
        ).fetchone()

        if row is None:
            self.misses += 1
            return None

        self.hits += 1
        validated_json = row[0]
        # Validate against schema
        try:
            adapter = TypeAdapter(schema)
            instance = adapter.validate_python(json.loads(validated_json))
            return instance
        except Exception:
            return None

    def set(
        self,
        model_id: str,
        prompt_version: str,
        normalized_input: str,
        schema: type,
        schema_version: str = "v1",
        instance: Any = None,
    ) -> None:
        """Cache a response for future hits."""
        cache_key = self._make_cache_key(model_id, prompt_version, normalized_input, schema_version)

        # Serialize the instance to JSON
        if instance is not None:
            adapter = TypeAdapter(schema)
            validated_json = adapter.dump_json(instance).decode("utf-8")
        else:
            validated_json = "{}"

        self._conn.execute(
            """INSERT OR REPLACE INTO response_cache
               (cache_key, model_id, prompt_version, normalized_input_hash,
                schema_version, validated_json, prompt_tokens, completion_tokens)
               VALUES (?, ?, ?, ?, ?, ?, 0, 0)""",
            (
                cache_key,
                model_id,
                prompt_version,
                hashlib.sha256(normalized_input.encode("utf-8")).hexdigest()[:16],
                schema_version,
                validated_json,
            ),
        )
        self._conn.commit()

    def close(self) -> None:
        """Close the database connection."""
        if self._conn:
            self._conn.close()
            self._conn = None