# Shoulder and arm in the overhead swing (draft)

Status: draft for approval. Not in the RAG corpus. Forehand smash first, clear second. Hips, trunk and legs are covered separately.

## How to read this

**Evidence labels.** *Measured*: a motion-capture or similar study. *Review*: authors summarising other work. *Coaching*: a manual or teaching text with no data behind the specific cue. *Inference*: our own reasoning, not a source.

**Most measured smash data comes from small groups of skilled men hitting maximal jump smashes.** Correlations show what went with faster smashes in that group. They do not show that changing a joint angle makes a given player faster, and they say little about beginners or clears.

**What one side-on phone clip can and cannot show**

- Visible: shoulder, elbow and wrist positions in the picture plane, so an apparent elbow angle, an apparent arm raise and wrist height.
- Not measurable: rotation of the upper arm about its own length, forearm pronation, shoulder-blade movement, grip, racket angle, or the true instant of contact.
- Projection: an arm that points partly toward or away from the camera looks shorter, and its joint angles look different from their real 3D values. Published 3D angles are therefore background, not ready-made thresholds.
- Speed: elite players took about 78 ms (range 70-87) from the racket's lowest point to contact ([Ramasamy et al.][ram]). That is two or three frames at 30 fps (*inference*).
- Tracking error: a five-person validation of OpenPose, using many synchronised cameras, reported average errors of about 9° across sports movements, with elbows generally the worst joint and one elbow case at 18° ([Fukushima et al.][fuk]). This is a different tool with a better camera setup than FormCheck, so it is only indirect evidence. We found no study we could open that tests MediaPipe on a badminton smash.

## 1. Shoulder position and arm elevation

**What good looks like.** The upper arm is roughly level with the shoulder as the racket drops behind the body, then rises above shoulder level into contact. It does not need to point straight up beside the ear.

**Why it matters.** Arm raise contributes to reach, but it also sets up the shoulder for fast inward rotation. Raising the upper arm as far as possible is not clearly better for speed.

**Common errors.** Upper arm staying well below shoulder level before the swing; shrugging or forcing the arm vertical to gain height. These are *coaching inference*; we found no study counting them.

**How to assess it**

- View: side-on gives an apparent hip-shoulder-elbow angle. A rear view shows sideways lift (abduction) better.
- Not reliable: separating sideways lift from forward lift, or calling an apparent angle "abduction".
- Proxy: `arm_elevation` compared with a reference filmed from a similar angle. Treat it as a rough check for a clearly low arm.

**Evidence**

- *Measured*, 19 elite Malaysian men: shoulder elevation averaged 83° at the racket's lowest point (range 70-106) and had a median of 124° at contact (range 111-138). Less elevation at contact went with faster smashes (r = -0.540, p = 0.017), but this did not survive correction for multiple tests. The authors say the reason is unclear ([Ramasamy et al.][ram]).
- *Measured*, 26 elite men and 26 elite women: no sex difference in elevation at any point in the swing ([Towler and King][tk]).
- *Measured*, 14 trained players and 10 novices: trained players moved the shoulder through larger ranges in every direction ([Li et al.][li]).
- **Implication for FormCheck.** `arm_not_raised_at_contact` describes the arm as "not raised fully overhead". Elite arms were not close to vertical relative to the trunk in this study, so that wording overstates the target. The 2D angle and the study's 3D angle are defined differently, so the numbers cannot be swapped directly.

## 2. Outward then inward rotation of the upper arm

**What good looks like.** The upper arm rolls outward as the racket falls behind the back, then rolls inward very quickly through contact.

**Why it matters.** This is the best-supported source of racket speed in the arm.

**Common errors.** Pushing the racket forward with the elbow instead of letting it drop and whip through (*coaching inference*). Novices show much less total shoulder rotation than trained players.

**How to assess it**

- View: none with body joints alone. Rotation about the length of the bone barely moves the shoulder and elbow points.
- Not reliable: any internal or external rotation angle or speed from FormCheck.
- Proxy: a clearly bent elbow with the forearm folded back before the forward swing is weak, indirect evidence of a loaded position. It should not be reported as rotation.

**Evidence**

- *Measured*, 18 experienced men: more inward rotation at contact went with faster smashes (r = 0.508, p = 0.031), while the range of rotation did not reach significance ([King et al.][king]).
- *Measured*, 19 elite men: almost the same correlation (r = 0.510, p = 0.026), though not significant after correction. Peak inward rotation averaged 5,040°/s, and that peak speed did *not* correlate with shuttle speed ([Ramasamy et al.][ram]).
- *Measured*, probably the same 19 players (identical group size, age, height and mass), so not independent support: a larger inward-rotation joint moment went with higher racket-head speed (r = 0.737, p < 0.001) ([Ramasamy et al. 2022][ram22]).
- *Measured*, clear and smash, 7 elite Taiwanese women: inward shoulder rotation was the fastest upper-arm movement, at similar speed in both strokes (about 3,545 and 3,569°/s) ([Tsai et al. 2008][tsai08]).
- *Measured*, clear, 20 Danish boys aged 13-14: ranked and less-skilled groups did not differ in peak rotation speeds ([Sørensen][sor]). Skill differences seen in adults may not show up in the junior forehand clear.
- Li et al. report shoulder rotation ranges of about 185° (trained) and 66° (novice). The direction is useful; the paper describes the size of the gap inconsistently, so do not quote a ratio.

## 3. Shoulder blade (scapula)

**What good looks like.** The shoulder blade moves with the raised arm and stays under control. Players should be able to lift the arm without pain or an obvious hitch.

**Why it matters.** It is the base the arm moves on, and altered shoulder-blade movement is one of several suggested contributors to shoulder pain.

**Common errors.** We found no badminton study that links a visible shoulder-blade fault to smash quality.

**How to assess it**

- View: a clinician looks from behind, usually with the back visible. A side-on clip does not show it.
- Not reliable: anything. MediaPipe has no shoulder-blade landmark.
- Proxy: none recommended.

**Evidence**

- *Measured*, 20 elite players: a trapezius-led muscle pattern was one of three that explained over 90% of shoulder muscle activity in the smash ([Tajik et al.][taj], abstract only). This supports the area being active, not a coaching cue.
- *Review statement*: a cohort paper lists shoulder-blade dysfunction among likely causes of badminton shoulder pain, citing earlier work ([Cejudo][cej]). Weak evidence.

## 4. Elbow height in preparation

**What good looks like.** The elbow comes up and forward, and leads the hand. The forearm and racket trail behind it.

**Why it matters.** A lifted elbow leaves room for the racket to drop and for the upper arm to rotate.

**Common errors.** Elbow tucked near the ribs; hand going up first with the elbow left behind (*coaching inference*).

**How to assess it**

- View: side-on is reasonable, because elbow and shoulder height are both visible.
- Not reliable: how far the elbow is *behind* the body when the arm points toward the camera.
- Proxy: `arm_elevation` at racket-up, or elbow height minus shoulder height in torso lengths. FormCheck's "racket-up" is the most bent elbow in the second before contact, which may not be the ready position a coach means.

**Evidence**

- *Coaching*: BWF teaches moving the rear shoulder and elbow up and forward in the clear, and an elbow-up action in the smash ([BWF Level 1][bwf1]; [Shuttle Time][st]).
- *Coaching/review*: two researchers highlight a high elbow with the arm well away from the trunk ([Waddell and Gowitzke][wg]).
- *Measured*, elite men: elevation of about 83° at the racket's lowest point, in line with these cues ([Ramasamy et al.][ram]). No study here tested whether a higher elbow in preparation improves the result, so `low_elbow_in_preparation` rests mainly on coaching agreement.

## 5. Elbow extension: is straighter better?

**What good looks like.** The elbow unfolds fast from a deep bend and is *nearly* straight at contact, with a small bend left. Do not aim to lock it.

**Why it matters.** Unfolding adds reach and speed. A small remaining bend may let inward rotation of the upper arm move the racket further, because the forearm and racket sit off the axis of rotation.

**Common errors.** Meeting the shuttle with a strongly bent arm, often because it has got too close or too low; or snapping the elbow locked while chasing height. The first is common coaching opinion. The second matches Ramasamy's advice against over-extending.

**How to assess it**

- View: side-on, with the hitting arm nearest the camera and unobstructed.
- Not reliable: differences of a few degrees, the exact contact angle, or whether extension is "late".
- Proxy: apparent shoulder-elbow-wrist angle around the highest wrist frame. Useful for a large, repeated difference from the reference.

**Evidence: two good studies disagree**

| Study | Sample | Elbow at contact (180° = straight) | Link with shuttle speed |
|---|---|---|---|
| [Ramasamy et al.][ram] | 19 elite Malaysian men, jump smash | 163.3 ± 5.3°, range 155.6-173.4° | r = -0.678, 95% CI -0.866 to -0.324, p = 0.001. Less extension went with faster smashes. The only result left after correction for multiple tests. |
| [King et al.][king] | 18 experienced men, jump smash | 166.1 ± 4.3° | r = +0.243, 95% CI -0.252 to 0.638, p = 0.331. No clear link. |

- Both papers say they were underpowered, and both are correlational.
- [Ramasamy et al. 2022][ram22] repeats the first finding as background. It is not a separate confirmation.
- Elite men had a more bent elbow than elite women just before contact, and hit faster ([Towler and King][tk]). Strength, height and jump also differ between those groups, so this is weak support.
- **Clear.** The most experienced junior in one study had a 159° elbow at contact and a novice 118° ([Luhtanen and Blomqvist][luh]). That is one player each, with large age and size differences. In 7 elite women, elbow angle was almost identical in clear and smash ([Tsai et al. 2008][tsai08]). One world-class man had a slightly *more* bent elbow in the clear than in the smash ([Tsai et al. 2000][tsai00]). The Tsai papers count angles past 180° (for example 205°). From their text, larger means more bent, so we read 205° as about 25° short of straight (*inference*).
- **Coaching conflict.** German university material asks for a stretched arm in both strokes ([Löwen and Zander][knsu]) and a Singapore government page says to straighten the elbow through the hit ([ActiveSG][asg]). BWF says to "reach", without asking for a locked arm. Ramasamy advises against over-extension.

**What this means for FormCheck's `late_elbow_extension` rule**

The rule fires when the user's elbow is at least 15° more bent than the reference at estimated contact.

1. The studies do **not** show that a strongly bent elbow is good. They compare skilled players with similar elbows: all within about 18° in Ramasamy's group, and tightly clustered in King's (SD 4.3°).
2. They do undercut "straighter is always better". The rule is one-directional and never questions a locked elbow.
3. The elite range is wider than the threshold. A reference at 173° and a user at 157° would trigger the fault, although both sit inside Ramasamy's range (3D angles; *inference*).
4. "Late" is not what is measured. The rule reads one angle at one estimated moment, not timing.
5. Frame timing can exceed the threshold by itself. Peak elbow extension averaged 2,791°/s in Ramasamy's group, or about 93° in one 30 fps frame and 23° at 120 fps (*our arithmetic, at peak speed; the elbow may be slower at contact*).

Options for the team, none validated: rename the fault to "elbow more bent than the reference at contact"; avoid tips that say to fully straighten or lock the arm; show it only when the difference is large and repeated across swings; ask for high-frame-rate video. The existing corpus passage about a stretched arm is coaching advice, and should be presented that way.

## 6. Forearm pronation

**What good looks like.** The forearm turns palm-up as the racket drops back, then turns palm-forward and down through contact, and keeps turning as the arm relaxes.

**Why it matters.** It adds racket speed late in the swing and squares the racket face.

**Common errors.** Slapping with a flat, pushing arm; copying a "wrist snap" instead of a forearm turn.

**How to assess it**

- View: slow-motion video that shows the racket face. Not body joints.
- Not reliable: any pronation value from FormCheck.
- Proxy: none that is sound. Hand landmarks blur, and the racket is not tracked.

**Evidence**

- *Coaching*: BWF makes outward rotation in the backswing and inward rotation in the forward swing core points for every overhead stroke ([Shuttle Time][st]).
- *Review*: Waddell and Gowitzke credit shoulder rotation and pronation together with 53% of smash output, from their own early film work, and reject "wrist snap" ([paper][wg]).
- *Second-hand*: a 2002 study of 7 elite women is reported as attributing 66% of racket-head speed to inward shoulder rotation, 17% to pronation and 11% to hand flexion ([Sørensen][sor]). We could not open the original.
- *Measured*: neither pronation angle nor its range correlated significantly with smash speed in King et al.
- **Disagreement**: sources agree that pronation happens. They do not agree on how much it contributes.

## 7. Wrist

**What good looks like.** The wrist is cocked back as the racket trails, then releases near contact. It finishes the chain instead of starting it.

**Why it matters.** Wrist speed reflects everything that happened earlier in the swing.

**Common errors.** Trying to create the smash from the wrist alone; stiffening the wrist early.

**How to assess it**

- View: high-speed video with the racket visible.
- Not reliable: wrist angle or snap. The key hand and racket points are blurred or missing.
- Proxy: path and apparent speed of the *wrist point*, only for clips with a high frame rate and similar camera distance. Not validated here.

**Evidence**

- *Measured*: peak speed of the wrist joint centre correlated strongly with shuttle speed (r = 0.767, p < 0.001), while wrist flexion range did not ([King et al.][king]). The arm carrying the wrist quickly matters more than visible bending.
- *Measured*: a larger peak wrist-extension moment went with greater racket-head speed ([Ramasamy et al. 2022][ram22], probably the same players as the 2021 study).
- *Measured*, one world-class man, 2D: the wrist had the highest joint power near contact ([Tsai et al. 2000][tsai00]). This conflicts in emphasis with Waddell and Gowitzke. The methods differ, and a 2D model cannot separate pronation from wrist movement (*inference*).
- *Coaching conflict*: [ActiveSG][asg] advises a wrist jerk at contact; Waddell and Gowitzke call wrist snap a myth.

## 8. Grip

**What good looks like.** A relaxed V-shaped (basic) forehand grip that tightens naturally at impact, with an angle left between racket and forearm.

**Why it matters.** A loose hand lets the forearm turn, and the angle lets that turn move the racket head further.

**Common errors.** Squeezing throughout; using a panhandle grip for every overhead, which limits forearm turn (the second point is *coaching inference*).

**How to assess it**

- View: a close-up photo of the hand. Not a full-body side-on clip.
- Not reliable: everything about grip.
- Proxy: none. Ask the player, or request a grip photo.

**Evidence**

- *Coaching*: BWF recommends a relaxed grip that firms at impact, a V-grip for clear and smash, and a longer hold for rear-court power ([BWF Level 1][bwf1]).
- *Biomechanical reasoning*: King et al. explain the racket-forearm angle but did not test it. They cite earlier work with four elite players averaging 147°, which we did not read.
- We found no trial comparing grips for smash speed.

## 9. Non-racket arm

**What good looks like.** The front arm goes up during preparation, then pulls in as the body turns.

**Why it matters.** Coaches use it for sideways shape, balance and control of body rotation.

**Common errors.** Arm hanging by the side; arm dropped before the swing starts (*coaching inference*).

**How to assess it**

- View: side-on, if the body does not hide the far arm. FormCheck needs both arms tracked.
- Not reliable: exact timing when the arm is blocked by the head or trunk.
- Proxy: non-racket wrist height relative to the shoulders at racket-up, then whether it falls before contact. This is feasible with existing landmarks but has not been tested, and FormCheck has no rule for it.

**Evidence**

- *Coaching*: BWF teaches front arm up, then pulled in to control rotation, for the clear ([Shuttle Time][st]; [BWF Level 1][bwf1]). Löwen and Zander describe the same raised-arm shape for the smash ([source][knsu]).
- We found no study measuring what this arm adds to a badminton smash or clear. Present it as coaching advice only.

## Sources

"Europe PMC" means the record or open full text was read there, since the PubMed and PMC pages did not open. Licences matter if any of this is later proposed for the RAG.

| Title | Authors | Year | Link | Licence shown | What was read |
|---|---|---|---|---|---|
| Kinetic and kinematic determinants of shuttlecock speed in the forehand jump smash performed by elite male Malaysian badminton players | Ramasamy, Usman (listed as Osman in the manuscript), Sundar, Towler, King | 2021 online; 2024 issue | [Loughborough repository][ram], [DOI](https://doi.org/10.1080/14763141.2021.1877336) | CC BY-NC-ND 4.0 (repository copy) | Full accepted manuscript |
| A Correlational Analysis of Shuttlecock Speed Kinematic Determinants in the Badminton Jump Smash | King, Towler, Dillon, McErlain-Naylor | 2020 | [PDF][king] | CC BY 4.0 (stated in the PDF) | Results, discussion, conclusion |
| Relationships between Racket Arm Joint Moments and Racket Head Speed during the Badminton Jump Smash Performed by Elite Male Malaysian Players | Ramasamy, Sundar, Usman, Razman, Towler, King | 2022 | [MDPI][ram22] | CC BY 4.0 | Article page through a page-reading tool |
| Comparing smash performance and technique between elite male and female international badminton players | Towler, King | 2023 | [Journal][tk] | CC BY 4.0 | Abstract, results, discussion |
| Biomechanical Insights for Developing Evidence-Based Training Programs (novice-skilled smash comparison) | Li, Li, Zhang, Shan | 2023 | [MDPI][li] | Not visible in the text read; the FormCheck corpus records CC BY 4.0 | Most of the article through a page-reading tool; some tables not visible |
| Biomechanical Analysis of Different Badminton Forehand Overhead Strokes of Taiwan Elite Female Players | Tsai, Hsueh, Pan, Chang | 2008 | [ISBS][tsai08] | Not stated in the PDF | Full paper; scan is poor in places |
| Biomechanical Analysis of the Upper Extremity in Three Different Badminton Overhead Strokes | Tsai, Huang, Lin, Chang | 2000 | [ISBS][tsai00] | Not stated in the PDF | Full paper (one participant) |
| Kinematics of Clear in Junior Badminton Players | Luhtanen, Blomqvist | 1996 | [ISBS][luh] | Not stated in the PDF | Full paper |
| A Biomechanical Analysis of Clear Strokes in Badminton Executed by Youth Players of Different Skill Levels | Sørensen | 2010 | [Aalborg University][sor] | Not stated | Master's thesis: abstract, methods, forehand results, conclusion |
| Biomechanical Principles Applied to Badminton Power Strokes | Waddell, Gowitzke | 2000 | [ISBS][wg] | No reuse licence; the page says authors can retain copyright | Full paper. `excluded.json` already rejects this or a closely related paper for reuse |
| Muscle synergy analysis during badminton forehand overhead smash | Tajik, Dhahbi, Fadaei, Mimar | 2025 | [DOI][taj] | CC BY | Abstract only, via Europe PMC |
| Risk Factors for, and Prediction of, Shoulder Pain in Young Badminton Players | Cejudo | 2022 | [DOI][cej] | CC BY 4.0 | Abstract, main results and discussion via Europe PMC |
| The potential of human pose estimation for motion capture in sports: a validation study | Fukushima, Blauberger, Guedes Russomanno, Lames | 2024 | [Springer][fuk] | CC BY 4.0 | Methods, results, discussion |
| BWF Coaches' Manual Level 1, 2nd edition | Badminton World Federation | 2017 | [Copy on the Latvian federation site][bwf1] | All rights reserved | Clear, smash and grip sections |
| Shuttle Time Teachers' Manual | Badminton World Federation | Not stated in the part read | [Copy on the Hellenic federation site][st] | Not stated in the file | Clear, smash and summary sections |
| Einführung in den Vorkopf-Smash: Planungsidee | Löwen, Zander | 2018 | [KNSU][knsu] | CC BY-SA 4.0 (stated in the PDF) | Technique and clear-versus-smash sections of the German PDF, plus the English corpus adaptations |
| Delivering A Deadly Smash | ActiveSG | Not stated | [ActiveSG][asg] | Not stated | Smash section |

[ram]: https://repository.lboro.ac.uk/articles/journal_contribution/Kinetic_and_kinematic_determinants_of_shuttlecock_speed_in_the_forehand_jump_smash_performed_by_elite_male_Malaysian_badminton_players/14170697
[king]: https://oars.uos.ac.uk/1188/1/applsci-10-01248.pdf
[ram22]: https://www.mdpi.com/2076-3417/12/2/880
[tk]: https://revistaseug.ugr.es/index.php/IJRSS/article/view/33248
[li]: https://www.mdpi.com/2076-3417/13/22/12488
[tsai08]: https://ojs.ub.uni-konstanz.de/cpa/article/view/1997/1865
[tsai00]: https://ojs.ub.uni-konstanz.de/cpa/article/view/2521/2368
[luh]: https://ojs.ub.uni-konstanz.de/cpa/article/view/2703/2546
[sor]: https://projekter.aau.dk/projekter/files/42678547/ArticleDone.pdf
[wg]: https://ojs.ub.uni-konstanz.de/cpa/article/view/2233/2089
[taj]: https://doi.org/10.3389/fspor.2025.1596670
[cej]: https://doi.org/10.3390/ijerph192013095
[fuk]: https://link.springer.com/article/10.1007/s12283-024-00460-w
[bwf1]: https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf
[st]: https://badminton.gr/wp-content/uploads/2025/11/Shuttle-Time-Manual.pdf
[knsu]: https://files.knsu.de/spielsportarten/badminton/grundschlaege/th_einfuehrung_in_den_vorkopf_-_smash_-_planungsidee/th_einfuehrung_in_den_vorkopf_-_smash_-_planungsidee.pdf
[asg]: https://www.activesgcircle.gov.sg/learn/badminton/delivering-a-deadly-smash-it-is-all-in-the-technique
