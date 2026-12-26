"""Flat JSON storage (design doc 5.4): no database, single-session data.

Layout under the data directory::

    uploads/<video_id>.<ext>       user video, deleted once pose detection and 3D end
    videos/<video_id>.json         status record (user or reference)
    poses/<video_id>.json          schema 1 pose output
    pose3d/<video_id>.json         3D view status + result
    comparisons/<id>.json          comparison status + result
    references/<video_id>/video.*  pre-processed reference footage

User data expires after ``ttl_seconds`` (design doc 7.2: treat uploads as
ephemeral). Reference records never expire.
"""

from __future__ import annotations

import json
import logging
import os
import threading
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Literal

from formcheck_compare.schemas import Pose3DResponse, PoseData

log = logging.getLogger(__name__)

Kind = Literal["user", "reference"]


class JsonStore:
    def __init__(self, root: Path, ttl_seconds: int = 3600) -> None:
        self.root = Path(root)
        self.ttl_seconds = ttl_seconds
        # Reads take the lock too: Windows refuses to replace or delete a file while it is open.
        self._lock = threading.RLock()
        self._in_use: set[str] = set()
        for folder in ("uploads", "videos", "poses", "pose3d", "comparisons", "references"):
            (self.root / folder).mkdir(parents=True, exist_ok=True)

    # ---- low level ---------------------------------------------------------------

    def _write(self, path: Path, payload: dict[str, Any]) -> None:
        tmp = path.with_suffix(path.suffix + f".{uuid.uuid4().hex}.tmp")
        tmp.write_text(json.dumps(payload), encoding="utf-8")
        with self._lock:
            os.replace(tmp, path)

    def _read(self, path: Path) -> dict[str, Any] | None:
        try:
            with self._lock:
                text = path.read_text(encoding="utf-8")
            data = json.loads(text)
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

    # ---- 3D view -----------------------------------------------------------------

    def put_pose3d(self, result: Pose3DResponse) -> None:
        path = self.root / "pose3d" / f"{self._safe(result.video_id)}.json"
        self._write(path, result.model_dump())

    def get_pose3d(self, video_id: str) -> Pose3DResponse | None:
        try:
            data = self._read(self.root / "pose3d" / f"{self._safe(video_id)}.json")
        except KeyError:
            return None
        return Pose3DResponse.model_validate(data) if data else None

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

    # ---- work in progress --------------------------------------------------------

    @contextmanager
    def in_use(self, video_id: str) -> Iterator[None]:
        """Mark a video as being worked on, so ``sweep`` leaves its files alone."""
        with self._lock:
            self._in_use.add(video_id)
        try:
            yield
        finally:
            with self._lock:
                self._in_use.discard(video_id)

    def is_in_use(self, video_id: str) -> bool:
        with self._lock:
            return video_id in self._in_use

    # ---- expiry ------------------------------------------------------------------

    def sweep(self, now: float | None = None) -> int:
        """Delete expired user data. Returns how many files were removed.

        Videos being worked on, and files another program has open, are left for a later sweep.
        """
        cutoff = (now or time.time()) - self.ttl_seconds
        with self._lock:
            return (
                self._sweep_videos(cutoff)
                + self._sweep_orphaned_pose3d()
                + self._sweep_crash_leftovers(cutoff)
                + self._sweep_comparisons(cutoff)
            )

    @staticmethod
    def _remove(path: Path) -> bool:
        """Delete one file, or log why not. A locked file must not stop the sweep."""
        try:
            path.unlink()
        except FileNotFoundError:
            return False
        except OSError as exc:
            log.warning("could not delete old file %s yet: %s", path.name, exc)
            return False
        return True

    def _sweep_videos(self, cutoff: float) -> int:
        removed = 0
        for path in (self.root / "videos").glob("*.json"):
            record = self._read(path)
            if not record or record.get("kind") != "user":
                continue
            if float(record.get("created_at", 0)) >= cutoff:
                continue
            video_id = str(record["video_id"])
            if video_id in self._in_use:
                continue
            # The record goes last: if another program holds a file open, the next sweep retries.
            for target in [
                *(self.root / "uploads").glob(f"{video_id}.*"),
                self.root / "poses" / f"{video_id}.json",
                self.root / "pose3d" / f"{video_id}.json",
                path,
            ]:
                if self._remove(target):
                    removed += 1
                elif target.exists():
                    break
        return removed

    def _sweep_orphaned_pose3d(self) -> int:
        """Delete 3D files whose video record is gone."""
        removed = 0
        for path in (self.root / "pose3d").glob("*.json"):
            if path.stem in self._in_use or (self.root / "videos" / path.name).exists():
                continue
            removed += self._remove(path)
        return removed

    def _sweep_crash_leftovers(self, cutoff: float) -> int:
        """Delete old uploads without a video record, and old half-written files.

        Going by age spares an upload that is still being received.
        """
        leftovers = [
            path
            for path in (self.root / "uploads").iterdir()
            if path.stem not in self._in_use
            and not (self.root / "videos" / f"{path.stem}.json").exists()
        ]
        for folder in ("videos", "poses", "pose3d", "comparisons"):
            leftovers.extend((self.root / folder).glob("*.tmp"))
        removed = 0
        for path in leftovers:
            try:
                old = path.stat().st_mtime < cutoff
            except OSError:  # gone, or not readable now
                continue
            if old:
                removed += self._remove(path)
        return removed

    def _sweep_comparisons(self, cutoff: float) -> int:
        removed = 0
        for path in (self.root / "comparisons").glob("*.json"):
            record = self._read(path)
            if record and float(record.get("created_at", 0)) < cutoff:
                removed += self._remove(path)
        return removed
