"""Private passages add to the open corpus and never belong in the published manifest."""

import hashlib
import json
from pathlib import Path

import pytest
from formcheck_compare import settings as settings_module
from formcheck_compare.diff import RULES_BY_ID
from formcheck_compare.retrieval import CoachingRetriever
from formcheck_compare.schemas import Difference
from formcheck_compare.settings import PRIVATE_MANIFEST, settings_from_env
from formcheck_compare.tips import TemplateTipGenerator
from formcheck_rag.manifest import load_manifest

PUBLIC = Path(__file__).resolve().parents[3] / "corpus" / "manifests" / "sources.json"


def _private(tmp_path: Path) -> Path:
    (tmp_path / "documents").mkdir()
    (tmp_path / "documents" / "knees.md").write_text(
        "# Knees\n\nA. Coach. http://example.test Licensed all rights reserved.\n\n"
        "Bend your knees before the smash.\n",
        encoding="utf-8",
    )
    record = json.loads(PUBLIC.read_text(encoding="utf-8"))[0] | {
        "source_id": "private-knees",
        "title": "Knees",
        "license": "all rights reserved",
        "stroke_tags": ["overhead_smash"],
        "fault_tags": ["preparation"],
        "phase_tags": ["backswing"],
        "text_file": "documents/knees.md",
    }
    manifest = tmp_path / "sources.json"
    manifest.write_text(json.dumps([record]), encoding="utf-8")
    return manifest


def _knee_tip(retriever: CoachingRetriever):
    rule = RULES_BY_ID["limited_leg_loading"]
    difference = Difference(
        joint_or_segment=rule.joint_or_segment,
        metric=rule.metric,
        key_moment=rule.key_moment,
        user_value=165,
        reference_value=140,
        delta=25,
        semantic_description=rule.description,
        fault_id=rule.fault_id,
        fault_tags=list(rule.fault_tags),
        phase=rule.phase,
        severity=1,
    )
    return TemplateTipGenerator().generate(difference, retriever.retrieve("smash", difference))


def test_private_passages_are_added_to_the_open_corpus(tmp_path):
    assert not _knee_tip(CoachingRetriever(PUBLIC)).grounded
    tip = _knee_tip(CoachingRetriever(PUBLIC, _private(tmp_path)))
    assert tip.grounded
    assert "Bend your knees" in tip.tip_text
    assert "all rights reserved" in tip.source_citations[0]


def test_private_manifest_is_optional(tmp_path, monkeypatch):
    monkeypatch.delenv("FORMCHECK_PRIVATE_CORPUS_MANIFEST", raising=False)
    monkeypatch.setattr(settings_module, "PRIVATE_MANIFEST", tmp_path / "missing.json")
    assert settings_from_env().private_corpus_manifest is None
    monkeypatch.setenv("FORMCHECK_PRIVATE_CORPUS_MANIFEST", str(tmp_path / "mine.json"))
    assert settings_from_env().private_corpus_manifest == tmp_path / "mine.json"


@pytest.mark.skipif(not PRIVATE_MANIFEST.exists(), reason="no private corpus on this machine")
def test_local_private_corpus_is_complete_and_separate():
    public_ids = {source.source_id for source in load_manifest(PUBLIC)}
    sources = load_manifest(PRIVATE_MANIFEST)
    assert len({source.source_id for source in sources}) == len(sources)
    for source in sources:
        assert source.source_id not in public_ids
        assert source.review_status == "approved"
        assert source.allowed_use.startswith("Private use only")
        text = (PRIVATE_MANIFEST.parent / source.text_file).read_text(encoding="utf-8")
        assert f"Licensed {source.license}." in text and "http" in text
        stored = text.replace("\n", "\r\n").encode("utf-8")
        assert hashlib.sha256(stored).hexdigest() == source.content_hash
