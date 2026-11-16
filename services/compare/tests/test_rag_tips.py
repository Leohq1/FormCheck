from pathlib import Path

import pytest
from formcheck_compare.diff import compare_poses
from formcheck_compare.retrieval import CoachingRetriever
from formcheck_compare.schemas import Difference
from formcheck_compare.tips import GeminiTipGenerator, TemplateTipGenerator
from synthetic import Swing, make_pose

MANIFEST = Path(__file__).resolve().parents[3] / "corpus" / "manifests" / "sources.json"


@pytest.fixture(scope="module")
def retriever() -> CoachingRetriever:
    return CoachingRetriever(MANIFEST)


def _difference(swing: Swing, fault: str) -> Difference:
    result = compare_poses(make_pose("u", swing), make_pose("r"))
    return next(item for item in result.differences if item.fault_id == fault)


def test_smash_contact_fault_retrieves_the_smash_source(retriever):
    difference = _difference(Swing(contact_elbow=140), "late_elbow_extension")
    passages = retriever.retrieve("smash", difference)
    assert passages
    assert passages[0].chunk.source_id == "knsu-schmitz-2019-smash"
    assert passages[0].shared_from is None


def test_smash_preparation_fault_falls_back_to_shared_overhead_preparation(retriever):
    difference = _difference(Swing(prep_knee=165), "limited_leg_loading")
    passages = retriever.retrieve("smash", difference)
    assert passages
    assert all(p.shared_from == "overhead clear" for p in passages)
    assert "shared overhead preparation" in passages[0].citation


def test_clear_contact_fault_stays_stroke_specific(retriever):
    difference = _difference(Swing(contact_elbow=140), "late_elbow_extension")
    passages = retriever.retrieve("clear", difference)
    assert passages
    assert all("clear" in p.chunk.source_id for p in passages)


def test_template_tip_quotes_retrieved_text_and_cites_it(retriever):
    difference = _difference(Swing(contact_elbow=140), "late_elbow_extension")
    passages = retriever.retrieve("smash", difference)
    tip = TemplateTipGenerator().generate(difference, passages)
    assert tip.grounded
    assert tip.fault == "late elbow extension at contact"
    assert "140°" in tip.tip_text and "170°" in tip.tip_text
    quoted = tip.tip_text.split("What the coaching source says: ", 1)[1].strip('"')
    assert quoted.split('"')[0] in passages[0].chunk.text
    assert "elbow" in quoted.lower()
    assert tip.source_citations and "CC BY-SA" in tip.source_citations[0]


def test_tip_without_sources_is_marked_ungrounded():
    difference = _difference(Swing(contact_elbow=140), "late_elbow_extension")
    tip = TemplateTipGenerator().generate(difference, [])
    assert not tip.grounded
    assert tip.source_citations == []
    assert "no passage" in tip.tip_text


class _FakeTransport:
    def __init__(self, payload):
        self.payload = payload
        self.prompts: list[str] = []

    def complete(self, *, model, prompt, timeout_seconds):
        self.prompts.append(prompt)
        if isinstance(self.payload, Exception):
            raise self.payload
        return self.payload


def _gemini(payload) -> tuple[GeminiTipGenerator, _FakeTransport]:
    generator = GeminiTipGenerator("key", "model")
    transport = _FakeTransport(payload)
    generator._transport = transport  # type: ignore[assignment]
    return generator, transport


def test_gemini_tip_uses_only_supplied_sources(retriever):
    difference = _difference(Swing(contact_elbow=140), "late_elbow_extension")
    passages = retriever.retrieve("smash", difference)
    generator, transport = _gemini({"tip_text": "Extend fully.", "source_ids": ["S1"]})
    tip = generator.generate(difference, passages)
    assert tip.tip_text == "Extend fully."
    assert tip.source_citations == [passages[0].citation]
    assert "late elbow extension" in transport.prompts[0]


@pytest.mark.parametrize(
    "payload",
    [ValueError("HTTP 500"), {"tip_text": "x", "source_ids": ["S9"]}, {"tip_text": ""}],
)
def test_gemini_falls_back_to_template(retriever, payload):
    difference = _difference(Swing(contact_elbow=140), "late_elbow_extension")
    passages = retriever.retrieve("smash", difference)
    generator, _ = _gemini(payload)
    tip = generator.generate(difference, passages)
    assert tip == TemplateTipGenerator().generate(difference, passages)


@pytest.mark.parametrize(
    "swing",
    [
        Swing(contact_elbow=140),
        Swing(prep_knee=165),
        Swing(rotation=5),
        Swing(prep_elevation=85),
        Swing(contact_elevation=135),
    ],
)
def test_tips_never_quote_the_attribution_header(retriever, swing):
    result = compare_poses(make_pose("u", swing), make_pose("r"))
    for difference in result.differences:
        tip = TemplateTipGenerator().generate(difference, retriever.retrieve("smash", difference))
        assert "http" not in tip.tip_text
        assert "Licensed" not in tip.tip_text
        assert "KNSU" not in tip.tip_text


def test_fault_without_relevant_passage_is_ungrounded(retriever):
    difference = _difference(Swing(follow_elevation=120), "abbreviated_follow_through")
    tip = TemplateTipGenerator().generate(difference, retriever.retrieve("smash", difference))
    assert not tip.grounded
    assert tip.source_citations == []
