"""Pipeline orchestration shared by the API and the reference preprocessing CLI."""

from __future__ import annotations

import logging
import shutil
import threading
import time
from pathlib import Path

from formcheck_compare.diff import ComparisonError, compare_poses
from formcheck_compare.pose import PoseExtractionError, PoseExtractor
from formcheck_compare.pose3d import NoSwing, Pose3DError, Pose3DMaker
from formcheck_compare.retrieval import CoachingRetriever
from formcheck_compare.schemas import (
    Check,
    ComparisonResponse,
    Pose3DResponse,
    PoseData,
    ShotType,
    Tip,
)
from formcheck_compare.store import JsonStore
from formcheck_compare.tips import TipGenerator

log = logging.getLogger(__name__)

POSE_3D_FAILED = "We couldn't make a 3D view for this clip."
DELETE_ATTEMPTS = 5
DELETE_WAIT_SECONDS = 0.2


class PipelineUnavailable(Exception):
    pass


class ReferenceRejected(Exception):
    """The footage would make a misleading reference; the message says why."""


def unassessed_checks(pose: PoseData, shot_type: ShotType) -> list[Check]:
    """Checks this footage cannot support, found by comparing it with itself."""
    try:
        result = compare_poses(pose, pose, shot_type)
    except ComparisonError as exc:
        raise ReferenceRejected(str(exc)) from exc
    return [check for check in result.checks if check.status == "not_assessed"]


class Pipeline:
    def __init__(
        self,
        store: JsonStore,
        extractor: PoseExtractor | None,
        retriever: CoachingRetriever,
        tips: TipGenerator,
        maker: Pose3DMaker | None = None,
    ) -> None:
        self.store = store
        self.extractor = extractor
        self.retriever = retriever
        self.tips = tips
        self.maker = maker  # None means the 3D view is off
        self._pose3d_lock = threading.Lock()

    def _require_extractor(self) -> PoseExtractor:
        if self.extractor is None:
            raise PipelineUnavailable(
                "Pose detection is not configured: set MEDIAPIPE_POSE_MODEL_PATH."
            )
        return self.extractor

    # Plain ``def`` so FastAPI runs it in the threadpool, not on the event loop.
    def process_upload(self, video_id: str, upload_path: Path) -> None:
        """Pose-detect an uploaded video, make its 3D view, and delete the video file."""
        with self.store.in_use(video_id):
            result: Pose3DResponse | None = None
            try:
                pose = self._detect_pose(video_id, upload_path)
                if pose is not None and self.maker is not None:
                    result = self._make_pose3d(self.maker, upload_path, pose)
            finally:
                self._delete_upload(video_id, upload_path)
            # Stored after the delete, so a finished 3D view means the video is gone.
            if result is not None:
                self._store_pose3d(result)

    def _detect_pose(self, video_id: str, upload_path: Path) -> PoseData | None:
        """Store the 2D result. Returns the pose, or None if it failed."""
        try:
            pose = self._require_extractor().extract(upload_path, video_id)
            self.store.put_pose(pose)
            if self.maker is not None:
                # Before "done", so a restart from here on reads as a failed 3D view.
                self._store_pose3d(Pose3DResponse(video_id=video_id, status="processing"))
            self.store.update_video(video_id, status="done", error=None)
            return pose
        except (PoseExtractionError, PipelineUnavailable) as exc:
            self.store.update_video(video_id, status="failed", error=str(exc))
        except Exception:
            log.exception("pose detection failed for %s", video_id)
            self.store.update_video(video_id, status="failed", error="Pose detection failed.")
        return None

    def _make_pose3d(
        self, maker: Pose3DMaker, upload_path: Path, pose: PoseData
    ) -> Pose3DResponse:
        """Make the 3D view, one clip at a time. Never raises: the 2D result stands alone."""
        video_id = pose.video_id
        try:
            with self._pose3d_lock:
                figure = maker.make(upload_path, pose)
            return Pose3DResponse(video_id=video_id, status="done", pose_3d=figure)
        except NoSwing:
            return Pose3DResponse(video_id=video_id, status="unavailable", reason="no_swing")
        except Pose3DError as exc:
            log.warning("3D view failed for %s: %s", video_id, exc)
        except Exception:
            log.exception("3D view failed for %s", video_id)
        return Pose3DResponse(video_id=video_id, status="failed", error=POSE_3D_FAILED)

    def _store_pose3d(self, result: Pose3DResponse) -> None:
        try:
            self.store.put_pose3d(result)
        except Exception:
            log.exception("could not store the 3D view for %s", result.video_id)

    @staticmethod
    def _delete_upload(video_id: str, upload_path: Path) -> None:
        """Delete the video. Windows refuses while another program has it open, so retry."""
        for attempt in range(DELETE_ATTEMPTS):
            if attempt:
                time.sleep(DELETE_WAIT_SECONDS)
            try:
                upload_path.unlink(missing_ok=True)
                return
            except OSError as exc:
                error = exc
        log.error("could not delete the upload for %s: %s", video_id, error)

    def pose3d_status(self, video_id: str) -> Pose3DResponse | None:
        """What the 3D view of a video is doing now, or None for an unknown video."""
        # The order matters: video, then in use, then the stored result. Read the other way
        # round, work that finished in between would look like work lost in a restart.
        record = self.store.get_video(video_id)
        if record is None:
            return None
        if record["status"] == "failed":
            return Pose3DResponse(video_id=video_id, status="unavailable", reason="no_pose")
        off = Pose3DResponse(video_id=video_id, status="unavailable", reason="off")
        if record["status"] == "processing" or self.store.is_in_use(video_id):
            if self.maker is None:
                return off
            return Pose3DResponse(video_id=video_id, status="processing")
        stored = self.store.get_pose3d(video_id)
        if stored is not None and stored.status == "processing":
            return Pose3DResponse(video_id=video_id, status="failed", error=POSE_3D_FAILED)
        return stored or off

    def run_comparison(self, comparison_id: str) -> None:
        record = self.store.get_comparison(comparison_id)
        if record is None:
            return
        try:
            user = self.store.get_pose(record["user_video_id"])
            reference = self.store.get_pose(record["reference_video_id"])
            if user is None or reference is None:
                raise ComparisonError("Pose data is no longer available; upload again.")
            result = compare_poses(user, reference, record["shot_type"])
            tips: list[Tip] = []
            for difference in result.differences:
                passages = self.retriever.retrieve(record["shot_type"], difference)
                tips.append(self.tips.generate(difference, passages))
            record.update(
                status="done",
                key_moment="contact_point",
                key_moments=[item.model_dump() for item in result.key_moments],
                frame_mapping=[item.model_dump() for item in result.frame_mapping],
                differences=[item.model_dump() for item in result.differences],
                checks=[item.model_dump() for item in result.checks],
                tips=[item.model_dump() for item in tips],
                error=None,
            )
        except ComparisonError as exc:
            record.update(status="failed", error=str(exc))
        except Exception:
            log.exception("comparison %s failed", comparison_id)
            record.update(status="failed", error="Comparison failed.")
        ComparisonResponse.model_validate(record)
        self.store.put_comparison(record)

    def register_reference(
        self,
        video_path: Path,
        *,
        label: str,
        shot_type: ShotType,
        video_id: str | None = None,
        allow_partial: bool = False,
        private_use: bool = False,
    ) -> str:
        """Pre-process a reference video once (design doc 5.2) and keep its footage.

        Nothing is stored unless the clip is usable: a reference with untracked contact
        would silently switch off the contact checks for every user.

        ``private_use`` records that the person has not given consent. The API then
        only offers the clip to a browser on this computer.
        """
        extractor = self._require_extractor()
        identifier = video_id or JsonStore.new_id("ref")
        pose = extractor.extract(video_path, identifier)
        gaps = unassessed_checks(pose, shot_type)
        for check in gaps:
            log.warning("reference %s: %s not assessed. %s", identifier, check.label, check.reason)
        if any(check.key_moment == "contact_point" for check in gaps) and not allow_partial:
            names = ", ".join(check.label.lower() for check in gaps)
            raise ReferenceRejected(f"These checks would be unavailable to every user: {names}.")
        folder = self.store.reference_dir(identifier)
        target = folder / f"video{video_path.suffix.lower()}"
        shutil.copyfile(video_path, target)
        self.store.put_pose(pose)
        self.store.put_video(
            {
                "video_id": identifier,
                "kind": "reference",
                "shot_type": shot_type,
                "label": label,
                "status": "done",
                "error": None,
                "video_file": str(target.relative_to(self.store.root)),
                "private_use": private_use,
            }
        )
        return identifier
