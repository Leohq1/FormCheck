"""Pre-process a reference video once, ahead of time (design doc 5.2).

Example::

    python -m formcheck_compare.preprocess_reference path/to/smash.mov \
        --label "Husky Badminton smash (side-on)" --shot-type smash --consent-confirmed

``--consent-confirmed`` is required: the reference footage identifies a real
person, so their informed consent must be on record first (design doc 7.2).
The video and its pose data are stored under the data directory, which is
git-ignored. Never commit reference footage.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from formcheck_compare.pose import MediaPipeExtractor, PoseExtractionError
from formcheck_compare.retrieval import CoachingRetriever
from formcheck_compare.service import Pipeline, ReferenceRejected, unassessed_checks
from formcheck_compare.settings import settings_from_env
from formcheck_compare.store import JsonStore
from formcheck_compare.tips import TemplateTipGenerator


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("video", type=Path)
    parser.add_argument("--label", required=True)
    parser.add_argument("--shot-type", choices=("smash", "clear"), default="smash")
    parser.add_argument("--video-id", help="Optional stable id, e.g. ref_smash_side")
    parser.add_argument(
        "--consent-confirmed",
        action="store_true",
        help="The person in the video gave informed consent for this use.",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Accept footage whose contact could not be fully tracked.",
    )
    args = parser.parse_args(argv)
    if not args.consent_confirmed:
        print("Refusing: confirm consent with --consent-confirmed.", file=sys.stderr)
        return 2
    settings = settings_from_env()
    if settings.model_path is None:
        print("Set MEDIAPIPE_POSE_MODEL_PATH to the Pose Landmarker .task file.", file=sys.stderr)
        return 2
    pipeline = Pipeline(
        store=JsonStore(settings.data_dir, settings.ttl_seconds),
        extractor=MediaPipeExtractor(settings.model_path),
        retriever=CoachingRetriever(settings.corpus_manifest),
        tips=TemplateTipGenerator(),
    )
    try:
        video_id = pipeline.register_reference(
            args.video,
            label=args.label,
            shot_type=args.shot_type,
            video_id=args.video_id,
            allow_partial=args.allow_partial,
        )
    except (ReferenceRejected, PoseExtractionError) as exc:
        print(f"Not registered: {exc}", file=sys.stderr)
        if isinstance(exc, ReferenceRejected):
            print(
                "Use a sharper or better-lit clip, or --allow-partial to accept missing "
                "contact checks.",
                file=sys.stderr,
            )
        return 1
    pose = pipeline.store.get_pose(video_id)
    gaps = unassessed_checks(pose, args.shot_type) if pose else []
    for check in gaps:
        print(f"Warning: {check.label} will not be assessed. {check.reason}", file=sys.stderr)
    frames = pose.frame_count if pose else 0
    print(f"Registered reference {video_id} ({frames} frames) in {settings.data_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
