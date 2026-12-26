# 3D swing from one side-view video: feature plan

Status: **parked on 2026-12-25. Step 1 did not pass (four tests, results below); nothing has been built.** The smaller version without 3D is planned in `docs/better-tracking-plan.md`. **A newer model, MeTRAbs, has since done much better on the racket forearm: see `docs/3d-view-plan.md`, which replaces the steps below.** Step 4 still needs its own approval. Branch `3d-pose-from-side-view`.

## Goal

The player uploads one side-view clip, as they do now. FormCheck works out where each joint is in 3D, relative to the hips, for every tracked frame. The player can turn the swing around and see it from the front or above, and the app can measure body turn properly.

## What the player gets

1. A **3D view** on the Compare page: two stick figures, "You" and "Reference", that can be turned by dragging. Buttons for Side, Front and Top.
2. It plays in step with the videos and the Racket-up, Contact and Follow-through buttons.
3. Joints the camera could not see well are drawn faded, so a guess never looks like a measurement.
4. Later, once tested: better technique checks, mainly shoulder and hip turn.

Uploading does not change, and the video is still deleted after tracking.

## Where we are today

- The tracker already installed returns 3D joints in metres, centred on the hips (`pose_world_landmarks`). `packages/pose/formcheck_pose/mediapipe_estimator.py` ignores them and keeps only the flat ones.
- Every check in `features.py` is measured on the flat picture. An elbow bent towards the camera therefore looks straighter or more bent than it is.
- "Trunk rotation" is a stand-in: how much the shoulders appear to widen. Real 3D would replace it with an angle.
- No reference clip is registered yet, so there is nothing old to convert.

## How it would work

```text
clip -> tracker (flat joints + rough 3D joints)
     -> clean-up (below)
     -> 3D joints per frame, each with a confidence
     -> 3D view, and later the technique checks
```

One camera cannot see depth directly; it has to be estimated. The clean-up uses what we do know:

1. **Trust the picture for left-right and up-down.** Those come from the video itself. Only depth comes from the 3D estimate, so the side view always matches the clip.
2. **Bones do not change length.** Work out one length per limb for the whole clip. If a forearm looks short in the picture, it must be pointing towards or away from the camera, which gives the amount of depth. The 3D estimate only decides which way.
3. **Smooth gently.** Remove jitter without flattening the fast part of the swing.
4. **Be honest about gaps.** Low-confidence joints are marked. As today, nothing is judged on a filled-in value.
5. **Same direction for everyone.** Turn both players to face the same way and mirror left-handers, so the figures can be compared.

The 3D estimator sits behind one small interface, so it can be swapped without touching the rest.

## Which 3D estimator

This laptop has no NVIDIA graphics card, which rules out the heaviest models here.

| Option | For | Against |
|---|---|---|
| **A. The tracker we already have** | Nothing to download, no extra tracking pass, runs on this laptop | I found no direct accuracy test of its 3D output for one camera. Depth is reported to be noisy |
| **B. Add a "lifter"** (MotionAGFormer or MotionBERT-Lite) that turns the flat joints of many frames into 3D | Uses the whole movement, not one frame at a time. Small enough to be worth trying without a graphics card. Code is labelled Apache 2.0 | A download. Poor on fast sports unless retrained. The licence of the trained files is not stated |
| **C. Full-body models** (GVHMR, WHAM, SAM 3D Body) | Strongest in research | Built for graphics cards. GVHMR limits commercial use, and WHAM needs body files with a separate licence |

**Recommendation: start with A plus the clean-up, and test B against it on real clips. Move to B only if it is clearly better.** Keep C for later, if the app gets a server with a graphics card.

## How accurate to expect

No study I found measured a badminton smash from one side-view phone clip. The nearest evidence:

- Four single-camera 3D methods, everyday movements: average joint-angle error of **about 9 to 12 degrees** ([Medrano-Paredes et al.](https://arxiv.org/abs/2510.02264)). Our tracker was not one of them.
- Tennis, five strong models: joint positions differed by **about 11 cm** between camera angles, with hands and feet the worst ([CalTennis](https://arxiv.org/abs/2606.20542)).
- Running, athletics and figure skating: after retraining on sport, 3D followed the true arm angles better than flat tracking did (correlation 0.90 against 0.75). It was **worse for speed** (0.28 against 0.47) ([AthletePose3D](https://arxiv.org/abs/2503.07499)).

Our checks fire at differences of 15 to 20 degrees, which is not far above those errors. So 3D goes into the picture first, and into the coaching tips only after it passes a test.

## What it will not do

- Track the racket or shuttle, grip, wrist snap or forearm roll.
- Measure joint speed reliably.
- See an arm hidden behind the body. That stays a guess, and is drawn as one.
- Show where the player is on court. Positions are relative to the hips, so the jump is not shown as height in the first version.

## Steps

Each step ends with something to look at, and stops there if it does not work.

### 1. Test on real clips (decides the rest)

- Run A, and B if its download is approved, on 3 to 5 real smashes.
- Film at least one swing with **two phones**, one from the side and one from the front. The side clip makes the 3D; the front clip shows whether it was right.
- Report the elbow, knee, shoulder-turn and hip-turn error, limb-length wobble, dropouts around contact, and processing time.
- **Go on if** the 3D figure, turned to face front, visibly matches the front video at all three key moments. **Stop and rethink if** it does not.

Test clips found online (two MultiSenseBadminton players downloaded, kept outside the repository):

| Source | What it has | Limits |
|---|---|---|
| [MultiSenseBadminton](https://springernature.figshare.com/collections/MultiSenseBadminton_Wearable_Sensor_Based_Biomechanical_Dataset_for_Evaluation_of_Badminton_Performance/6725706/1), CC0 | Forehand clears filmed from the front and the side, plus body-sensor joint positions, for most of 25 players | Clears, not smashes. 640 x 480 at 30 fps. The sensors are themselves an estimate |
| [CalTennis](https://huggingface.co/datasets/demalenk/caltennis), CC BY-NC | Tennis from 2 to 6 synchronised cameras, 60 fps | Tennis, players 13 to 17 m away, no true joint positions |
| [BadmintonGRF](https://github.com/KenyaNiu/BadmintonGRF) | Badminton from 8 cameras at 120 fps, with motion capture | Videos only by application |

#### First test result (2026-12-24): not good enough yet

Two MultiSenseBadminton players, one expert and one beginner, 21 forehand clears from the side camera, checked against their body sensors from 1 second before contact to half a second after. Median error (90th percentile in brackets), degrees:

| Measure | Flat, as today | Tracker's 3D | 3D after clean-up |
|---|---|---|---|
| Hitting elbow | 31 (66) | 31 (53) | 27 (55) |
| Hitting arm height | 24 (63) | 15 (46) | 19 (53) |
| Knee | 12 (27) | 13 (31) | 16 (36) |
| Shoulder turn | not measured | 26 (113) | 24 (104) |
| Hip turn | not measured | 17 (84) | 20 (81) |

- The tracker, not only the depth, is the weak part. It found the player in 78% of frames, and 63% near contact. It swapped left and right in 14% of the frames it did find.
- For most measures the 3D was no closer than guessing one fixed pose for the whole swing.
- Turned to face front, the beginner's contact pose looked right. The expert's did not: the hitting arm collapsed.
- A 0.1 second timing slip explains only a small part of this.
- The clip-by-clip clean-up did not help overall, because it starts from wrong joints.

The footage is harsher than a normal upload: 640 x 480, 30 fps, a player about 120 pixels tall, and a black box over the face, which this tracker uses to find people. So this does not show how a good phone clip would do. The body sensors are also an estimate.

The depth method was then tested alone, on 60 swings with joint positions taken from the sensors and flattened to a side view. Median error in degrees, flat -> cleaned 3D (expert / beginner):

| Measure | Perfect flat joints, depth guess off by about 10 cm | More realistic mix of errors |
|---|---|---|
| Hitting elbow | 30 -> 6 / 30 -> 7 | 27 -> 14 / 28 -> 11 |
| Hitting arm height | 6 -> 3 / 30 -> 3 | 8 -> 6 / 27 -> 6 |
| Knee | 5 -> 6 / 12 -> 6 | 5 -> 26 / 10 -> 19 (worse) |

- The clean-up helps the elbow and arm height. It should not replace the flat knee angle.
- At contact, the expert's elbow was better flat than in 3D, because the arm was already side-on to the camera.
- Shoulder and hip turn gained little or nothing in the realistic mix, and an off-angle camera adds its error directly to them.
- Even the realistic mix is easier than real video. The real tracker's depth error has not been measured separately.

#### Second test result (2026-12-24): RTMPose tracks better, 3D still not good enough

RTMPose-m (50.8 MB, Apache 2.0 code, licence of the trained file not stated) on the same 21 side-view swings. Both trackers were given a hand-set area around the player and scored the same way. Swaps are judged on the flat picture here, so the current tracker's figure differs from the first test.

| | Current tracker | RTMPose-m |
|---|---|---|
| Player found | 78% | 100% |
| Player found near contact | 63% | 100% |
| Left and right swapped (of frames found) | 29% | 8% |
| Swapped near contact | 43% | 16% |
| Joints within 12 cm of the sensors | 39% | 64% |
| Hitting wrist within 12 cm near contact | 4% | 14% |
| Speed on this laptop | 17 to 20 frames a second | 33 to 34 |

Angles against the sensors, median error in degrees, with the depth guess still from the current tracker:

| Measure | RTMPose, flat | RTMPose, 3D | Perfect flat joints, same depth guess |
|---|---|---|---|
| Hitting elbow | 32 | 25 | 15 |
| Hitting elbow near contact | 38 | 33 | 8 |
| Hitting arm height | 17 | 15 | 7 |
| Knee | 10 | 11 | 16 |
| Shoulder turn | not measured | 33 | 8 (but 141 at the 90th percentile) |

- RTMPose is the better tracker on this footage, but it still misplaces the hitting arm around contact, above all for the expert's faster swing.
- The last column shows the depth guess is good enough for the hitting arm. The flat position of the arm is what limits it.
- Shoulder and hip turn are not usable from this method.
- At 30 frames a second the arm is a blur near contact, and the black box can cover the hitting hand. A clear 60 frames a second clip has not been tested.

**Conclusion:** use RTMPose rather than the current tracker for 3D, but do not build yet. Test it on a clear phone clip first. If that passes, start with the turnable view and the hitting arm, and leave out body turn.

#### Can the blurry clips be cleaned up? (2026-12-24): no real gain

The same clips were enlarged, sharpened and converted to 60 frames a second with motion-based in-between frames, then tracked again with RTMPose.

| | Original | Sharpened | Sharpened, 60 fps |
|---|---|---|---|
| Joints within 12 cm | 64% | 64% | 66% |
| Joints within 12 cm near contact | 54% | 54% | 55% |
| Hitting wrist within 12 cm near contact | 14% | 11% | 13% |
| Left and right swapped | 8% | 6% | 5% |

In-between frames are blends of the frames either side, so they add no new detail where the arm is already a blur. An AI video enhancer was not tested; it would be guessing the arm's position.

Sharper clips found (not downloaded):

- Pexels [8058174](https://www.pexels.com/video/a-woman-playing-badminton-8058174/) and [8058176](https://www.pexels.com/video/athletic-woman-playing-badminton-8058176/): one player, whole body, overhead swings, up to 4K, apparently about half speed. No measured joints, and the camera moves, so these can only be judged by eye.
- [ASPset-510](https://github.com/anibali/aspset-510), public domain: sports movements from three cameras at 50 fps, with 3D joints. Whether it has overhead swings is not confirmed. The test videos are one 1.39 GB file.

#### Third test result (2026-12-24): sharp clips, and a timing correction

**Timing correction.** In the tests above, player 19's video was up to 0.2 s out of step with the body sensors in some side-view swings, because the alignment followed whichever wrist was higher. The left arm and the legs agree on one fixed offset per recording, so everything on the side view was scored again. **These numbers replace the earlier side-view ones.** The front view was not re-checked. The sharpening comparison used the old timing, equally for all three versions.

| Side view, corrected | Player 01 | Player 19 |
|---|---|---|
| Joints within 12 cm: RTMPose / current tracker | 63% / 47% | 78% / 32% |
| Hitting wrist within 12 cm near contact: RTMPose / current | 19% / 8% | 11% / 0% |
| Left and right swapped: RTMPose / current | 13% / 17% | 3% / 30% |
| Elbow error, flat then 3D (RTMPose) | 27 then 25 degrees | 41 then 24 degrees |
| Arm height error, flat then 3D | 13 then 12 degrees | 14 then 15 degrees |
| Knee error, flat then 3D | 12 then 10 degrees | 7 then 12 degrees |

The verdict does not change: 3D elbow is still no better than guessing one fixed pose (15 and 21 degrees).

**Sharp clips** (Pexels 8058174 and 8058176, four swings, graded by eye; no measured joints):

- RTMPose had the hitting wrist right in 34 of 36 frames around contact, with no whole-body left/right swap.
- When the body hides the hitting arm, it invents a position: 0 of 22 frames right in the first backswing of 8058174. This right-handed player faces left, so the racket arm is on the far side from the camera.
- None of the four contacts is side-on, so a sharp side-on contact is still untested.
- The 3D shows a believable body turn, but the elbow jumped up to 113 degrees in one frame.

**Trying to fix the arm.** A revised depth step removed the jumps, but was not more accurate: knees got about 12 degrees worse on player 19, in all 11 swings. It is not adopted. Worth keeping is an "arm not visible" flag based on RTMPose's own confidence. On the clip it had not seen, it caught 21 of 22 wrong wrists and hid none of the 55 right ones. On the blurry sensor clips it was weak. Gaps longer than about 2 frames should be hidden, not filled in.

**ASPset-510 is ruled out.** Its 60 test clips hold one serve-like swing, a few throws and no recognisable badminton overhead, and its own arm lengths go wrong during most of the fast swings.

**Still needed:** a sharp side-on clip with the racket arm nearest the camera (a right-hander facing the right edge of the picture), ideally filmed from the front at the same time. No free one was found online.

#### Fourth test result (2026-12-25): short phone clips, 3D does not pass

Ten overhead swings by two right-handed players, 720p at 30 frames a second, side-on, racket arm nearest the camera. Joints were marked by eye in 120 frames before any tracker was run. The player's position was set by hand for RTMPose. There is no measured 3D for these clips.

**Tracking is good.** Around contact, RTMPose had the racket wrist right (within a quarter of the torso length) in 49 of 49 frames, and the current tracker in 90%. Typical flat elbow error against the marks was 7 and 12 degrees.

**3D is not good enough to show.**

- **Forearm direction.** In the 14 clearest backswing frames, where the racket visibly passes behind the arm, the two 3D methods pointed the forearm the wrong way in 13 and 14. All 14 are from one player.
- **Checked against body sensors**, the depth source had the backswing forearm direction right in 41% of frames for player 01 and 81% for player 19.
- **No simple rule fixes it.** The true direction differs between the two sensor players, so always flipping it would be wrong. Shoulder and elbow limits usually allow both directions: with perfect flat joints they could decide in 0% (01) and 41% (19) of backswing frames, below the 50% bar set beforehand.
- **Direction alone would not be enough** on the blurry sensor clips: given the true direction, the 3D elbow is still 19 and 20 degrees off, and one fixed guess is 15 and 18.
- 3D elbow around contact and 3D knee did no better than the flat angles. Shoulder turn was 16 to 20 degrees off by eye. Hip turn was too sensitive to small tracking errors.

**The "arm not visible" flag** hid 40 of 118 correct racket wrists on these clear clips when applied frame by frame. There were too few wrong ones to say how well it catches them.

**What could reopen this:** a sharp test set filmed from the side and the front at the same time, or a different 3D method. Two ideas are untested: following the forearm direction through time, and detecting when the racket passes behind the arm.

### 2. Produce 3D joints in the service

- Keep the tracker's 3D output (`packages/pose`), add the clean-up as a new `pose3d.py`, and add optional 3D joints and confidence to the pose data. Old data without them still loads.
- Tests: a made-up 3D swing, flattened to a side view and rebuilt; constant limb lengths; left-handers; missing joints; clips with no 3D.

### 3. 3D view on the Compare page

- Turnable figures with Side, Front and Top buttons, synced to the videos, working by touch and keyboard, at phone width too. Drawn with the browser's own canvas, so no new library.
- If 3D is unavailable for a clip, the page looks as it does today.

### 4. Better checks (separate approval)

- Compute elbow, knee and arm angles, shoulder turn, hip turn and the difference between them in 3D, **next to** the current values, without changing any tip.
- Move a check to 3D only if its error in step 1 is under half the size that triggers it. The rest stay as they are.
- The hitting elbow and arm height are the first candidates. Shoulder turn was the original choice, but the first test did not support it.

## Decisions needed

1. **Test clips.** Can you film 3 to 5 smashes, with at least one from two phones at once? Without them, step 1 cannot say whether the 3D is right.
2. **Option B.** May it be downloaded for the test? I would confirm the exact file, size and licence with you first.
3. **Where it goes.** I assume the Compare page, next to the videos, not a page of its own.

## Risks

| Risk | What we do |
|---|---|
| Depth is wrong during the fastest part | Fixed limb lengths, faded joints, and no tips from 3D until tested |
| It looks more exact than it is | A line under the view: "Estimated from one camera" |
| The filming angle is not quite side-on | Include one badly angled clip in step 1, and see how far it can be off |
| Processing gets slower | Option A adds no second tracking pass; B is timed in step 1 before we choose it |
| Reference clips are still missing | You can still see your own swing in 3D; the side-by-side needs a registered reference |
