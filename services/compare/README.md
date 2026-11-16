# Badminton Movement Assistant: pose comparison service

This service implements the system in the HCP design doc *Badminton Movement Assistant — Design Document*. The user uploads a smash, the service compares it against a pre-processed reference swing, and it returns coaching tips grounded in the corpus.

```text
User uploads video -> Pose detection (both videos) -> DTW alignment -> Pose differences
  -> Semantic translation -> RAG retrieval -> Tip generation
  -> side-by-side skeleton-overlay videos + tips in the web app (/compare)
```

The service runs alongside the existing FormCheck stack (`services/api`, `services/worker`) and does not change it. It needs no database, Redis or object storage; all data is kept as flat JSON files.

## Components (design doc 5.2)

| Component | Module | Notes |
|---|---|---|
| Pose Detector | `pose.py` | MediaPipe Pose Landmarker via `packages/pose`. Runs on every frame. |
| Aligner | `dtw.py` | NumPy DTW with a Sakoe-Chiba band. Runs on standardized, mirror- and scale-invariant joint-angle features. |
| Diff Engine | `features.py`, `key_moments.py`, `diff.py` | Compares joint angles at DTW-matched key moments, then maps differences to coaching concepts. |
| RAG Retriever | `retrieval.py` | Searches the curated `corpus/` with the `formcheck_rag` index. |
| Tip Generator | `tips.py` | Uses a deterministic template by default, or Gemini when `GEMINI_API_KEY` and `GEMINI_MODEL` are set. |
| Comparison Viewer | `apps/web/src/pages/ComparePage.tsx` | Two independent players with canvas skeleton overlays and a tips panel. |

### How the open items were resolved

- **Joints and angles for the smash.** The service measures the hitting-arm elbow angle, arm elevation, wrist height relative to the shoulders, trunk turn, knee bend, and wrist drop after contact. Each one is measured in pixel space and normalized by torso length.
- **Key-moment detection.** MediaPipe does not track the racket or shuttle, so the service uses three body-only proxies:
  - **Contact:** the frame where the hitting wrist is highest.
  - **Racket-up:** the most flexed elbow in the second before contact.
  - **Follow-through:** the lowest wrist position in the half-second after contact.

  DTW runs only on the window from racket-up to follow-through, so idle footage at the start or end of a clip does not distort the alignment.
- **Rendering approach.** The overlay is an HTML canvas drawn over the video, using the landmarks returned by the backend.
- **Backend framework.** FastAPI.
- **Vector store.** No external vector store is used. The repo's in-memory `formcheck_rag` index is enough for a corpus this small.
- **Polling or synchronous.** Polling, as the design doc specifies.

### Fault rules (semantic translation)

Each fault fires when the difference from the reference passes a threshold. The thresholds are starting values for the human validation described in design doc 6.1. At most three faults are reported, ordered by severity.

| Fault | Moment | Fires when |
|---|---|---|
| late elbow extension at contact | contact | elbow ≥15° less extended than the reference |
| contact point lower than the reference | contact | wrist ≥0.3 torso lengths lower |
| hitting arm not raised fully overhead at contact | contact | arm elevation ≥15° lower |
| elbow held too low in the racket-up position | racket-up | arm elevation ≥20° lower |
| limited trunk rotation from racket-up to contact | contact | shoulder-width change ≥0.25 smaller |
| limited knee bend while loading | racket-up | knee ≥15° straighter |
| racket arm stops short after contact | follow-through | wrist drop ≥0.5 torso lengths smaller |

### Grounding

A tip quotes a sentence from a retrieved passage only when that sentence mentions the fault. Otherwise the tip gives the measurement alone and is marked `grounded: false`, with no citation.

The corpus has only one smash passage. The smash source says smash preparation "matches the other overhead shots", so preparation faults on a smash may cite the overhead-clear preparation passage. Those citations are labelled as shared preparation material. No passage in the corpus covers knee bend or the smash follow-through, so those faults are reported as measurements only.

### Tracking dropouts

MediaPipe often loses the hitting arm during the blurred part of the smash. Short gaps are interpolated for alignment, but faults are never judged on interpolated values. A rule is skipped in two cases:

- The metric was not actually tracked at its key moment.
- The key moment itself sits next to a tracking gap, so the true peak may have been missed.

The racket arm is chosen by elbow-flexion range rather than wrist height, so a raised non-racket arm doesn't confuse it.

## API (design doc 5.3)

| Method | Path | Notes |
|---|---|---|
| POST | `/api/upload` | multipart `video` (MP4/MOV, ≤100 MB) + `shot_type` (`smash` or `clear`) → `{video_id, status}` |
| GET | `/api/pose/{video_id}` | Works for user and reference videos. Returns `pose_data` once `status` is `done`. |
| POST | `/api/compare` | `{user_video_id, reference_video_id}`. Returns 400 if a video is not yet pose-processed, 404 for an unknown id. |
| GET | `/api/comparison/{id}` | Returns `frame_mapping`, `differences`, `tips`, `key_moment` and `key_moments`. |
| GET | `/api/reference-videos` | Lists pre-processed references. |

### Additions to the doc

- `GET /api/reference-videos/{id}/video` streams the reference footage. The doc's API had no other way to get it to the player.
- `video_url` on each reference entry.
- `width` and `height` on pose data. Without them, angles cannot be measured correctly on non-square frames.
- `key_moments`, which lists all three matched moments.
- `fault_id`, `fault_tags`, `phase` and `severity` on each difference.
- `grounded` on each tip.
- `GET /api/health`.

## Privacy

- Uploaded videos are deleted as soon as pose detection finishes. The browser plays the user's own local copy.
- User pose data and comparisons expire after `FORMCHECK_COMPARE_TTL_SECONDS` (default 3600). Expired data is swept on each upload or compare.
- Only fault text and corpus passages are sent to Gemini, and only when a key is configured. Video and pose data are never sent.
- Reference footage identifies a real person. The preprocessing CLI refuses to run without `--consent-confirmed`. Reference footage lives in the git-ignored data directory and must never be committed.

## Running locally

Run these commands from the repository root. Dependencies: the root `analysis` group (MediaPipe, OpenCV) plus `services/compare/requirements.txt`.

```powershell
pip install -r services/compare/requirements.txt
$env:PYTHONPATH = "services/compare;packages/pose;packages/rag/src"
$env:MEDIAPIPE_POSE_MODEL_PATH = (Resolve-Path '.local/models/pose_landmarker_full.task').Path
```

`.local/README.md` explains where to obtain the model.

Pre-process a reference once:

```powershell
python -m formcheck_compare.preprocess_reference path\to\smash.mov --label "Husky Badminton smash (side-on)" --shot-type smash --video-id ref_smash_side --consent-confirmed
```

Start the API:

```powershell
uvicorn formcheck_compare.api:app --port 8001
```

Start the web app in `apps/web`, then open http://127.0.0.1:5173/compare:

```powershell
npm run dev
```

Optional environment variables:

- `FORMCHECK_COMPARE_DATA_DIR` (default `.local/compare-data`)
- `FORMCHECK_COMPARE_CORS_ORIGINS`
- `FORMCHECK_COMPARE_MAX_UPLOAD_MB`
- `FORMCHECK_COMPARE_TTL_SECONDS`
- `GEMINI_API_KEY` and `GEMINI_MODEL`
- `VITE_COMPARE_API_BASE_URL` for the web app (default `http://localhost:8001`)

## Tests

Run from `services/compare`:

```powershell
..\..\.venv\Scripts\python -m pytest
```

The tests use synthetic stick-figure swings (`tests/synthetic.py`), so they need no video or model. Those swings exercise DTW under timing changes, idle padding, body scale and left-handed players, along with fault detection, retrieval, tips, and every API status code.

These tests do not cover MediaPipe on real footage, or whether the fault thresholds match expert judgment. Both need real consented smash clips and the human review described in design doc 6.1.
