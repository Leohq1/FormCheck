# 3D view of your swing: plan

Status: **approved 2026-12-25. Step 1 (3D in the service) is built and passed every mark below. Step 2 (the card) is built and tested in a desktop browser at phone and desktop size; the user approved its recording on 2026-12-25. Step 3 has first results. Step 4 is not started.** Branch `3d-pose-from-side-view`. This replaces the build steps in `docs/3d-pose-plan.md`, which used an older 3D method. The test history stays there.

## 1. In short

After a side-view upload, the Compare page shows a 3D stick figure of the player that can be turned by dragging, next to their own video. It is made with MeTRAbs.

- **It is a picture only.** The angles, checks, scores and tips do not use it.
- **The 2D side does not change.** MediaPipe still draws the skeleton on the video and feeds the checks.
- **Nobody waits for it.** The normal results appear first and the 3D figure follows, about 20 to 25 seconds after tracking finishes.
- **If 3D fails, the rest of the page still works.**

## 2. Does the 2D version use MeTRAbs too?

**Not in this version.** The two do different jobs:

| | MediaPipe (stays) | MeTRAbs (new) |
|---|---|---|
| Used for | Skeleton on the video, key moments, checks and tips | The 3D figure only |
| Runs on | The whole clip | About one second around the hit |
| Also gives | Where the player is, which MeTRAbs needs | |

MeTRAbs also gives flat joints, and near the hit they were better: the racket wrist was right in 49 of 49 marked frames, against 44 of 49 for MediaPipe. We still keep MediaPipe for 2D, because:

- **MeTRAbs is slow.** It takes about 0.6 seconds a frame, so a 5-second clip at 30 frames a second would take about a minute and a half.
- **It cannot replace MediaPipe by itself.** It needs to be told where the player is. On the full picture it got 0 of 49 wrists right.
- **The tip limits were set with MediaPipe.** Each tracker places joints slightly differently, so a swap means re-checking every limit. When we tried this with another tracker, the app picked the wrong arm in 2 of 10 swings.
- **Its licence is non-commercial**, so the core of the app should not depend on it.

Using its flat joints near the hit could be tested later as a separate change.

**What the player may notice:** the 2D skeleton and the 3D figure can disagree slightly, because they come from different models.

## 3. What the player sees

A new "Your swing in 3D" card on the Compare page, laid out like the recording that was approved:

- Their video frame, with the 3D figure below it on a phone or beside it on a wide screen.
- Drag to turn, pinch or scroll to zoom. Buttons: Your side, From the net, From behind, From above.
- Play, step and a slider that move the video and figure together, plus Racket-up, Contact and Follow-through buttons when those moments are inside the 3D part.
- Orange for the racket side, blue for the other side, yellow for the racket forearm.
- **Around the hit** (0.1 seconds either side) the racket arm is drawn dashed, with "The arm is a guess here".
- One line under the figure: "Estimated from one camera. The legs and the racket arm at the hit can be wrong."
- While it is being made: "Making your 3D view…". If it fails: "We couldn't make a 3D view for this clip."

No model names or other technical details appear on the page.

**It must work without a pro clip.** Compare refuses to run today, because no reference video is loaded. A "See my swing in 3D" button would upload the clip and show the video and 3D figure without a comparison or tips. When a pro clip is loaded later, its 3D figure is made once, when it is registered, and shown next to the player's.

## 4. How it works

```text
upload -> MediaPipe on the whole clip -> 2D results ready
                 |
                 +-> player's position + time of the hit
                        -> MeTRAbs on 0.6 s before to 0.4 s after the hit
                        -> light smoothing -> 3D figure ready -> delete the video
```

1. **Which part:** up to 30 frames a second, so about 31 frames. A 60 frames a second clip uses every second frame.
2. **Where the player is:** a box around the MediaPipe joints in each frame, with a 15% margin. If a frame has no joints, use the nearest frame that does.
3. **Smoothing:** the same light smoothing as in the test. It cut sudden depth jumps from 78 to 3 and kept the backswing forearm direction.
4. **Which arm is the racket arm:** the app's existing choice.
5. **No 3D** if the app cannot find an overhead swing or does not trust the moment of the hit.

### Changes in the code

| Where | Change |
|---|---|
| `services/compare/formcheck_compare/pose3d.py` (new) | Picks the frames, makes the box, runs the model, smooths |
| `services/compare/vendor/metrabs/` (new) | The model's code, about 2,200 lines, MIT licence included |
| `service.py`, `store.py` | Make 3D after the 2D result. Store it separately, expiring with the other user data |
| `api.py`, `schemas.py` | `GET /api/pose3d/{video_id}`: processing, done, failed or unavailable |
| `settings.py` | `FORMCHECK_3D_MODEL_DIR`. If it is not set, 3D is off and the page looks as it does today |
| `requirements-3d.txt` (new) | PyTorch and torchvision, separate so the app still runs without them |
| `apps/web/src/compare/Swing3D.tsx` (new), `ComparePage.tsx` | The card, drawn with the browser's own canvas, and the button that works without a pro clip |

Existing pose data, features, checks and tips are not touched.

### Privacy

The uploaded video is deleted today as soon as 2D tracking ends. It would now be kept **about 25 seconds longer**, until 3D finishes, then deleted even if 3D fails. Leftovers from a crash are removed by the existing one-hour clean-up, which runs at the next upload or comparison. Everything runs on this computer.

## 5. What it needs

- **Model:** 461.5 MB, already downloaded for the test. It goes in the ignored `.local/models` folder and is never committed.
- **PyTorch:** about 550 MB, installed in the coach's own ignored folder, `services/compare/.venv`. `services/compare/README.md` has the setup steps.
- **Memory:** about 1.2 GB in use while working, about 2 GB reserved at the peak. It is loaded for each clip in its own short-lived process, one clip at a time, so a crash cannot stop the app.
- **Licence:** the code is MIT, but the [authors say the models are for non-commercial use only](https://github.com/isarandi/metrabs). Fine for a private or free project. A paid app would need a different model.

## 6. What we know, and what we don't

| Racket forearm direction | MeTRAbs | Today's 3D from MediaPipe |
|---|---|---|
| Backswing, phone clips, judged by eye | 29 of 30 | 7 of 30 |
| Backswing, sensor player 01 | 31 of 33 | 11 of 33 |
| Backswing, sensor player 19 | 77 of 78 | 46 of 78 |
| **At the hit**, sensor players 01 and 19 | **39 of 43 and 5 of 34** | 17 of 43 and 9 of 34 |

**Checked for this plan:** the test got the player's position from a different tracker, which the app does not have. With the box from MediaPipe, MeTRAbs still got **29 of 30** forearms and **49 of 49** wrists right. Joints moved 1.3 cm in a typical frame and 2.4 cm at most. One fixed box for the whole swing got 28 of 30, so the box follows the player.

**Not known:**

- Left-handed players, other camera angles, a second person in view, and clips where MediaPipe loses the player. All ten phone clips were two right-handed players in one hall.
- The first 0.2 seconds of the planned section. On phone clips, only 0.4 seconds before the hit was viewed.
- How right the legs are. By eye they are sometimes too wide, bent or crossed.
- MeTRAbs did not pass every mark in the model test. No model did. That is why this is a picture only.

## 7. Steps

| Step | Work | Done when |
|---|---|---|
| **1. 3D in the service** | Model code, `pose3d.py`, storage, the new address, tests | Your ten clips pass the marks below, through the real service |
| **2. The 3D card** | Turnable figure, controls, messages, the button that works without a pro clip | It works by touch, mouse and keyboard at phone and desktop width. **You see a recording and approve it** |
| **3. New clips** | 3 to 5 swings the model has not seen, at least one left-handed or from a different angle if you can | You are happy with how they look |
| **4. Pro next to you** | 3D for a reference clip, two figures matched at the key moments | Needs a pro clip first |

### Step 3 so far (2026-12-25)

Three new videos of the same two players, cut into ten one-shot clips and run through the real app. The user finds the 3D good enough for now. The main thing to improve is the racket arm around the hit; next to try is footage at 60 fps or more, with every frame used, and a second camera on the net side.

- **Overhead swings:** 5 of 6 got a figure. The sixth starts about 0.3 s before the hit with the racket already up, so the app found no swing.
- **Other shots:** 3 of 4 were declined. The fourth, a soft shot in front with the hand above the shoulder, was accepted as an overhead swing. Its figure looks right, but smash checks would not suit it.
- **Seen from the camera side:** body parts are usually within 2 to 7 degrees of the 2D tracking.
- **Wrong in 3D:** about 0.1 s before the hit, when the racket hand drops behind the back, the forearm is drawn too level in at least two of the three swings by the player in white.
- **Wrong in 2D:** just after the hit in two swings, MediaPipe put the racket arm on the other arm, and the 3D figure was right. This may affect follow-through checks.
- **Still untested:** a left-hander, another camera angle, a new player.

### Pass marks for step 1

- Backswing forearm right in at least 28 of the 30 marked frames.
- 3D ready within 60 seconds after 2D for every one of the ten clips.
- 2D results, checks and tips exactly the same with 3D on, off or failing.
- The uploaded video is gone after success, failure and a model error.
- A missing model, no swing found and two uploads at once all behave as described above.

If a mark fails, stop and show the result before going further.

**Result, 2026-12-25, ten phone clips through the real service:** 29 of 30 forearms right; 3D ready 21.0 to 25.4 seconds after 2D; 2D results, checks and tips identical with 3D on, off and failing; every upload deleted; missing model, no swing and two uploads at once all behaved as described. The 3D model reserves about 2 GB at its peak (1.25 GB in use). With two uploads at once, the second waited about 50 seconds.

**Going back:** remove the `FORMCHECK_3D_MODEL_DIR` setting and restart.

## 8. What it will not do

- Change any tip, score or angle.
- Show the racket, shuttle, grip or wrist movement.
- Show jump height or movement around the court, because the figure is centred on the hips.

## 9. Decisions for you

1. **Is the app staying non-commercial?** The plan assumes yes.
2. **Is it fine to keep the uploaded video about 25 seconds longer?** Recommendation: yes. It never leaves this computer.
3. **Show 3D without a pro clip?** Recommendation: yes. Otherwise you could not use it today.
