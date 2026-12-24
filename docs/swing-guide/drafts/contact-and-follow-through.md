# Contact and follow-through in the overhead swing (draft)

Status: draft for approval. Not in the RAG corpus. Forehand smash first, clear second.

Evidence labels: *measured* (a study with data), *review*, *coaching* (a manual or teaching text) and *inference* (our own reasoning). The elbow angle at contact is covered in [shoulder-and-arm.md](shoulder-and-arm.md).

**One limit applies to every section.** FormCheck does not see the shuttle or racket. Its "contact" is the frame where the hitting wrist is highest. That is an estimate of when the player reaches up, not an observed hit, and it could be early or late.

## 1. Contact height

**What good looks like.** The shuttle is met high, at a full but comfortable reach. For most smashes, reach comes from good positioning, a raised arm and sometimes a jump, not from locking the elbow.

**Why it matters.** A higher contact allows a steeper smash and takes time from the opponent. It is mainly an angle and time advantage; we did not find good evidence that height by itself makes the shuttle faster.

**Common errors.** Letting the shuttle drop; arriving late and hitting beside the head (*coaching inference*).

**How to assess it**

- View: side-on, with the whole body and the raised arm in frame.
- Not reliable: true contact height in metres, racket reach, or height above the net.
- Proxy: highest wrist position above the shoulder line, in torso lengths (`wrist_height`). It mostly reflects arm raise, elbow angle and trunk lean. It does *not* reward jumping, because it is measured from the player's own shoulders.

**Evidence**

- *Measured*, 26 elite men and 26 elite women: mean contact height was 2.90 m and 2.46 m, and men's smashes were steeper. Men also jumped far higher (53.6 cm and 14.5 cm), so technique is only part of the difference ([Towler and King][tk]).
- *Measured*, 7 elite and 4 collegiate Taiwanese men: contact height relative to body height was almost the same in both groups, 145% and 144% for the standing smash and 159% and 157% for the jump smash. Elites still hit faster ([Tsai et al. 1998][tsai98]). The sample is very small.
- *Measured*, 19 elite men: *less* upper-arm elevation and elbow extension at contact went with faster shuttles. The elevation result did not survive correction for multiple tests, and [King et al.][king] found no clear link for the elbow (r = 0.243, p = 0.331). Ramasamy et al. note that jumping for height may help steepness more than speed ([paper][ram]).
- *Coaching*: hitting at the highest point is standard advice ([Löwen and Zander][knsu]; [ActiveSG][asg]).
- **Tension to explain to users**: maximum height and maximum speed may, on mixed evidence, ask for slightly different arm shapes. `low_contact_point` is reasonable as a tactical check, but a tip should not promise extra power.

## 2. Contact position relative to the body

**What good looks like.** Smash: in front of the hitting shoulder. Clear: further back, about above the hitting shoulder or slightly in front.

**Why it matters.** Contact in front lets the racket face point down for a smash. Contact further back suits the upward path of a clear.

**Common errors.** Smash taken above or behind the head, so it goes flat or long; clear taken so far behind that the player has to arch and arm it (*coaching inference*).

**How to assess it**

- View: side-on is the best single view for front-to-back position. A rear view is needed for how far to the side the shuttle is.
- Not reliable: the actual shuttle position. The racket extends well beyond the wrist and can lean forward or back, so the wrist can be level with the shoulder while the shuttle is in front.
- Proxy: horizontal distance from hitting shoulder to hitting wrist at estimated contact, in torso lengths, signed so that "toward the net" is positive. It needs a known facing direction and a camera that is truly side-on. FormCheck does not currently have this rule. It would need testing against clips where contact is marked by hand.

**Evidence**

- *Measured*, 19 elite men: smash contact was clearly in front of the body for all players, though the paper gives no distance ([Ramasamy et al.][ram]).
- *Measured*, 14 trained players and 10 novices: trained players positioned themselves more consistently. The authors recommend 0.50-0.65 m horizontally between the body's centre of gravity and the shuttle for the smash ([Li et al.][li]). FormCheck cannot measure this, and the study did not include professionals.
- *Measured*, conflicting: Tsai et al. (1998) found no significant difference between elite and collegiate players in contact position relative to centre of mass ([paper][tsai98]). Both of those groups were already experienced, which may explain it.
- *Coaching*: BWF places smash contact in front of the striking shoulder and clear contact above or slightly in front of it ([BWF Level 1][bwf1]; [Shuttle Time][st]). Löwen and Zander place the clear above the head ([source][knsu]). The difference is small, but a tip should allow both.

## 3. Timing

**What good looks like.** The swing builds from the body outward and speeds up late. Trunk and shoulder lead, the elbow unfolds, and the fastest inward rotation arrives almost at contact. There is no pause between the racket dropping back and coming forward.

**Why it matters.** Each segment adds to the speed of the one before it. A short, late burst does better than an early, slow push.

**Common errors.** Swinging early and slowing down before contact; stopping at the back of the swing; moving everything at once (*coaching inference*).

**How to assess it**

- View: side-on slow motion, ideally 120 fps or more (*inference*, from the durations below).
- Not reliable at 30 fps: the order of elbow, forearm and wrist peaks. These events are only milliseconds apart.
- Proxy: overall time from most-bent elbow to highest wrist, compared across the user's own clips at the same frame rate. Elbow opening *before* peak wrist height is a rough sequence check. Neither is validated.

**Evidence**

- *Measured*, 18 experienced men: the acceleration phase averaged 38 ms, and shorter ones went with faster smashes (r = -0.543, p = 0.020) ([King et al.][king]). That is about one frame at 30 fps.
- *Measured*, 19 elite men: 78 ms on average from the racket's lowest point to contact ([Ramasamy et al.][ram]).
- *Measured*, clear, 20 boys aged 13-14: inward shoulder rotation, wrist flexion and pronation peaked about 3, 6 and 17 ms before contact in the higher-ranked group. The less-skilled group was not significantly different ([Sørensen][sor]).
- *Measured*, jump smash: elites took less time than collegiate players from preparation to contact (0.511 s and 0.577 s) ([Tsai et al. 1998][tsai98]).
- *Coaching disagreement*: Waddell and Gowitzke want one continuous action ([paper][wg]). BWF notes that briefly holding the clear can deceive an opponent ([BWF Level 1][bwf1]). These are different aims, power and deception.
- **Implication for FormCheck.** Nothing currently measures timing. The word "late" in `late_elbow_extension` should be dropped, or a real timing measure built from high-frame-rate clips.

## 4. Follow-through: smash and clear

**What good looks like**

- Smash: the forearm keeps turning after the hit, the racket finishes in front of the body, the hitting side comes through, and the player lands ready to move.
- Clear: the racket's momentum turns the arm inward as it relaxes, and the back foot comes through to become the front foot.
- Quick "stick" smash: the racket rebounds and recovers fast. A short finish here is correct.

**Why it matters.** The shuttle has already left the strings, so the follow-through cannot change that shot. It shows how freely the player swung, lets the arm slow down, and starts recovery.

**Common errors.** Stopping the arm dead on a full-power stroke; dragging the racket across and behind the body so the next shot is late (*coaching inference*).

**How to assess it**

- View: side-on. Wrist path after contact and the back foot coming through are visible.
- Not reliable: racket finish position or continued forearm rotation, which is the main thing coaches describe.
- Proxy: how far the wrist drops in the half second after estimated contact (`wrist_drop`), and whether the hitting-side foot passes the other. Compare like with like: same stroke, same intent.

**Evidence**

- *Coaching only* for the shape: [BWF Level 1][bwf1], [Shuttle Time][st], [Löwen and Zander][knsu]. The stick smash is described in [BWF Level 2][bwf2].
- *Coaching/review*: just after a smash or clear, a side-on observer should briefly see the elbow still high but bent, with the racket head down ([Waddell and Gowitzke][wg]). The first part could be checked with body joints.
- *Author opinion*: Li et al. suggest follow-through needs no separate training, because it changes as the swing improves ([paper][li]). They did not test this.
- **Implication for FormCheck.** We found no measured evidence for a required wrist drop. The BWF clear description is about relaxed inward rotation, not a long downward swing. So `abbreviated_follow_through`, which applies to clears only, is weakly supported and should be low priority. Leaving it out for smashes is sensible, since legitimate smash finishes vary.

## 5. Deceleration

**What good looks like.** After contact the arm slows over a comfortable distance, with the trunk and hitting side continuing, and the hand relaxed. No jarring stop.

**Why it matters.** The muscles at the back of the shoulder work while lengthening to slow the arm. Weakness there is one suspected injury factor.

**Common errors.** Braking with the arm alone after a maximal smash (*coaching inference*).

**How to assess it**

- View: side-on shows the wrist path only.
- Not reliable: muscle work, joint load or shoulder strength. Never infer them from a clip.
- Proxy: a very abrupt stop in wrist movement might be noted, but tracking loss after a fast hit can look the same. We do not recommend a deceleration fault.

**Evidence**

- *Measured*, 19 elite players followed for 38 weeks: a lower ratio of lengthening external-rotator strength to shortening internal-rotator strength was linked with more significant shoulder injuries ([Guermont et al.][gue], abstract only). This was a strength test, not a technique test.
- *Review statement*: external-rotator work increases after the hit ([Cejudo][cej], citing earlier work).
- *Measured*, one world-class man: net shoulder force at contact was estimated at 448 N in the smash and 303 N in the clear ([Tsai et al. 2000][tsai00]). A single-person 2D estimate, useful only to suggest that smashes can load the arm more.
- We found no study showing that a particular badminton follow-through reduces injury.

## 6. Overuse and shoulder injury

**What good looks like.** Smash volume builds gradually, the shoulder keeps comfortable movement and strength, and pain is reported early.

**Why it matters.** Shoulder pain is common at every competitive level studied, and usually comes on gradually.

**Common errors.** Playing through ongoing pain; adding many maximal smashes at once; treating a technique tip as treatment (*general safety advice, not from a badminton trial*).

**How to assess it**

- View: none. A swing clip cannot detect injury or predict risk.
- Not reliable: internal-rotation range, strength ratios and pain. These need a questionnaire or a hands-on test.
- Proxy: a simple question before analysis, such as "Any shoulder or elbow pain today?" If yes, suggest stopping hard overheads and seeing a health professional. Do not generate a corrective tip for pain.

**Evidence**

- *Measured (questionnaire)*, 188 world-class players: 52% reported past or current pain in the hitting shoulder and 20% had it at the time. Most cases began gradually ([Fahlström et al.][fah], abstract only).
- *Measured*, Spanish under-17 championship players: 18 (47.4%) reported shoulder pain over the following year. Internal rotation of 55° or less was linked with higher risk ([Cejudo][cej]). The study recruited 45, but the reported percentages imply 38 were analysed, and some predictive figures do not agree with each other. Do not use 55° as a screening rule.
- *Measured*, 19 elite players: 42% had at least one significant hitting-shoulder injury in 38 weeks. Loss of internal rotation and weaker braking strength were associated with injury ([Guermont et al.][gue], abstract only). With so few players, the very large odds ratios are unstable, so they are not repeated here.
- *Measured*, 60 Danish national-level players without shoulder injury: adults had weaker external rotation than adolescents ([Stausholm et al.][sta], abstract only). This is a comparison at one time, not proof that ageing caused it.
- *Second-hand*: Ramasamy et al. cite tennis work suggesting that full elbow extension with the arm rotated inward may contribute to injury ([paper][ram]). This has not been shown in badminton here, but is another reason not to coach a locked elbow.
- *Author interpretation*: one 2D study of a single elite player links wrist-extensor pain in learners to braking work before contact ([Tsai et al. 2000][tsai00]). Weak.

## Sources

"Europe PMC" means the record or open full text was read there, since the PubMed and PMC pages did not open.

| Title | Authors | Year | Link | Licence shown | What was read |
|---|---|---|---|---|---|
| Kinetic and kinematic determinants of shuttlecock speed in the forehand jump smash performed by elite male Malaysian badminton players | Ramasamy, Usman (listed as Osman in the manuscript), Sundar, Towler, King | 2021 online; 2024 issue | [Loughborough repository][ram] | CC BY-NC-ND 4.0 (repository copy) | Full accepted manuscript |
| A Correlational Analysis of Shuttlecock Speed Kinematic Determinants in the Badminton Jump Smash | King, Towler, Dillon, McErlain-Naylor | 2020 | [PDF][king] | CC BY 4.0 (stated in the PDF) | Results, discussion, conclusion |
| Comparing smash performance and technique between elite male and female international badminton players | Towler, King | 2023 | [Journal][tk] | CC BY 4.0 | Abstract, results, discussion |
| Biomechanical Insights for Developing Evidence-Based Training Programs (novice-skilled smash comparison) | Li, Li, Zhang, Shan | 2023 | [MDPI][li] | Not visible in the text read; the FormCheck corpus records CC BY 4.0 | Most of the article through a page-reading tool; some tables not visible |
| Biomechanical Analysis of Differences in the Badminton Smash and Jump Smash between Taiwan Elite and Collegiate Players | Tsai, Chang, Huang | 1998 | [ISBS][tsai98] | Not stated in the PDF | Methods, results, main table |
| Biomechanical Analysis of the Upper Extremity in Three Different Badminton Overhead Strokes | Tsai, Huang, Lin, Chang | 2000 | [ISBS][tsai00] | Not stated in the PDF | Full paper (one participant) |
| A Biomechanical Analysis of Clear Strokes in Badminton Executed by Youth Players of Different Skill Levels | Sørensen | 2010 | [Aalborg University][sor] | Not stated | Master's thesis: abstract, methods, forehand results, conclusion |
| Biomechanical Principles Applied to Badminton Power Strokes | Waddell, Gowitzke | 2000 | [ISBS][wg] | No reuse licence; the page says authors can retain copyright | Full paper. `excluded.json` already rejects this or a closely related paper for reuse |
| Shoulder pain: a common problem in world-class badminton players | Fahlström, Yeap, Alfredson, Söderman | 2006 | [DOI][fah] | Not stated | Abstract only, via Europe PMC |
| Shoulder muscle imbalance as a risk factor for shoulder injury in elite badminton players: A prospective study | Guermont, Mittelheisser, Reboursière, Gauthier, Drigny | 2023 | [DOI][gue] | Not stated | Abstract only, via Europe PMC |
| Risk Factors for, and Prediction of, Shoulder Pain in Young Badminton Players | Cejudo | 2022 | [DOI][cej] | CC BY 4.0 | Abstract, main results and discussion via Europe PMC |
| Shoulder Rotational Strength Profiles of Danish National Level Badminton Players | Stausholm, Baun, Bjordal, Nielsen, Aagaard, Magnusson, Couppé | 2021 | [DOI][sta] | CC BY-NC-SA (Europe PMC record) | Abstract only, via Europe PMC |
| BWF Coaches' Manual Level 1, 2nd edition | Badminton World Federation | 2017 | [Copy on the Latvian federation site][bwf1] | All rights reserved | Clear and smash sections |
| BWF Coaches' Manual Level 2 | Badminton World Federation | 2013 | [BWF][bwf2] | Copyright BWF; no reuse licence found | Stick-smash section |
| Shuttle Time Teachers' Manual | Badminton World Federation | Not stated in the part read | [Copy on the Hellenic federation site][st] | Not stated in the file | Clear, smash and summary sections |
| Einführung in den Vorkopf-Smash: Planungsidee | Löwen, Zander | 2018 | [KNSU][knsu] | CC BY-SA 4.0 (stated in the PDF) | Technique and clear-versus-smash sections of the German PDF, plus the English corpus adaptations |
| Delivering A Deadly Smash | ActiveSG | Not stated | [ActiveSG][asg] | Not stated | Smash section |

[ram]: https://repository.lboro.ac.uk/articles/journal_contribution/Kinetic_and_kinematic_determinants_of_shuttlecock_speed_in_the_forehand_jump_smash_performed_by_elite_male_Malaysian_badminton_players/14170697
[king]: https://oars.uos.ac.uk/1188/1/applsci-10-01248.pdf
[tk]: https://revistaseug.ugr.es/index.php/IJRSS/article/view/33248
[li]: https://www.mdpi.com/2076-3417/13/22/12488
[tsai98]: https://ojs.ub.uni-konstanz.de/cpa/article/view/990/903
[tsai00]: https://ojs.ub.uni-konstanz.de/cpa/article/view/2521/2368
[sor]: https://projekter.aau.dk/projekter/files/42678547/ArticleDone.pdf
[wg]: https://ojs.ub.uni-konstanz.de/cpa/article/view/2233/2089
[fah]: https://doi.org/10.1111/j.1600-0838.2004.00427.x
[gue]: https://doi.org/10.1016/j.ptsp.2023.04.002
[cej]: https://doi.org/10.3390/ijerph192013095
[sta]: https://doi.org/10.26603/001c.21531
[bwf1]: https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf
[bwf2]: https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf
[st]: https://badminton.gr/wp-content/uploads/2025/11/Shuttle-Time-Manual.pdf
[knsu]: https://files.knsu.de/spielsportarten/badminton/grundschlaege/th_einfuehrung_in_den_vorkopf_-_smash_-_planungsidee/th_einfuehrung_in_den_vorkopf_-_smash_-_planungsidee.pdf
[asg]: https://www.activesgcircle.gov.sg/learn/badminton/delivering-a-deadly-smash-it-is-all-in-the-technique
