import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

# drill: an exercise. plan: how to arrange sessions, weeks or a season. warmup: warm-up and
# cool-down. fitness: stamina, strength and agility. method: how to practise well.
TrainingTag = Literal["drill", "plan", "warmup", "fitness", "method"]


class SourceManifest(BaseModel):
    source_id: str
    title: str
    author: str
    publisher: str
    publication_date: str
    license: str = Field(min_length=1)
    allowed_use: str = Field(min_length=1)
    source_version: str = Field(min_length=1)
    stroke_tags: list[str]
    fault_tags: list[str]
    phase_tags: list[str] = Field(default_factory=list)
    body_region_tags: list[str]
    audience: str = Field(min_length=1)
    skill_level: str = Field(min_length=1)
    page_locator: str = Field(min_length=1)
    review_status: str
    reviewer: str
    review_date: str
    content_hash: str
    text_file: str | None = None
    citation_scope: str = "test"
    canonical_location: str | None = None
    retrieved_on: str | None = None
    # Used by question search: what kind of source it is, and questions it answers.
    evidence_type: str | None = None
    url: str | None = None
    questions: list[str] = Field(default_factory=list)
    # Marks material that can go into a training session. Empty means it is not training material.
    training_tags: list[TrainingTag] = Field(default_factory=list)

    def allows_user_facing_citation(self) -> bool:
        return self.review_status == "approved" and self.citation_scope == "user" and bool(self.license)


def load_manifest(path: Path) -> list[SourceManifest]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("A source manifest must be a JSON list.")
    return [SourceManifest.model_validate(item) for item in payload]
