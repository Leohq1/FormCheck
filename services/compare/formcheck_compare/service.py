"""Pipeline orchestration shared by the API and the reference preprocessing CLI."""

from __future__ import annotations

import logging
import shutil
from pathlib import Path

from formcheck_compare.diff import ComparisonError, compare_poses
from formcheck_compare.pose import PoseExtractionError, PoseExtractor
from formcheck_compare.retrieval import CoachingRetriever
from formcheck_compare.schemas import ComparisonResponse, Tip
from formcheck_compare.store import JsonStore
from formcheck_compare.tips import TipGenerator

log = logging.getLogger(__name__)


class PipelineUnavailable(Exception):
    pass


class Pipeline:
    def __init__(
        self,
        store: JsonStore,
        extractor: PoseExtractor | None,
        retriever: CoachingRetriever,
        tips: TipGenerator,
    ) -> None:
        self.store = store
        self.extractor = extractor
        self.retriever = retriever
        self.tips = tips

    def _require_extractor(self) -> PoseExtractor:
        if self.extractor is None:
            raise PipelineUnavailable(
                "Pose detection is not configured: set MEDIAPIPE_POSE_MODEL_PATH."
            )
        return self.extractor

    # Plain ``def`` so FastAPI runs it in the threadpool, not on the event loop.
    def process_upload(self, video_id: str, upload_path: Path) -> None:
        """Pose-detect an uploaded video, then delete the video file (ephemeral)."""
        try:
            pose = self._require_extractor().extract(upload_path, video_id)
            self.store.put_pose(pose)
            self.store.update_video(video_id, status="done", error=None)
        except (PoseExtractionError, PipelineUnavailable) as exc:
            self.store.update_video(video_id, status="failed", error=str(exc))
        except Exception:
            log.exception("pose detection failed for %s", video_id)
            self.store.update_video(video_id, status="failed", error="Pose detection failed.")
        finally:
            upload_path.unlink(missing_ok=True)

    def run_comparison(self, comparison_id: str) -> None:
        record = self.store.get_comparison(comparison_id)
        if record is None:
            return
        try:
            user = self.store.get_pose(record["user_video_id"])
            reference = self.store.get_pose(record["reference_video_id"])
            if user is None or reference is None:
                raise ComparisonError("Pose data is no longer available; upload again.")
            result = compare_poses(user, reference)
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
        self, video_path: Path, *, label: str, shot_type: str, video_id: str | None = None
    ) -> str:
        """Pre-process a reference video once (design doc 5.2) and keep its footage."""
        extractor = self._require_extractor()
        identifier = video_id or JsonStore.new_id("ref")
        folder = self.store.reference_dir(identifier)
        target = folder / f"video{video_path.suffix.lower()}"
        shutil.copyfile(video_path, target)
        pose = extractor.extract(target, identifier)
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
            }
        )
        return identifier
