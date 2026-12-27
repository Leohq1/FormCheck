"""Cut the pro swings listed in ``pro-clips.json`` out of videos you downloaded.

Example::

    python -m formcheck_compare.add_pro_clips path/to/downloads

The repository holds only links and cut settings, never footage. Download each video
yourself and keep its YouTube id in the file name, which is how it is recognised.
Every clip is added for private use only: no consent from the players is on record.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2

from formcheck_compare import preprocess_reference
from formcheck_compare.settings import settings_from_env
from formcheck_compare.store import JsonStore

RECIPE = Path(__file__).resolve().parents[1] / "pro-clips.json"
VIDEO_SUFFIXES = {".mp4", ".mov", ".mkv", ".webm"}


class CannotCut(Exception):
    """The downloaded video does not match the recipe, or cutting it failed."""


def find_download(folder: Path, youtube_id: str) -> Path | None:
    """The newest video in ``folder`` with the id in its name."""
    matches = [
        path
        for path in folder.iterdir()
        if youtube_id in path.name and path.suffix.lower() in VIDEO_SUFFIXES and path.is_file()
    ]
    return max(matches, key=lambda path: path.stat().st_mtime, default=None)


def cut_filter(clip: dict, width: int, height: int) -> str:
    """The ffmpeg filter for one clip, scaled to the size that was downloaded."""
    scale = width / clip["source_size"][0]
    if abs(height - clip["source_size"][1] * scale) > 2:
        raise CannotCut(f"it is {width}x{height}, a different shape from the original video")
    x, y, w, h = (round(value * scale) for value in clip["crop"])
    out_w, out_h = clip["output_size"]
    steps = [f"crop={min(w, width - x)}:{min(h, height - y)}:{x}:{y}"]
    steps.append(f"scale={out_w}:{out_h}:flags=lanczos")
    if "gamma" in clip:
        steps.append(f"eq=gamma={clip['gamma']}")
    if "slowed_by" in clip:
        steps.append(f"setpts=PTS/{clip['slowed_by']},fps=60")
    return ",".join(steps)


def cut(clip: dict, source: Path, target: Path) -> None:
    video = cv2.VideoCapture(str(source))
    width, height = (
        int(video.get(prop)) for prop in (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT)
    )
    fps, frames = (video.get(prop) for prop in (cv2.CAP_PROP_FPS, cv2.CAP_PROP_FRAME_COUNT))
    video.release()
    if not (width and height and fps):
        raise CannotCut("it could not be read as a video")
    if frames / fps < clip["start"] + clip["seconds"]:
        raise CannotCut("it is too short. Download the whole video, not a trimmed part")
    command = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    command += ["-ss", str(clip["start"]), "-t", str(clip["seconds"]), "-i", str(source)]
    command += ["-vf", cut_filter(clip, width, height), "-an", "-c:v", "libx264", "-crf", "16"]
    command += ["-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target)]
    done = subprocess.run(command, capture_output=True, text=True, errors="replace")
    if done.returncode:
        raise CannotCut(f"ffmpeg failed: {done.stderr.strip()[-300:]}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path, help="The folder holding the downloaded videos.")
    folder = parser.parse_args(argv).folder
    if not folder.is_dir():
        print(f"There is no folder at {folder}.", file=sys.stderr)
        return 2
    if shutil.which("ffmpeg") is None:
        print("Install ffmpeg first: it cuts the videos.", file=sys.stderr)
        return 2
    settings = settings_from_env()
    if settings.model_path is None:
        print("Set MEDIAPIPE_POSE_MODEL_PATH to the Pose Landmarker .task file.", file=sys.stderr)
        return 2
    store = JsonStore(settings.data_dir, settings.ttl_seconds)
    problems = 0
    for clip in json.loads(RECIPE.read_text(encoding="utf-8")):
        name = f"{clip['label']} ({clip['shot_type']})"
        if store.get_video(clip["video_id"]):
            print(f"{name}: already added")
            continue
        source = find_download(folder, clip["youtube_id"])
        if source is None:
            problems += 1
            print(
                f"{name}: not found. Download https://www.youtube.com/watch?v="
                f"{clip['youtube_id']} and keep {clip['youtube_id']} in the file name.",
                file=sys.stderr,
            )
            continue
        print(f"{name}: cutting {source.name}")
        with tempfile.TemporaryDirectory() as scratch:
            target = Path(scratch) / "swing.mp4"
            try:
                cut(clip, source, target)
            except CannotCut as exc:
                problems += 1
                print(f"{name}: {source.name} was not used because {exc}.", file=sys.stderr)
                continue
            args = [str(target), "--label", clip["label"], "--shot-type", clip["shot_type"]]
            args += ["--video-id", clip["video_id"], "--private-use-only"]
            problems += preprocess_reference.main(args) != 0
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
