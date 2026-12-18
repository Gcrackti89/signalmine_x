from dataclasses import dataclass
from typing import Any

from src.schemas import ChunkRecord, SourceDocument


@dataclass
class IngestionManifest:
    sources: list[SourceDocument]
    chunks: list[ChunkRecord]

    def to_dict(self) -> dict[str, list[dict[str, Any]]]:
        return {
            "sources": [item.model_dump(mode="json") for item in self.sources],
            "chunks": [item.model_dump(mode="json") for item in self.chunks],
        }
