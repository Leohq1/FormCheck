"""Runtime settings, read from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
MEANING_FOLDER = REPO_ROOT / ".local" / "models" / "all-MiniLM-L6-v2"
PRIVATE_MANIFEST = REPO_ROOT / "data" / "private-corpus" / "sources.json"


@dataclass(frozen=True)
class Settings:
    data_dir: Path = REPO_ROOT / ".local" / "compare-data"
    model_path: Path | None = None
    # Folder of the 3D model. Without it, the 3D view is off.
    pose3d_model_dir: Path | None = None
    corpus_manifest: Path = REPO_ROOT / "corpus" / "manifests" / "sources.json"
    # Passages from sources that are not openly licensed, kept apart from the open corpus.
    private_corpus_manifest: Path | None = None
    # Language model for Ask the coach. Without it, questions are matched by words.
    meaning_folder: Path | None = None
    max_upload_bytes: int = 100 * 1024 * 1024
    ttl_seconds: int = 3600
    cors_origins: tuple[str, ...] = ("http://localhost:5173", "http://127.0.0.1:5173")
    allowed_extensions: tuple[str, ...] = (".mp4", ".mov")
    allowed_content_types: tuple[str, ...] = (
        "video/mp4",
        "video/quicktime",
        "application/octet-stream",
    )
    shot_types: tuple[str, ...] = ("smash", "clear")
    environ: dict[str, str] = field(default_factory=dict)


def settings_from_env() -> Settings:
    env = dict(os.environ)
    defaults = Settings()
    model = env.get("MEDIAPIPE_POSE_MODEL_PATH", "").strip()
    pose3d = env.get("FORMCHECK_3D_MODEL_DIR", "").strip()
    private = env.get("FORMCHECK_PRIVATE_CORPUS_MANIFEST", "").strip()
    origins = env.get("FORMCHECK_COMPARE_CORS_ORIGINS", "").strip()
    return Settings(
        data_dir=Path(env.get("FORMCHECK_COMPARE_DATA_DIR", str(defaults.data_dir))),
        model_path=Path(model) if model else None,
        pose3d_model_dir=Path(pose3d) if pose3d else None,
        corpus_manifest=Path(env.get("FORMCHECK_CORPUS_MANIFEST", str(defaults.corpus_manifest))),
        private_corpus_manifest=Path(private)
        if private
        else (PRIVATE_MANIFEST if PRIVATE_MANIFEST.exists() else None),
        meaning_folder=MEANING_FOLDER,
        max_upload_bytes=int(env.get("FORMCHECK_COMPARE_MAX_UPLOAD_MB", "100")) * 1024 * 1024,
        ttl_seconds=int(env.get("FORMCHECK_COMPARE_TTL_SECONDS", str(defaults.ttl_seconds))),
        cors_origins=tuple(o.strip() for o in origins.split(",") if o.strip())
        or defaults.cors_origins,
        environ=env,
    )
