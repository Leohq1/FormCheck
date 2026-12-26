# Better body tracking, without 3D: plan

Status: **Step 0 is built but not committed. Nothing else is built.** This is the smaller alternative to `docs/3d-pose-plan.md`.

The "tracker" is the part that finds the player's joints in each video frame. Today that is MediaPipe. The idea was to replace it with a newer one, RTMPose-m, and to hide the racket arm when it cannot be seen.

## 1. In short

**Recommendation: do Step 0 now, and pause the tracker swap. Leave arm hiding out.**

- **Step 0** fixes a mistake in the app we already have: it can judge the wrong moment as contact. It needs no new tracker and no licence.
- **On clear phone clips the current tracker is already decent.** The gain from RTMPose is mainly fewer large arm errors around the hit.
- **A straight swap would make the app worse today**, because the app then sometimes picks the wrong arm. This looks fixable.
- **Hiding the arm does not work well enough.** The rule we tested hid about a third of the correct wrists.
- **The licence of the trained RTMPose file is unclear**, which matters if the app goes public.

The swap makes more sense if you want the app to cope with blurry clips, where the difference was larger, and the licence question is settled.

## 2. Decisions for you

1. **Do Step 0 now?** Recommendation: yes.
2. **Pause the swap, or carry on in private?** Recommendation: pause. If blurry clips matter to you and the app stays private, carry on with step 1.
3. **Will the app be private, free and public, or paid?** Recommendation: settle this before any work past step 1. For a public app, stay with MediaPipe until the licence has an answer.
4. **If the swap goes ahead, can you film more swings?** We need new ones, including some blurry, some with the racket arm on the far side and some with a second person in view. Recommendation: yes.

## 3. What the player notices

- **After Step 0:** fewer false tips when tracking drops out around the hit. Those checks say "Not assessed" instead. Nothing changes on a clip that is tracked all the way through.
- **After a swap, if it goes ahead:** the stick figure's arm stays closer to the real arm, mostly around the hit. The small hand, foot and face lines disappear, but no check uses them.

**Not changing either way:** uploading, side-on filming, the seven checks, deletion of uploaded videos, Ask the coach and Practice sessions. There is still no racket or shuttle tracking, and a flat picture cannot show an elbow bending towards the camera.

## 4. Step 0: trust the contact moment only when it was seen

**Built, not committed.** "Today" below means before the fix. The final check used far more made-up swings than the table below: three speeds, 30 and 60 frames a second, both shots, and a gap in either clip.

| Gap | Cases with a false fault, before and after |
|---|---|
| Over 100 ms | 2,510, then 0 |
| 100 ms or less | 38, then 24, all in the fastest swing |

- The cost is close to the table below. For a 167 ms gap at 30 frames a second, contact checks were possible in 93% of cases, then 51%, and racket-up in 87%, then 22%.
- Swings without gaps, and all 90 pairings of the 10 phone swings for both shots, gave the same results as before.
- **Uneven frame timing:** gaps, and the half second and second they are looked for in, are timed by the clock and not by counting frames. Dropped video counts as a gap too.
- **Still open:** false faults remain when a long gap makes the app pick the wrong arm, when one leg is lost and the two legs bend differently, and when short gaps are broken up by single seen frames. If the arm has a second, lower peak more than half a second from the real hit, a gap over the real hit can also be missed. In a clip with uneven timing, a true 100 ms gap is sometimes not judged.

**What goes wrong.** The app takes contact to be the frame where the racket wrist is highest. If tracking is lost at that moment, it uses the highest frame it can still see. It then checks only one frame either side before trusting it, so it can judge a frame from before or after the hit.

**What the player would wrongly see.** Most often "late elbow extension at contact". It can also report a low contact point, an arm not raised, a low elbow at racket-up, too little knee bend or too little body turn, about a swing that was fine.

**When it happens today.** The racket wrist, or the whole player, has to be missing across the true contact. "Missing" means not found, or found with MediaPipe less than 0.5 sure on its scale of 0 to 1. In made-up swings:

- At normal speed, gaps up to about 130 ms caused no false faults. Some gaps from about 170 ms did.
- In a very fast swing, one gap of about 70 ms was enough.
- Separately, if only the elbow is missing at contact, the app can judge a filled-in elbow angle, because it accepts a value when the frame beside it was seen.

**How often this happens in real use is unknown.** It never happened in our 10 clear phone swings, so Step 0 would change nothing there. Blurry clips are more at risk: in an earlier test MediaPipe found the player in only 63% of frames near contact. Step 0 does not help when the tracker is confident but wrong.

**The fix**

1. If the wrist height is missing for more than 100 ms in a row, anywhere within half a second of the chosen contact, trust none of the three moments. The other two are found from contact.
2. If the elbow angle is missing for more than 100 ms in a row in the second before contact, do not trust racket-up.
3. Judge a value only if it was measured on that exact frame.

**What it buys and costs.** We moved a gap through every position in made-up swings at three speeds, with the wrist and elbow missing:

| Gap | False faults, today and after | Contact checks possible, today and after | Racket-up check possible, today and after |
|---|---|---|---|
| 100 ms | 1 of 189, then 1 | 94%, then 94% | 92%, then 92% |
| 167 ms | 4 of 183, then 0 | 93%, then 45% | 88%, then 24% |
| 500 ms | 15 of 153, then 0 | 77%, then 28% | 73%, then 9% |

So a long gap near the hit blocks many checks, even when contact itself was seen. A narrower rule kept more checks but let false faults through. We still recommend the strict one: a missed tip is safer than a wrong one. The very short gap in a very fast swing is not fixed.

**Tests:** gaps of 1 to 15 frames at every position, at several speeds, at 30 and 60 frames a second, for both shots, with the wrist, elbow, both or the whole body missing. No false fault for gaps over 100 ms, and no more than today for shorter ones. Clips without gaps give the same result as before.

**Size:** small. **Going back:** undo the change. No stored data is affected.

## 5. Phone-clip results

Ten swings by two players were marked by eye in 120 frames, 50 of them within 2 frames of contact. Distances are compared with the player's torso length, from shoulder to hip. "Right" means within a quarter of it. "Wrong" means more than 0.35 of it.

| | RTMPose | Current tracker |
|---|---|---|
| Racket wrist right near contact | 49 of 49 | 44 of 49 |
| Swings with the wrist not right in at least one frame near contact | 0 of 10 | 5 of 10 |
| Racket wrist wrong, all marked frames | 0 of 118 | 6 of 118 |
| Racket elbow right near contact | 97% | 89% |
| Error in the elbow angle as seen in the picture, all marked frames: typical | 7 degrees | 12 degrees |
| The same, for the worst tenth of frames | 19 degrees or more | 54 degrees or more |
| Knees and ankles right | 99 to 100% | 99% |
| Left and right flipped, whole clips | 3 frames | 4 frames |

We then ran the saved joints through the app's own code:

| | RTMPose | Current tracker |
|---|---|---|
| Correct racket arm chosen | 8 of 10 | 10 of 10 |
| Contact within 1 frame of the marked one | 8 of 10 | 10 of 10 |
| All three contact checks possible | 8 of 10 | 10 of 10 |
| Clips turned away | 2 | 0 |

- **The gain is smaller than it looks.** The current tracker's wrong wrists fell beside contact. On the frame the app chose as contact, its wrist was right in all 10 swings.
- **Wrong arm.** The app chooses the arm whose elbow angle varies most, from smallest to largest. One stray frame on the other arm can decide that. Ignoring the most extreme tenth at each end chose correctly in all 10 swings, with either tracker. That was tried after seeing these clips, so it needs new ones to confirm it. The current tracker came close to the same mistake in one swing, so this fix may be worth making even without a swap.
- **Repeat swings.** Comparing swings by the same player, the app reported faults in 23 of 288 checks with the current tracker, and 12 of 252 with RTMPose and the arm choice fixed. Some of these will be real differences between swings.
- **Hips.** The two trackers define the hip differently, by about 0.10 of the torso. RTMPose may be nearer the real joint. The shift changes arm raise, body lean and torso length, so clips from different trackers must never be compared.
- **Arm hiding.** The rule hid the arm when RTMPose's score for the elbow or wrist fell below three quarters of its usual level in that clip. It hid 40 of 118 correct wrists, and 8 of 10 swings lost at least one frame near contact. It did catch the few real errors, but there were too few to say how reliable that is.

**What these results cannot show.** RTMPose was given its starting box by hand, so finding the player automatically is untested. The marks came from an AI working by eye, and the elbow could not be marked in 15 of the 50 frames near contact. All clips had the same two players, one hall, a clean background and the racket arm nearest the camera.

On blurry side-on video with faces covered, the gap was wider: RTMPose placed 63% and 78% of joints within 12 cm for two players, against 47% and 32%.

## 6. Pass marks for a swap

These were written before the phone-clip results, and no number has been changed. Score at least 10 separate swings, both trackers on the same clips, with the app finding the player by itself. "Near contact" is about 70 ms either side of the hit, or 2 frames at 30 a second. A joint that is neither right nor wrong still counts in the total. Joints a person cannot see are counted separately.

| Mark | Phone clips so far, with a hand-set box |
|---|---|
| Follows the filmed player, never someone else, in every clip | **Cannot answer:** nobody else in view |
| Chooses the right racket arm in every clip | **Fails** |
| Racket wrist right near contact in at least 80% of frames, and better than today | **Meets** |
| Arms or legs swapped left to right in at most 5% of frames, and no more than today | **Unclear:** 1 against 0 in marked frames, 3 against 4 in whole clips |
| Contact, when the app trusts it, within about 70 ms of the marked one in every clip | **Fails**, because of the wrong arm |
| All three contact checks possible in at least 7 of 10 clips | **Meets** |
| Racket-up elbow check possible in at least 5 of 10 clips | **Meets:** 7 |
| Clips turned away: no more than today | **Fails** |
| A clip against its own flipped copy, tracked again: no faults, counting only clips with contact checks possible | **Not tested** |
| Time: no slower than today, and under 120 seconds for the longest clip | **Not tested** on these clips |

**Any failed mark means MediaPipe stays.** An app that assesses nothing would fail the marks on possible checks.

**Three marks no longer apply**, because arm hiding is out of the first version. They stay unchanged for any later rule: at most 10% of wrong wrists still shown, at most 10% of right wrists hidden, and at least 80% of unseeable wrists hidden. The tested rule failed the second. The other two could not be answered: there were no wrong wrists, and only 2 unseeable ones.

**How far to trust 10 swings.** Frames from one swing are alike, so 118 frames are far fewer than 118 separate tests. Even 10 perfect swings out of 10 could hide a problem that affects about one swing in four. The arm-hiding marks would need at least 30 frames of each kind, from at least 5 swings. Even then 10% is only 3 frames, so treat them as rough checks.

## 7. Steps if the swap goes ahead

| Step | Work | Size |
|---|---|---|
| **1. Test outside the app** | Find the player automatically, try the new way of choosing the arm, and settle how sure the tracker must be of a joint. Score on **new** clips. Stop if any mark it can test fails | Small to medium |
| **2. Add it behind a setting** | The new tracker, off by default. Tests are listed in section 9 | Medium |
| **3. Keep comparisons fair** | Refuse mixed trackers and re-process references. | Medium |
| **4. Re-check the advice limits** | See below. Then every pass mark, through the real app | Medium |
| **5. Switch** | Change the setting, re-process references, update the READMEs | Small |

**Later, only if a better rule passes: hiding the arm.** It cannot be tuned on clips with almost no arm errors. It needs clips where the arm really is hidden, and separate clips to confirm it.

**Advice limits.** All seven tip limits, the "enough of the clip seen" rule and the test for an overhead swing depend on the tracker, and the hip shift makes this check essential. Start with today's limits. Compare each clip with its flipped copy, and repeat swings by the same player. If ordinary variation is larger than a limit, raise it or switch off that check. Never lower one to get more tips. Confirm any change on different clips. Whether a limit makes coaching sense is a question for a coach.

**Going back:** set the tracker to MediaPipe, restart, and re-process the references. Their videos are kept. Do this with the new code, because older code cannot read the new data files.

## 8. Model file and licences

This is what the sources say. It is not legal advice.

- **File:** `rtmpose-m_simcc-body7_pt-body7_420e-256x192-e48f03d0_20230504.zip`, 50.8 MB, with a 54.3 MB model inside. It comes from the [official download](https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/rtmpose-m_simcc-body7_pt-body7_420e-256x192-e48f03d0_20230504.zip) listed in the [RTMPose README](https://github.com/open-mmlab/mmpose/tree/main/projects/rtmpose). It goes into `.local/models/` by hand and is never committed.
- **Code:** [Apache 2.0](https://github.com/open-mmlab/mmpose/blob/main/LICENSE).
- **Trained file:** we found no licence stated for it.
- **Training data:** AI Challenger, COCO, CrowdPose, MPII, sub-JHMDB, Halpe and PoseTrack18.
  - [MPII](https://www.mpi-inf.mpg.de/departments/computer-vision-and-machine-learning/software-and-datasets/mpii-human-pose-dataset/download) says "Commercial use is not allowed".
  - [COCO](https://github.com/cocodataset/cocodataset.github.io/blob/master/dataset/termsofuse.htm) labels are CC BY 4.0. It does not own the photos.
  - The [Halpe](https://github.com/Fang-Haoshu/Halpe-FullBody) and [CrowdPose](https://github.com/Jeff-sjtu/CrowdPose) pages state no licence. We could not find terms for the other three.
- **The author**, asked about commercial use, said he had [not checked the datasets' licences one by one](https://github.com/Tau-J/rtmlib/issues/65).
- **MediaPipe**, for comparison: its [model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20BlazePose%20GHUM%203D.pdf) puts the model under Apache 2.0.

**What it means:** private testing is low concern. A free public release is unclear. Do not assume a paid one is allowed. Whether a dataset's terms carry over to a model trained on it is a legal question these pages do not answer.

**No clean substitute found.** The [COCO version](https://github.com/open-mmlab/mmpose/blob/main/configs/body_2d_keypoint/rtmpose/coco/rtmpose_coco.md) avoids MPII by name, but its filename shows it also started from AI Challenger. The small person detectors often used with RTMPose were trained on [Human-Art](https://github.com/IDEA-Research/HumanArt), offered "for non-commercial purposes", so we would avoid them.

## 9. Code detail

Python files are in `services/compare/formcheck_compare/`, unless a path is given.

**Step 0**

- `key_moments.py`: `detect_moments` applies the two gap rules, using `features.measured` and the frame times, `features.times_ms`. `_tracked_around` stays.
- `features.py`: `measured_at` checks the exact frame. Its only caller is `_measured_ok` in `diff.py`.
- `service.py`: no change. `register_reference` already refuses a clip when a contact check cannot be made, so new references get the stricter rules too.
- Tests go in `services/compare/tests/test_trust.py`.

**Swap: files**

| File | Change |
|---|---|
| `pose.py` | Share frame reading between trackers. Add `build_extractor(settings)`, used by both `api.py` and `preprocess_reference.py`, which each create MediaPipe themselves today |
| `rtmpose.py` (new) | A second class behind the existing `PoseExtractor` interface |
| `packages/pose/formcheck_pose/mediapipe_estimator.py` | Return everyone found in a frame, not only the clearest person |
| `settings.py` | `FORMCHECK_TRACKER` (default `mediapipe`) and `FORMCHECK_RTMPOSE_MODEL_PATH` |
| `schemas.py`, `apps/web/src/compare/types.ts` | Optional `tracker` on `PoseData`, default `mediapipe` |
| `features.py` | `_hitting_side` ignores stray extreme angles |
| `service.py`, `api.py`, `preprocess_reference.py` | Refuse mixed trackers, list only matching references, add `--retrack` |

The older prototype (`services/worker`, `packages/biomechanics`) and the in-browser tracker (`apps/web/src/lib/poseTracker.ts`) stay as they are. `onnxruntime` is already in `services/compare/requirements.txt`.

**Swap: details that would break it**

- **Joint list.** RTMPose finds 17 points and MediaPipe 33. All twelve joints the checks use are in both. Keep 33 entries in the same order, with 16 empty, because `apps/web/src/compare/overlay.ts` looks them up by position.
- **Scores.** RTMPose scores are not probabilities and went above 1 in our tests, which `visibility` does not allow. Divide by the clip's 75th-percentile body-joint score and cap at 1, after the whole clip is read. **Open question for step 1:** whether the app's 0.5 `visibility` cut-off suits this scale. On the phone clips it dropped under 1% of body joints, so it does little.
- **Finding the player.** Use MediaPipe for the first box, take the largest person, then follow their joints. Look again if fewer than 8 of the 12 score above 0.3, and take the person nearest the last box. This adds no new file or licence. The original YOLOX-Nano detector is the backup.
- **Box.** Crop from the original frame, not the 640-pixel copy. Keep one box per upload for the whole clip. Set a minimum size, since the test took its minimum from the hand-set box.
- **Tests for step 2,** using a stand-in for the model file: joint order, scores above 1, nobody in the first frame, two people, clips over 120 frames, two uploads at once, missing files, old data. **For step 3:** mixed trackers refused, and a reference that no longer passes.
- **More than one person.** MediaPipe looks for two at most, and someone crossing could take over the box. Add filming advice: "Film with only one person in the picture."
- **Speed.** In earlier tests on this laptop, RTMPose ran at 33 to 34 frames a second and MediaPipe at 17 to 20. For the longest clip (1,800 frames) that works out at about 55 seconds against 90 to 106, before finding the player. The page stops waiting after 180 seconds.
- **Missing model file.** Uploads should fail with "Video analysis isn't set up yet." Today a wrong path stops the whole service. Never switch trackers for a single clip.

**Stored data**

- **References:** none are registered on this laptop yet. When one is, its video is kept, so a new `--retrack` option can process it again. It needs its own path, because `register_reference` would try to copy the video onto itself.
- **Uploads:** the video is deleted after tracking and the joint data expires after an hour. Nothing to convert.
- **Saved Practice sessions:** drill plans in the browser, with no tracking data.
- **Mixed trackers:** say "These two clips can't be compared. Upload yours again or pick another reference."

## 10. How this leaves 3D open

3D has not passed its tests, including on these phone clips, so it stays parked. A tracker behind a setting would suit it later. It would also need depth, either from running MediaPipe on every frame as well or from a separate model.
