from pathlib import Path

from formcheck_rag.chunking import chunk_document
from formcheck_rag.manifest import SourceManifest, load_manifest
from formcheck_rag.retrieval import InMemoryIndex

CORPUS_VERSION = "open-license-2026-12-22"


def load_index(
    manifest_path: Path,
    corpus_version: str = CORPUS_VERSION,
    into: InMemoryIndex | None = None,
) -> InMemoryIndex:
    """Index approved sources whose text files sit next to the manifest.

    Pass ``into`` to add them to an index that already holds another manifest.
    """
    index = into if into is not None else InMemoryIndex()
    for source in load_manifest(manifest_path):
        text = _approved_text(manifest_path, source)
        if text is None:
            continue
        index.add(chunk_document(text, source, corpus_version=corpus_version))
    return index


def _approved_text(manifest_path: Path, source: SourceManifest) -> str | None:
    if source.review_status != "approved" or not source.text_file:
        return None
    return (manifest_path.parent / source.text_file).read_text(encoding="utf-8")
