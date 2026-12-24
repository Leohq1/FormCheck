"""RAG Retriever: semantic fault description -> relevant coaching chunks.

Reuses the repo's curated corpus (``corpus/manifests/sources.json``) and the
``formcheck_rag`` in-memory index, which filters by stroke and fault tag and ranks
by lexical overlap plus a local bag-of-words embedding.

Stroke-specific retrieval comes first. The corpus's smash source states that
smash preparation "matches the other overhead shots", so a preparation-phase
smash fault with no smash passage may fall back to overhead-clear preparation
passages. That fallback is labelled in the citation.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from formcheck_rag.chunking import Chunk
from formcheck_rag.corpus import load_index
from formcheck_rag.manifest import SourceManifest, load_manifest
from formcheck_rag.retrieval import InMemoryIndex, RetrievalQuery

from formcheck_compare.schemas import Difference

STROKE_TAGS = {"smash": "overhead_smash", "clear": "overhead_clear"}
SHARED_PREPARATION_PHASES = {"backswing"}
MAX_CHUNKS = 3


@dataclass(frozen=True)
class Passage:
    chunk: Chunk
    citation: str
    shared_from: str | None  # set when borrowed from another overhead stroke


class CoachingRetriever:
    def __init__(self, manifest_path: Path, private_manifest: Path | None = None) -> None:
        self._index: InMemoryIndex = load_index(manifest_path)
        self._sources: dict[str, SourceManifest] = {
            source.source_id: source for source in load_manifest(manifest_path)
        }
        if private_manifest is not None:
            load_index(private_manifest, into=self._index)
            self._sources |= {
                source.source_id: source for source in load_manifest(private_manifest)
            }

    def retrieve(self, shot_type: str, difference: Difference) -> list[Passage]:
        stroke = STROKE_TAGS.get(shot_type, shot_type)
        chunks = self._search(stroke, difference)
        if chunks:
            return [self._passage(chunk, None) for chunk in chunks]
        if stroke == "overhead_smash" and difference.phase in SHARED_PREPARATION_PHASES:
            shared = self._search("overhead_clear", difference)
            return [self._passage(chunk, "overhead clear") for chunk in shared]
        return []

    def _search(self, stroke: str, difference: Difference) -> list[Chunk]:
        query = RetrievalQuery(
            stroke=stroke,
            finding=f"{difference.fault_id} {difference.semantic_description}",
            phase=difference.phase,
            fault_tags=list(difference.fault_tags),
            evidence_summary=f"{difference.joint_or_segment} {difference.metric}",
        )
        return self._index.search(query, limit=MAX_CHUNKS)

    def _passage(self, chunk: Chunk, shared_from: str | None) -> Passage:
        source = self._sources.get(chunk.source_id)
        if source is None:
            citation = chunk.source_id
        else:
            citation = (
                f"{source.title}. {source.author}, {source.publication_date}, "
                f"{source.page_locator} ({source.license})"
            )
        if shared_from:
            citation += f" [shared overhead preparation, from the {shared_from} material]"
        return Passage(chunk=chunk, citation=citation, shared_from=shared_from)
