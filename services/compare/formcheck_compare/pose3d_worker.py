"""Runs the 3D model on one clip, as a separate process started by ``pose3d.py``.

Reads a JSON job on standard input and writes a JSON result on standard output:

    {"video", "model_dir", "width", "height", "give_up_seconds",
     "frames": [{"frame_index", "box": [x, y, width, height]}]}
    -> {"frames": [{"frame_index", "joints": [[x, y, z] * 12]}]}

Boxes are in pixels. Joints are in cm from the camera: x right, y down, z away from it.
It must not import ``formcheck_compare``: it is run by path, with a bare environment.
"""

from __future__ import annotations

import faulthandler
import importlib
import json
import os
import pickle
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np

VENDOR = Path(__file__).resolve().parents[1] / "vendor"
THREADS = 6
# Without the camera's own numbers, the model's authors assume this view angle.
FIELD_OF_VIEW = 55
SKELETON = "smpl_24"
# In the order of POSE_3D_JOINT_IDS.
JOINTS = "lsho rsho lelb relb lwri rwri lhip rhip lkne rkne lank rank".split()


class _SafeUnpickler(pickle.Unpickler):
    """Loads plain numpy numbers and nothing else, so a model file cannot run code."""

    def find_class(self, module: str, name: str) -> Any:
        if name == "scalar" and module in ("numpy.core.multiarray", "numpy._core.multiarray"):
            return importlib.import_module("numpy._core.multiarray").scalar
        if (module, name) == ("numpy", "dtype"):
            return np.dtype
        raise pickle.UnpicklingError(f"refused {module}.{name}")


def load_model(folder: Path) -> tuple[Any, list[int]]:
    """The model, and where the twelve joints are in its output."""
    sys.path.insert(0, str(VENDOR))
    import torch
    from metrabs import efficientnet, metrabs, multiperson_model, util

    torch.set_num_threads(min(THREADS, os.cpu_count() or 1))
    config = util.get_config(folder / "config.yaml")
    if config.efficientnet_size != "l" or config.affine_weights:
        raise ValueError("this is not the 3D model the app was tested with")
    with open(folder / "skeleton_infos.pkl", "rb") as file:
        skeletons = _SafeUnpickler(file).load()
    joints = np.load(folder / "joint_info.npz", allow_pickle=False)
    backbone = torch.nn.Sequential(
        efficientnet.PreprocLayer(), efficientnet.efficientnet_v2_l().features
    )
    info = util.JointInfo(joints["joint_names"], joints["joint_edges"])
    model = metrabs.Metrabs(backbone, info).eval()
    side = config.proc_side
    with torch.no_grad():  # one empty picture sets the size of the last layer
        model((torch.zeros(1, 3, side, side), torch.eye(3)[None]))
    weights = torch.load(folder / "ckpt.pt", weights_only=True, map_location="cpu", mmap=True)
    model.load_state_dict(weights, strict=True, assign=True)
    matrix = np.load(folder / "joint_transform_matrix.npy", allow_pickle=False)
    estimator = multiperson_model.Pose3dEstimator(model, skeletons, matrix).eval()
    names = [str(name) for name in skeletons[SKELETON]["names"]]
    return estimator, [names.index(name) for name in JOINTS]


def infer(estimator: Any, columns: list[int], bgr: Any, box: list[float]) -> Any:
    """Twelve joints in cm. The box may reach outside the picture."""
    import torch

    image = torch.from_numpy(np.ascontiguousarray(bgr[:, :, ::-1].transpose(2, 0, 1)))
    with torch.inference_mode():
        result = estimator.estimate_poses(
            image,
            torch.tensor(box, dtype=torch.float32)[None],
            default_fov_degrees=FIELD_OF_VIEW,
            num_aug=1,
            antialias_factor=1,
            skeleton=SKELETON,
        )
    return result["poses3d"][0].numpy()[columns].astype(np.float64) / 10.0


def read_frames(video: str, wanted: set[int], size: tuple[int, int]) -> Iterator[tuple[int, Any]]:
    """Full-size pictures, numbered by counting reads exactly as ``pose.py`` does."""
    import cv2

    capture = cv2.VideoCapture(video)
    try:
        for index in range(max(wanted) + 1):
            ok, bgr = capture.read()
            if not ok or bgr is None:
                raise ValueError(f"the video ended before frame {index}")
            if index in wanted:
                if (bgr.shape[1], bgr.shape[0]) != size:
                    raise ValueError("the picture size differs from the pose data")
                yield index, bgr
    finally:
        capture.release()


def run(job: dict[str, Any]) -> dict[str, Any]:
    boxes = {int(item["frame_index"]): item["box"] for item in job["frames"]}
    estimator, columns = load_model(Path(job["model_dir"]))
    frames = [
        {"frame_index": index, "joints": infer(estimator, columns, bgr, boxes[index]).tolist()}
        for index, bgr in read_frames(job["video"], set(boxes), (job["width"], job["height"]))
    ]
    return {"frames": frames}


def main() -> None:
    # Libraries may print, so the result gets the real output and they get the error stream.
    output = os.fdopen(os.dup(1), "w", encoding="utf-8")
    os.dup2(2, 1)
    job = json.load(sys.stdin)
    # The app stops a slow worker itself. This is for when the app has gone.
    faulthandler.dump_traceback_later(job["give_up_seconds"], exit=True)
    result = run(job)
    with output:
        json.dump(result, output)


if __name__ == "__main__":
    main()
