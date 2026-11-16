"""Flat JSON storage (design doc 5.4): no database, single-session data.

Layout under the data directory::

    uploads/<video_id>.<ext>       user video, deleted right after pose detection
    videos/<video_id>.json         status record (user or reference)
    poses/<video_id>.json          schema 1 pose output
    comparisons/<id>.json          comparison status + result
    references/<video_id>/video.*  pre-processed reference footage

User data expires after ``ttl_seconds`` (design doc 7.2: treat uploads as
ephemeral). Reference records never expire.
"""

from __future__ import annotations

import json
import os
import threading
import time
import uuid
from pathlib import Path
from typing import Any, Literal

from formcheck_compare.schemas import PoseData

Kind = Literal["user", "reference"]


class JsonStore:
    def __init__(self, root: Path, ttl_seconds: int = 3600) -> None:
        self.root = Path(root)
        self.ttl_seconds = ttl_seconds
        self._lock = threading.Lock()
        for folder in ("uploads", "videos", "poses", "comparisons", "references"):
            (self.root / folder).mkdir(parents=True, exist_ok=True)

    # ---- low level ---------------------------------------------------------------

    def _write(self, path: Path, payload: dict[str, Any]) -> None:
        tmp = path.with_suffix(path.suffix + f".{uuid.uuid4().hex}.tmp")
        tmp.write_text(json.dumps(payload), encoding="utf-8")
        os.replace(tmp, path)

    def _read(self, path: Path) -> dict[str, Any] | None:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return None
        return data if isinstance(data, dict) else None

    @staticmethod
    def new_id(prefix: str) -> str:
        return f"{prefix}_{uuid.uuid4().hex[:16]}"

    @staticmethod
    def _safe(identifier: str) -> str:
        if not identifier or not all(ch.isalnum() or ch in "_-" for ch in identifier):
            raise KeyError(identifier)
        return identifier

    # ---- videos ------------------------------------------------------------------

    def upload_path(self, video_id: str, suffix: str) -> Path:
        return self.root / "uploads" / f"{self._safe(video_id)}{suffix}"

    def reference_dir(self, video_id: str) -> Path:
        path = self.root / "references" / self._safe(video_id)
        path.mkdir(parents=True, exist_ok=True)
        return path

    def put_video(self, record: dict[str, Any]) -> None:
        record.setdefault("created_at", time.time())
        with self._lock:
            self._write(self.root / "videos" / f"{self._safe(record['video_id'])}.json", record)

    def update_video(self, video_id: str, **changes: Any) -> dict[str, Any]:
        with self._lock:
            path = self.root / "videos" / f"{self._safe(video_id)}.json"
            record = self._read(path)
            if record is None:
                raise KeyError(video_id)
            record.update(changes)
            self._write(path, record)
            return record

    def get_video(self, video_id: str) -> dict[str, Any] | None:
        try:
            return self._read(self.root / "videos" / f"{self._safe(video_id)}.json")
        except KeyError:
            return None

    def list_videos(self, kind: Kind) -> list[dict[str, Any]]:
        records = []
        for path in sorted((self.root / "videos").glob("*.json")):
            record = self._read(path)
            if record and record.get("kind") == kind:
                records.append(record)
        return records

    # ---- poses -------------------------------------------------------------------

    def put_pose(self, pose: PoseData) -> None:
        with self._lock:
            self._write(
                self.root / "poses" / f"{self._safe(pose.video_id)}.json", pose.model_dump()
            )

    def get_pose(self, video_id: str) -> PoseData | None:
        try:
            data = self._read(self.root / "poses" / f"{self._safe(video_id)}.json")
        except KeyError:
            return None
        return PoseData.model_validate(data) if data else None

    # ---- comparisons -------------------------------------------------------------

    def put_comparison(self, record: dict[str, Any]) -> None:
        record.setdefault("created_at", time.time())
        with self._lock:
            self._write(
                self.root / "comparisons" / f"{self._safe(record['comparison_id'])}.json", record
            )

    def get_comparison(self, comparison_id: str) -> dict[str, Any] | None:
        try:
            return self._read(self.root / "comparisons" / f"{self._safe(comparison_id)}.json")
        except KeyError:
            return None

    # ---- expiry ------------------------------------------------------------------

    def sweep(self, now: float | None = None) -> int:
        """Delete expired user data. Returns how many files were removed."""
        cutoff = (now or time.time()) - self.ttl_seconds
        removed = 0
        for path in (self.root / "videos").glob("*.json"):
            record = self._read(path)
            if not record or record.get("kind") != "user":
                continue
            if float(record.get("created_at", 0)) >= cutoff:
                continue
            video_id = str(record["video_id"])
            for target in [
                path,
                self.root / "poses" / f"{video_id}.json",
                *(self.root / "uploads").glob(f"{video_id}.*"),
            ]:
                if target.exists():
                    target.unlink()
                    removed += 1
        for path in (self.root / "comparisons").glob("*.json"):
            record = self._read(path)
            if record and float(record.get("created_at", 0)) < cutoff:
                path.unlink()
                removed += 1
        return removed
