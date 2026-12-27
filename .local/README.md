# Models and clips on your own computer

Git ignores everything in this folder except this file. Nothing here is downloaded automatically.

| File | Needed for | Where to get it |
|---|---|---|
| `models/pose_landmarker_full.task` | Reading any video (required) | Below |
| `models/all-MiniLM-L6-v2/` | Better matching in Ask the coach (optional, 23 MB, Apache 2.0) | `onnx/model_quantized.onnx` and `vocab.txt` from https://huggingface.co/Xenova/all-MiniLM-L6-v2 |
| `models/metrabs_eff2l_384px_800k_28ds_pytorch/` | The 3D view (optional, 461 MB, non-commercial use only) | "3D view" in `services/compare/README.md` |
| `compare-data/` | Made by the coach service: reference clips and short-lived results | "Add the pro clips" in `services/compare/README.md` |

## Body-tracking model

The full float16 Pose Landmarker model is Apache 2.0, published by MediaPipe:

`https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task`

The copy downloaded on 2026-10-18 is 9398198 bytes with SHA-256
`5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1`.

Tell the service where it is, from the repository root:

```powershell
$env:MEDIAPIPE_POSE_MODEL_PATH = (Resolve-Path '.local/models/pose_landmarker_full.task').Path
```

## Clips

Only use footage you have permission for, and keep a private note of that permission. Do not commit videos, frames or saved pose data.
