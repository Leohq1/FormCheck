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
| Pose Detector | `pose.py` | MediaPipe Pose Landmarker via `packages/pose`. Samples up to 60 fps, using each frame's real timestamp. |
| 3D view | `pose3d.py`, `pose3d_worker.py` | Optional. Makes a 3D figure of the second around the hit, after the 2D result. It is a picture only: checks and tips never use it. |
| Aligner | `dtw.py` | NumPy DTW with a Sakoe-Chiba band, anchored at the key moments found in both swings. Runs on standardized, mirror- and scale-invariant joint-angle features. |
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

  DTW runs only on the window from racket-up to follow-through, so idle footage at the start or end of a clip does not distort the alignment. Within that window it is forced through every moment tracked in both videos. Without that, a user with a low contact is matched to a reference frame from before its own contact, which hides the fault.
- **Rendering approach.** The overlay is an HTML canvas drawn over the video, using the landmarks returned by the backend.
- **Backend framework.** FastAPI.
- **Vector store.** No external vector store is used. The repo's in-memory `formcheck_rag` index is enough for a corpus this small.
- **Polling or synchronous.** Polling, as the design doc specifies.

### Fault rules (semantic translation)

Each fault fires when the difference from the reference passes a threshold. The thresholds are starting values for the human validation described in design doc 6.1. At most three faults are reported, ordered by severity.

Every check returns `ok`, `fault` or `not_assessed` in `checks`, so the page never presents "could not see it" as "it was fine".

| Fault | Moment | Fires when |
|---|---|---|
| late elbow extension at contact | contact | elbow ≥15° less extended than the reference |
| contact point lower than the reference | contact | wrist ≥0.3 torso lengths lower |
| hitting arm not raised fully overhead at contact | contact | arm elevation ≥15° lower |
| elbow held too low in the racket-up position | racket-up | arm elevation ≥20° lower |
| limited trunk rotation from racket-up to contact | contact | shoulder-width change ≥0.25 smaller |
| limited knee bend while loading | racket-up | knee ≥15° straighter |
| racket arm stops short after contact (clear only) | follow-through | wrist drop ≥0.5 torso lengths smaller |

The follow-through rule is off for smashes because the smash source describes a short follow-through.

### Grounding

A tip quotes a sentence from a retrieved passage only when that sentence mentions the fault. Otherwise the tip gives the measurement alone and is marked `grounded: false`, with no citation.

Every smash check except knee bend now has a smash source: two KNSU teaching guides (CC BY-SA 4.0) for contact and preparation, and two CC BY 4.0 motion-capture studies for trunk rotation. Eleven more CC BY 4.0 passages cover arm timing, jump height, landing, shoulder pain and pose-measurement limits; none of them carries a fault tag that the compare page looks up, so they do not appear in tips yet. No openly licensed source was found for knee bend, for the smash or the clear, so with the open corpus alone that fault is reported as a measurement only.

**Private passages.** If `data/private-corpus/sources.json` exists, the service searches it together with the open corpus. That folder is in the repository, and holds approved passages written in our own words from cited sources that are mostly not openly licensed. With it, all 13 smash and clear checks get a quoted tip, including knee bend. Set `FORMCHECK_PRIVATE_CORPUS_MANIFEST` to use another path. Without the folder, the service uses only the open corpus. No coach has checked the private passages. If a Gemini key is configured, retrieved private passages are sent to Gemini like any others.

**Ask the coach.** `POST /api/ask` with `{"question": "..."}` (300 characters at most) returns a direct answer, practical steps and the source passages behind them. Questions are not logged. AI answers are kept in memory until the service stops, under a hash of the question, so a repeat is instant. The route depends on the question:

- **Pain and injury questions** get only NHS passages for the named joint and advice on when to get help. They are recognised by a word list, so unusual phrasing can be missed.
- **Rules and kit questions** (scoring, strings, rackets, shoes) are declined unless the private library covers them. Brands, prices and results are always declined.
- **Everything else** is written by Gemini when a key is set. It gets the 12 closest passages, plus the two closest prepared answers as notes, and answers the exact question. A reply is thrown away if it cites no passage or contains a number its passages and notes do not.
- **Without a key, or if Gemini fails**, the closest prepared answer is shown, then the closest passages, then "no good source". `data/private-corpus/answers.json` holds 255 prepared answers, each with sample phrasings and the passages it came from. To add or change one, edit that file and restart the service.

Questions are matched by words and by meaning. The meaning part needs a small language model that runs locally (see `.local/README.md`). Without it, unusual wording is missed more often.

To turn on Gemini, put `GEMINI_API_KEY=your-key` in `services/compare/.env` (git-ignored) and restart. `GEMINI_ASK_MODEL` changes the model from `gemini-3.5-flash-lite`, which answered in one to six seconds when tested on 2026-12-24. Larger models took 10 to 40 seconds or were overloaded. Every question except pain, off-topic and repeated ones, and the passages used to answer it, is then sent to Google. The free tier allowed 15 questions a minute when tested. Above that, the prepared answers are used. On Google's free tier they may be used to improve its products.

**Practice sessions.** `POST /api/practice-session` with `{"request": "...", "minutes": 30 | 60 | 90, "players": "alone" | "partner" | "group", "level": "beginner" | "intermediate" | "experienced"}` returns a warm-up, drills, a game (unless alone) and a cool-down that add up to the chosen length. Only `request` is required; the rest is read from its text, then defaults to 60 minutes with a partner. Requests are not logged.

- Exercises come only from the cards in `data/private-corpus/drills.json` (152 cards), each written from the passages in its `sources`. Without that file every request gets "no drills".
- With an AI key, the AI picks card ids and writes the title and summary. A reply with an unknown id, or a number nobody gave it, is rejected. Otherwise rules pick the best-matching cards.
- Injury wording gets the same help text as Ask the coach and never reaches the AI.
- `/api/ask` also returns `session`, a suggestion for answers about a shot, movement or fitness. It is built by the rules, so it adds no AI request.

`data/private-corpus/disagreements.json` lists topics where sources conflict, and `ask-eval.json` holds labelled questions for the passage search. Without the private folder there are no prepared answers and only the open corpus is searched, so far fewer questions get an answer.

If a smash preparation fault ever finds no smash passage, retrieval falls back to the overhead-clear preparation passage and labels the citation as shared preparation material.

The sources added on 2026-12-22 have not been checked by a person yet. See `corpus/manifests/README.md`.

### Tracking dropouts

MediaPipe often loses the hitting arm during the blurred part of the smash. Gaps are interpolated for alignment, but faults are never judged on interpolated values. A check is skipped if any of these is true in either clip:

- A value it needs was not tracked on that exact frame.
- A key moment it uses sits right next to a tracking gap, so the true peak may have been missed.
- The wrist height is missing for more than 100 ms in a row, and any of that gap is within half a second of contact. This skips every check, because the other two moments are found from contact.
- The elbow angle is missing for more than 100 ms in a row, and any of that gap is in the second before contact. This skips the checks that use racket-up.

The cost is that one long gap near the hit switches off many checks, even if contact itself was seen. We accept that because a missed tip is safer than a wrong one. The 100 ms limit comes from made-up swings, not real video. Gap length is measured from the time stamped on each frame, so it holds up when a phone records at an uneven rate, and dropped video counts as a gap too.

A clip is rejected if the racket wrist never rises above the shoulders or barely moves, because it holds no overhead swing to compare.

The racket arm is chosen by elbow-flexion range rather than wrist height, so a raised non-racket arm doesn't confuse it.

## API (design doc 5.3)

| Method | Path | Notes |
|---|---|---|
| POST | `/api/upload` | multipart `video` (MP4/MOV, ≤100 MB) + `shot_type` (`smash` or `clear`) → `{video_id, status}` |
| GET | `/api/pose/{video_id}` | Works for user and reference videos. Returns `pose_data` once `status` is `done`. |
| GET | `/api/pose3d/{video_id}` | The 3D view. `status` is `processing`, `done`, `failed` or `unavailable`. `reason` says why it is unavailable: `off`, `no_swing` or `no_pose`. Not in the doc. |
| POST | `/api/compare` | `{user_video_id, reference_video_id}`. Returns 400 if a video is not yet pose-processed, 404 for an unknown id. |
| GET | `/api/comparison/{id}` | Returns `frame_mapping`, `differences`, `tips`, `key_moment` and `key_moments`. |
| GET | `/api/reference-videos` | Lists pre-processed references. |

### Additions to the doc

- `GET /api/reference-videos/{id}/video` streams the reference footage. The doc's API had no other way to get it to the player.
- `video_url` on each reference entry.
- `width` and `height` on pose data. Without them, angles cannot be measured correctly on non-square frames.
- `key_moments`, which lists all three matched moments.
- `checks`, the outcome of every technique check with a reason when it was not assessed.
- `fault_id`, `fault_tags`, `phase` and `severity` on each difference.
- `grounded` on each tip.
- `GET /api/health`, which also says whether pose detection and the 3D view are on.

## Privacy

- Uploaded videos are deleted as soon as pose detection finishes. With the 3D view on, they are kept until that finishes too, then deleted even if it fails. Clips take turns, so a clip that is waiting is kept longer. The browser plays the user's own local copy.
- User pose data, 3D views and comparisons expire after `FORMCHECK_COMPARE_TTL_SECONDS` (default 3600). Expired data, and files left behind by a crash, are swept on each upload or compare once they are that old.
- Only fault text and corpus passages are sent to Gemini, and only when a key is configured. Video and pose data are never sent.
- Reference footage identifies a real person. The preprocessing CLI refuses to run unless you state `--consent-confirmed`, or `--private-use-only` when there is no consent on record. The API only offers a private clip to a browser on the computer running the service, and the page marks it "Private use". Remove private clips before sharing or hosting the app: delete `videos/<id>.json`, `poses/<id>.json` and `references/<id>/` from the data directory. Reference footage lives in the git-ignored data directory and must never be committed.

## Running locally

Run these commands from the repository root with Python 3.12. Git ignores the `.venv` folder: everyone makes their own from the package list, because the installed files are large and only fit the kind of computer they were installed on.

```powershell
python -m venv services/compare/.venv
services\compare\.venv\Scripts\Activate.ps1
pip install -r services/compare/requirements.txt
$env:PYTHONPATH = "services/compare;packages/pose;packages/rag/src"
$env:MEDIAPIPE_POSE_MODEL_PATH = (Resolve-Path '.local/models/pose_landmarker_full.task').Path
```

`.local/README.md` explains where to obtain the model.

**Add the pro clips.** The repository holds no footage, so `/compare` has nobody to compare with until you add clips. `pro-clips.json` lists four pro swings: a video link plus the times and crop to cut.

1. Install [ffmpeg](https://ffmpeg.org/download.html).
2. Download each whole video yourself into one folder, at 720p or better, keeping the YouTube id in the file name. Two of them are full matches of over an hour, so allow about 3 GB.

   | Player | Shot | Video |
   |---|---|---|
   | Lee Chong Wei | Smash | https://www.youtube.com/watch?v=f9vRfyV_tZU |
   | Lee Zii Jia | Smash | https://www.youtube.com/watch?v=IittbXCgxm8 |
   | Kunlavut Vitidsarn | Clear | https://www.youtube.com/watch?v=jsG9swdBk4s |
   | An Se Young | Clear | https://www.youtube.com/watch?v=99riPBazzfk |

3. Cut and add them:

```powershell
python -m formcheck_compare.add_pro_clips path\to\downloads
```

It says which videos are missing and skips players already added, so you can run it again. A different download quality can shift the key moments by a few frames. The clips are added for private use only (see Privacy). Afterwards you can delete the downloads.

**Add your own clip.** Pre-process a reference once:

```powershell
python -m formcheck_compare.preprocess_reference path\to\smash.mov --label "Husky Badminton smash (side-on)" --shot-type smash --video-id ref_smash_side --consent-confirmed
```

Use `--private-use-only` instead of `--consent-confirmed` for footage of someone who has not agreed, such as a public video you study on your own computer.

The command refuses a clip whose contact could not be tracked, since that would switch off the contact checks for every user. It prints a warning for any other check the clip cannot support. `--allow-partial` overrides the refusal.

Every registered reference appears as a card on `/compare`, named by its `--label`. To offer another player, register another clip.

**Slow-motion footage must be sped back up first.** Key moments are searched in real seconds (up to 1 s before contact), so a slowed clip hides the preparation. Trim to one swing and divide the timestamps by the slow-motion factor, for example 4x:

```powershell
ffmpeg -ss 0 -t 4.7 -i slow.mp4 -vf "setpts=PTS/4" -r 60 -an reference.mp4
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

- `FORMCHECK_3D_MODEL_DIR` (see below; the 3D view is off without it)
- `FORMCHECK_COMPARE_DATA_DIR` (default `.local/compare-data`)
- `FORMCHECK_COMPARE_CORS_ORIGINS`
- `FORMCHECK_COMPARE_MAX_UPLOAD_MB`
- `FORMCHECK_COMPARE_TTL_SECONDS`
- `GEMINI_API_KEY` and `GEMINI_MODEL`
- `VITE_COMPARE_API_BASE_URL` for the web app (default `http://localhost:8001`)

### 3D view (optional)

1. Install PyTorch into the same `.venv`. It takes about 550 MB:

   ```powershell
   pip install -r services/compare/requirements-3d.txt
   ```

2. Download the model (461 MB) from its author, [MeTRAbs](https://github.com/isarandi/metrabs), and unpack it into the ignored `.local/models` folder. It is not in this repository, because it is large and **for non-commercial use only**.

   ```powershell
   curl.exe -L -o .local/models/metrabs.tar.gz https://bit.ly/metrabs_l_pt
   tar -xzf .local/models/metrabs.tar.gz -C .local/models
   ```

   The copy tested here is 461,490,715 bytes, SHA-256 `a43f245db7f26a696ccfaa37b8ecaabe3ce9e428f61ceb0e48d50be62965b417`.

3. Point the service at it, then start or restart the service in the same window. The setting lasts until the window is closed:

   ```powershell
   $env:FORMCHECK_3D_MODEL_DIR = (Resolve-Path '.local/models/metrabs_eff2l_384px_800k_28ds_pytorch').Path
   ```

4. Open http://localhost:8001/api/health. It shows `"pose_3d": true` when the 3D view is on. If the model or PyTorch is missing, the service log says the 3D view is off, and everything else still works.

To turn it off, remove the setting and restart.

With 3D on, an uploaded video is kept until its 3D view is finished, then deleted. **The model is for non-commercial use only**, so a paid app would need a different one.

## Tests

Run from `services/compare` with the virtual environment active:

```powershell
python -m pytest
```

The tests use synthetic stick-figure swings (`tests/synthetic.py`), so they need no video or model. Those swings exercise DTW under timing changes, idle padding, body scale and left-handed players, along with fault detection, retrieval, tips, and every API status code.

These tests do not cover MediaPipe on real footage, or whether the fault thresholds match expert judgment. Both need real consented smash clips and the human review described in design doc 6.1.
