"""Tip Generator: retrieved chunks + fault -> natural-language coaching tip.

The default generator is deterministic and needs no API key. It states the
measured difference and quotes the most relevant sentence from the retrieved
passage, so every technique cue comes from the corpus rather than being invented.

If ``GEMINI_API_KEY`` and ``GEMINI_MODEL`` are set, a Gemini generator rewrites
the tip using only the supplied passages. Only text (fault + passages) is sent,
never video or pose data. Any error or invalid reply falls back to the template.
"""

from __future__ import annotations

import re
from typing import Protocol

from formcheck_compare.diff import RULES_BY_ID
from formcheck_compare.retrieval import Passage
from formcheck_compare.schemas import Difference, Tip

_SENTENCE = re.compile(r"(?<=[.!?])\s+")
_WORD = re.compile(r"[a-z]+")
_STOPWORDS = {"at", "the", "in", "to", "from", "while", "than", "not", "too", "after", "a"}

MOMENT_LABELS = {
    "racket_up": "in the racket-up position",
    "contact_point": "at contact",
    "follow_through": "in the follow-through",
}

# Words that tie a fault to the sentences that talk about it.
FAULT_KEYWORDS: dict[str, tuple[str, ...]] = {
    "late_elbow_extension": ("elbow", "extend", "extends", "extension", "stretched", "arm"),
    "low_contact_point": ("highest", "high", "point", "front", "head", "stretched", "contact"),
    "arm_not_raised_at_contact": ("arm", "stretched", "highest", "overhead", "elbow"),
    "low_elbow_in_preparation": ("elbow", "shoulder", "high", "backswing", "racket"),
    "limited_trunk_rotation": ("rotation", "rotate", "turn", "sideways", "shoulder", "hip"),
    "limited_leg_loading": ("knee", "knees", "leg", "legs", "jump", "bent", "step"),
    "abbreviated_follow_through": ("follow", "through", "swing", "down", "across"),
}


class TipGenerator(Protocol):
    def generate(self, difference: Difference, passages: list[Passage]) -> Tip: ...


def measurement_sentence(difference: Difference) -> str:
    rule = RULES_BY_ID[difference.fault_id]
    moment = MOMENT_LABELS.get(difference.key_moment, difference.key_moment)
    user, ref, delta = difference.user_value, difference.reference_value, abs(difference.delta)
    if rule.unit == "deg":
        return (
            f"{moment.capitalize()}, your {_joint(difference)} measured {user:.0f}° "
            f"versus {ref:.0f}° for the reference ({delta:.0f}° difference)."
        )
    return (
        f"{moment.capitalize()}, your {_joint(difference)} measured {user:.2f} "
        f"versus {ref:.2f} for the reference, in torso lengths ({delta:.2f} difference)."
    )


def _joint(difference: Difference) -> str:
    labels = {
        "elbow_angle": "elbow angle",
        "wrist_height": "wrist height above the shoulders",
        "arm_elevation": "arm elevation",
        "trunk_rotation": "trunk turn (change in shoulder width)",
        "knee_angle": "knee angle",
        "wrist_drop": "wrist drop after contact",
    }
    rule = RULES_BY_ID[difference.fault_id]
    return labels.get(rule.metric, rule.metric.replace("_", " "))


def best_sentence(difference: Difference, passage: Passage) -> str:
    keywords = set(FAULT_KEYWORDS.get(difference.fault_id, ()))
    described = set(_WORD.findall(difference.semantic_description.lower())) - _STOPWORDS
    best, best_score = "", -1
    for raw in _SENTENCE.split(passage.chunk.text):
        sentence = " ".join(raw.split())
        if not sentence or sentence.startswith("#") or "Licensed" in sentence:
            continue
        words = set(_WORD.findall(sentence.lower()))
        score = 2 * len(keywords & words) + len(described & words)
        if score > best_score:
            best, best_score = sentence, score
    return best


class TemplateTipGenerator:
    def generate(self, difference: Difference, passages: list[Passage]) -> Tip:
        measured = measurement_sentence(difference)
        if not passages:
            return Tip(
                fault=difference.semantic_description,
                tip_text=(
                    f"{measured} The coaching corpus has no passage on this yet, so no "
                    "technique cue is given. Compare this moment in both videos, or ask a coach."
                ),
                source_citations=[],
                grounded=False,
            )
        quotes: list[str] = []
        citations: list[str] = []
        for passage in passages[:2]:
            sentence = best_sentence(difference, passage)
            if sentence and sentence not in quotes:
                quotes.append(sentence)
                citations.append(passage.citation)
        cue = " ".join(f'"{quote}"' for quote in quotes)
        return Tip(
            fault=difference.semantic_description,
            tip_text=f"{measured} What the coaching source says: {cue}",
            source_citations=citations,
            grounded=True,
        )


class GeminiTipGenerator:
    def __init__(self, api_key: str, model: str, timeout_seconds: float = 20.0) -> None:
        from formcheck_rag.gemini import UrllibGeminiTransport

        self._transport = UrllibGeminiTransport(api_key)
        self._model = model
        self._timeout = timeout_seconds
        self._template = TemplateTipGenerator()

    def generate(self, difference: Difference, passages: list[Passage]) -> Tip:
        fallback = self._template.generate(difference, passages)
        if not passages:
            return fallback
        try:
            payload = self._transport.complete(
                model=self._model,
                prompt=_prompt(difference, passages),
                timeout_seconds=self._timeout,
            )
            text = str(payload.get("tip_text", "")).strip()
            ids = payload.get("source_ids", [])
            if not text or not isinstance(ids, list) or not ids:
                return fallback
            by_id = {f"S{i + 1}": p for i, p in enumerate(passages)}
            chosen = [by_id[str(item)] for item in ids if str(item) in by_id]
            if not chosen:
                return fallback
        except (ValueError, OSError, TimeoutError, KeyError):
            return fallback
        return Tip(
            fault=difference.semantic_description,
            tip_text=text,
            source_citations=[passage.citation for passage in chosen],
            grounded=True,
        )


def _prompt(difference: Difference, passages: list[Passage]) -> str:
    sources = "\n".join(f"[S{i + 1}] {passage.chunk.text}" for i, passage in enumerate(passages))
    return (
        "You are a badminton coaching assistant. Write one short, specific tip (2-3 "
        "sentences) for the fault below. Use ONLY technique advice stated in the "
        "sources; do not add advice they do not contain. Mention the measurement.\n\n"
        f"Fault: {difference.semantic_description}\n"
        f"Measurement: {measurement_sentence(difference)}\n\n"
        f"Sources:\n{sources}\n\n"
        'Reply as JSON: {"tip_text": "...", "source_ids": ["S1"]}'
    )


def tip_generator_from_env(environ: dict[str, str]) -> TipGenerator:
    key = environ.get("GEMINI_API_KEY", "").strip()
    model = environ.get("GEMINI_MODEL", "").strip()
    if key and model:
        return GeminiTipGenerator(key, model)
    return TemplateTipGenerator()
