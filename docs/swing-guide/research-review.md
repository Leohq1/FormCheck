# Swing research from 2026-12-22

Researched overnight on 2026-12-22. **Group A was approved and added to the private part of the RAG** (`data/private-corpus/`). Groups B and C are not in the RAG and go in only after you approve them.

Each entry has the text the RAG would store, then its source, page, type of evidence, licence and link. `pending/records.json` holds the same entries with the source quotes behind each one.

> **This GitHub repository is public.** On 2026-12-24 the project owner decided to include this file, the `pending/` folder and `data/private-corpus/` in it.

## The 320 findings in three groups

| Group | Count | Suggestion |
| --- | --- | --- |
| A. Matches a fault the app detects on a smash or clear | 52 | Approved and added |
| B. Other coaching knowledge: drills, other strokes, footwork, tactics, warm-up, how to coach | 245 | Approve, but it needs a place in the app to ask questions |
| C. Weak, about another sport, or nothing for a player to do | 23 | Leave out |

You can approve by group, or name entries by number.

## What to know about them

- **Who wrote them.** Research agents drafted most entries and Claude reviewed them. Separate agents then re-read most of them against the original sources, and the errors they found were corrected. The last few written or rewritten after that check were read only by Claude: the solo hanging-shuttle, shadow-stroke, high-serve, wrist-pain, moving-backwards, effort, sliced-clear, falling-shuttle, high-serve-timing and smash-in-stages entries. No badminton coach has checked any of them.
- **Licences.** Most coaching entries come from books and manuals marked "all rights reserved" (BWF, Downey, Hashman) and are written in our own words. The project owner chose to publish them with their sources cited. Citing a source is not the same as having a licence, so check this again before a public launch. The repository's own tests accept only CC BY and CC BY-SA sources, so these are kept in a separate private folder and that check is unchanged.
- **The Downey and Hashman books** were read from copies on worldbadminton.com. The 1969 Downey text says its author published it as an ebook in 2003. Whether that site may host the others was not confirmed.
- **Where they would show up.** The compare page only looks up five kinds of fault: bent arm, contact point, preparation, follow-through and recovery. Entries on other topics would be stored, but players would not see them until the app has somewhere to ask a question.
- **What players would see today.** The compare page quotes at most two passages per fault, and the same fault always finds the same ones. In a simulation with every group A entry added, all 13 smash and clear faults the app detects got at least one tip (11 did before), but only 11 of the group A entries were ever quoted. They are marked "quoted in the simulation" below. The rest are backup until the search changes. Adding group B did not change these tips.
- **Thin spot.** The knee-bend tip for the clear rests on one student-teacher unit from the University of Victoria.
- **A setting to change with it.** The app fetches only 3 passages per fault and then drops any that do not mention it. Fetching 8 gave 12 of the 13 faults two sources each in the simulation, up from 9. This has not been changed in the app.
- **How much the library can answer.** Two agents each wrote 60 player questions before opening the findings, then searched with a better method than the app's and graded what they read. About half were fully answered (32 and 30), most of the rest partly (25 and 26), and 3 and 4 not at all. The second grading was quick, and some gaps were filled afterwards.
- **The app's own search is weaker.** On 925 questions, it put the right passage in its top 3 about 49% of the time, against 71% for a standard method called BM25. Group B needs that change as well as a place to ask questions.
- **Health entries.** The shoulder, elbow and wrist pain entries repeat public NHS advice on when to get help. They are not a diagnosis.
- **Foreign-language sources.** German, French, Spanish, Chinese, Japanese and Indonesian passages are Claude's own translations. The original sentences are in `pending/records.json`.

## Where sources disagree

- **Elbow at contact.** Hashman and Downey teach a fully stretched arm. The Swiss federation sheets say not quite straight, and motion studies measured about 166 degrees with no clear link to speed. The app flags an elbow 15 degrees or more below the reference player.
- **The wrist.** One study of 13 elite men put the wrist at 26.5% of racket-head speed. Other coaching material plays the wrist down in favour of forearm and shoulder rotation.
- **Contact point on the clear.** BWF and a Hong Kong teaching handbook say above and slightly in front of the racket shoulder. The Swiss sheet says in line with the body or just behind it. Hashman and a second Hong Kong handout say behind the body.
- **Backhand clear finish.** Downey and one other coach teach a short, rebounding hit with no follow-through.
- **Backhand clear elbow.** The Swiss sheet brings the elbow forward and up in the backswing. Badminton England warns that an elbow pointing up too early loses flow and power, and keeps it down in the preparation.
- **Jumping.** Downey (1969) teaches keeping the feet on the ground. BWF teaches a jump smash.
- **Practice and feedback.** Studies disagree on whether mixed practice beats repetition and on how much feedback to give.
- **Serve height.** Older books give a waist-height limit. That rule has changed, so it was left out.
- **Smash follow-through.** Most sources finish across the body. One Japanese class handout tells beginners to finish toward the knee on the hitting side, to keep the swing straight.

## Group A: can appear on the compare page

These match a fault the app already detects on a smash or clear.

### 1. Find the clear contact point with a hanging shuttle

On a forehand clear, reach up and make contact with the shuttle above or slightly in front of your racket shoulder. To find that contact point, hang a shuttle at a relaxed hitting height, hold the racket with a basic grip, and reach up to place the racket face on it. Then turn the forearm so the bottom of the grip points at the shuttle, and strike it.

Once that feels steady, stand sideways, push the rear hip forwards, and then strike. Coaches differ a little on the exact spot: a Swiss federation sheet puts the clear in line with the body or just behind it. Both place it high.

*Badminton World Federation, Badminton Coach Education: Coaches' Manual, Level 1 (2017), pp. 117-118. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-clear-contact-hanging-shuttle`

### 2. Forehand clear preparation without a racket

For a forehand clear, start in a sideways stance with a relaxed ready position. Push your rear hip forwards, and commit the elbow up and forwards while you use forearm rotation to point the bottom of the grip at the shuttle. To practise, hold a shuttle above and slightly in front of your racket shoulder, then strike it out of the hand with forearm rotation.

*Badminton World Federation, Badminton Coach Education: Coaches' Manual, Level 1 (2017), p 118. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-clear-preparation-hip-elbow`

### 3. Smash contact in front, hit down

On a forehand smash, reach up and strike the shuttle in front of you, and hit it down. Keep the racket in front of your body after the hit. To practise, ask a feeder to place a shuttle high in the air with an underarm action, and smash each one down in front of you. Add targets to encourage steeper and more accurate hits.

*Badminton World Federation, Badminton Coach Education: Coaches' Manual, Level 1 (2017), pp 119-120. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-smash-contact-in-front`

### 4. Recover to midcourt after a smash

After a smash from the rearcourt, recover to the midcourt. To practise it, start in the midcourt in a sides attacking stance and ask your feeder to serve high to the rearcourt. Travel to the rearcourt, smash the shuttle, and recover to the midcourt. As you arrive, the feeder serves high again, so you make a split jump and travel back to the rearcourt. The practice comes from one coach's book, not from a measured study.

*Jake Downey, Excelling at Badminton (1993), section: practices for the smash, phase 2. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-smash-recover-to-midcourt`

### 5. Reach up on the forehand clear

On a forehand overhead clear, stretch up to hit the shuttle at the highest point you can reach, and throw your shoulders into the hit. Avoid a clearly bent elbow at contact. The sources disagree on how straight it should be: Hashman and Jones say the elbow should be fully extended at the moment of impact, while a Swiss federation clear sheet says not to straighten it completely.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), section: overhead clear, hitting point. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-clear-elbow-reach-up`

### 6. Strike the clear above and in front of the shoulder

To find a high contact point on the clear, hold a shuttle above and slightly in front of your racket shoulder and strike it out of your hand. Hold the racket at the top of the handle, place the handle at the side of the shuttle, and hit by turning the forearm. The BWF Level 1 manual uses this as a first step in teaching the forehand clear.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1 (second edition) (2017), p. 118 (PDF page 145). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-clear-shuttle-out-of-hand-high-contact`

### 7. Get side-on before an overhead throw

Before an overhead throw or hit, get side-on to the net first, rather than facing the net square. To practise, work in pairs and throw overhead in steps: start square on, then side-on with feet together, then side-on with feet apart, then step back to drive from the rear leg.

Two throwing games in the BWF Level 1 manual build the same habit. In a team possession game, you lose the shuttle if you throw overhead without getting side-on first. In Throwminton, two players throw a weighted shuttle over the net, and an overhead thrower who does not rotate in the air loses the point.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1 (second edition) (2017), p. 76 (PDF page 103). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-throw-side-on-game`

### 8. Let the racket keep moving through the clear

After a clear, do not stop the racket at the shuttle: let the racket head carry on forwards and downwards across your body. As the arm follows through, move your weight onto the front foot so you finish in balance. Downey teaches this as the natural recovery from the overhead forehand clear.

**Quoted in the simulation.**

*Jake Downey, Better Badminton for All (1969), p. 20. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-clear-finish-racket-across-body`

### 9. Get the racket back before the shuttle arrives

To prepare for a forehand clear, turn sideways and let the racket head drop behind your racket shoulder by bending the elbow and relaxing the wrist. Step back onto the racket-side foot so your weight rests there, and hold the other arm high for balance. Keep only a light grip on the handle. Downey describes this as the throwing position from which the hit starts.

*Jake Downey, Better Badminton for All (1969), p. 19. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf ; https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`downey-1969-forehand-racket-drops-behind-shoulder`

### 10. Move back faster and take the smash high

To develop your smash practice, have a partner serve faster, lower shuttles to your rearcourt so you must travel back quickly and jump backwards to smash. Downey adds this after the basic feed-and-smash practice, as a second stage. He teaches smashing with the shuttle high and in front of you.

*Jake Downey, Excelling at Badminton (1993), p. 61, 64 (PDF pages). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-smash-faster-lower-feed-travel-back`

### 11. Follow through along the shuttle line, then across the body

On a smash or clear hit with a flat racket face, let the racket arm swing through along the line the shuttle has taken. Only then let the racket arm come across your body and back to its starting place in front of you.

A sliced smash is different, because the follow-through of a sliced smash cuts across the line of the shuttle. After the smash or clear, move back toward the centre of the midcourt straight away.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), pp. 63 and 67. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-overhead-follow-through`

### 12. Smash set-up: sideways, shoulders turned, behind the shuttle

Set up the smash like a throw: stand sideways and turn your shoulders as the racket goes back. Move until at least your shoulders are behind the shuttle, with the shuttle high and in front of you.

Start with the racket in front of your body and the racket hand partly cocked. Jake Downey notes that some players keep the hand loose and cock it only during the throw, which he says adds a whip effect and racket head speed.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 63. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-smash-setup`

### 13. Forehand clear: low contact, wrist-only hits and panhandle grip

If you hit the clear too low, hang a balloon at a height that makes you reach up, and practise striking it there. Aim to meet the shuttle above the racket shoulder.

If the hit comes only from the wrist, strike the balloon by turning the forearm and nothing else. If you hold the racket like a frying pan, mark the handle near the bevel and line up the web between thumb and first finger with that mark.

*Badminton England, Key Stage 3 Badminton England Smash Up Resource (v2) (2023), p. 9. coaching manual. Licence: all rights reserved. https://www.pescholar.com/wp-content/uploads/2023/05/Key-Stage-3-Badminton-England-Smash-Up-Resource-v2.pdf*

`be-smash-up-clear-faults`

### 14. Forehand smash: low contact, over-hitting and panhandle grip

If you hit the smash too low, hang a balloon at a height that makes you reach up, and practise striking it there. Then smash at targets that need a steeper angle, because you have to reach up to hit them.

If you lose balance from trying to hit too hard, start from a stable base and step through the shot. Add the jump and the turn in the air little by little. Meet the shuttle slightly in front of the racket shoulder, but not far in front.

*Badminton England, Key Stage 3 Badminton England Smash Up Resource (v2) (2023), p. 13. coaching manual. Licence: all rights reserved. https://www.pescholar.com/wp-content/uploads/2023/05/Key-Stage-3-Badminton-England-Smash-Up-Resource-v2.pdf*

`be-smash-up-smash-faults`

### 15. Smash contact above and in front

For a smash, meet the shuttle above your head and out in front of your body. Move your body weight forwards as you hit, so your weight moves into the shot.

*Oak National Academy, Smash and defence (KS3, Year 9), Net and wall games: understand effective performance in badminton (2026), section Key learning points. teaching material. Licence: Open Government Licence version 3.0. https://www.thenational.academy/teachers/programmes/physical-education-secondary-ks3/units/net-and-wall-games-understand-effective-performance-in-badminton/lessons/smash-and-defence*

`oak-2026-smash-contact-point`

### 16. Load the rear leg before a forehand clear

For a forehand clear, start from a sideways stance in a relaxed ready position, then step back onto your rear leg before you swing. Push up and forwards off that rear leg as you hit, so the drive from your legs carries into the shot. In practice, a partner can feed you a shuttle while you rehearse this: step back, load the rear leg, push off, jump, throw the racket head at the shuttle, then land the back foot and the front foot in quick succession.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp 118-119 (clear table and introductory practices). teaching material. Licence: all rights reserved. https://bwfbadminton.org*

`bwf-l1-clear-load-rear-leg`

### 17. Load the rear leg before a forehand smash

For a forehand smash, relax into a sideways stance and step back to load your rear leg before the jump. Then push aggressively upwards and forwards off that rear leg, and jump as you throw the racket head at the shuttle. Strike in front of you, aiming to hit the shuttle down.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp 119-120 (smash table and introductory practices). teaching material. Licence: all rights reserved. https://bwfbadminton.org*

`bwf-l1-smash-load-rear-leg`

### 18. Overhead preparation: knees bent and weight on the back leg

Get ready for a clear or smash with your feet staggered, your knees bent and your weight on the back leg. As you wind up, move all of your weight onto the back leg, then shift it to the front leg as you hit and step through. This comes from a university student-teacher unit, so treat it as a basic teaching cue and not as expert or measured evidence.

**Quoted in the simulation.**

*Student teachers, EPHE 452 (names not given on the page), Overhead Clear & Smash, EPHE 452 student teaching unit (2010), section Overhead Clear & Smash - Skill Development. teaching material. Licence: not stated. https://web.uvic.ca/~thopper/WEB/452/Units_2010/SteveRoxie/EPHE452/Overhead_Clear_Smash.html*

`uvic-2010-overhead-knees-bent-back-leg`

### 19. Forehand clear: high early contact, arm nearly straight

On a forehand overhead clear, contact the shuttle high and early, with your racket arm nearly straight at the moment of contact. This cue comes from student-teacher coursework at the University of Victoria, not from measured results.

*Student unit, not stated, Content Analysis: Psychomotor and Cognitive Subject Matter (2002), section Strokes: Overhead Forehand Stroke (clear). teaching material. Licence: not stated. https://web.uvic.ca/~thopper/Pe352/2002/MarkMarioBad11/Content_Analysis.html*

`uvic-pe352-2002-clear-arm-nearly-straight`

### 20. Forehand clear: follow-through and step forward

Finish a forehand overhead clear by following through down and across the body. After contact, step forward with the racket-side leg to complete the follow-through and start your recovery, so you are ready for the next shot. This cue comes from student-teacher coursework at the University of Victoria, not from measured results.

**Quoted in the simulation.**

*Student unit, not stated, Content Analysis: Psychomotor and Cognitive Subject Matter (2002), section Strokes: Overhead Forehand Stroke (clear). teaching material. Licence: not stated. https://web.uvic.ca/~thopper/Pe352/2002/MarkMarioBad11/Content_Analysis.html*

`uvic-pe352-2002-clear-follow-through-step`

### 21. Extending the elbow at contact

At contact on an overhead stroke, extend the elbow and turn the forearm over as you hit the shuttle. A Chinese University of Hong Kong handout describes the contact phase of the clear, smash and drop this way.

**Quoted in the simulation.**

*Physical Education Unit, The Chinese University of Hong Kong (no individual author named), Badminton (teaching handout, Physical Education Unit) (2024), section 2 (Overhead Strokes), Skill analysis. teaching material. Licence: not stated. https://cuhk.edu.hk/peu/Intranet/subjectmaterials/handouts/2024/NBD_e.pdf*

`cuhk-2024-overhead-contact-elbow`

### 22. Finishing the overhead forehand

After you hit an overhead stroke, let the racket swing forward and down, and finish on the side of your non-racket hand. A Chinese University of Hong Kong handout describes the follow-through of the clear, smash and drop this way.

*Physical Education Unit, The Chinese University of Hong Kong (no individual author named), Badminton (teaching handout, Physical Education Unit) (2024), section 2 (Overhead Strokes), Skill analysis. teaching material. Licence: not stated. https://cuhk.edu.hk/peu/Intranet/subjectmaterials/handouts/2024/NBD_e.pdf*

`cuhk-2024-overhead-follow-through`

### 23. Racket-up for the overhead forehand

To get ready for an overhead stroke, stand with your racket-side foot behind and your weight on it, bend the elbow to a right angle and point the racket up. As you start to hit, move your weight to the front foot and turn the body from the waist to the shoulders, with the elbow raised to ear height and the racket pointing down.

**Quoted in the simulation.**

*Physical Education Unit, The Chinese University of Hong Kong (no individual author named), Badminton (teaching handout, Physical Education Unit) (2024), section 2 (Overhead Strokes), Skill analysis. teaching material. Licence: not stated. https://cuhk.edu.hk/peu/Intranet/subjectmaterials/handouts/2024/NBD_e.pdf*

`cuhk-2024-overhead-racket-up`

### 24. Straight arm at contact on the clear

On a forehand clear, let your arm straighten naturally as you hit, and reach for a high contact point above and in front of your right shoulder. Let your left hand lead the turn of your body as the racket goes up. This comes from a Hong Kong teaching handbook written for right-handed players.

*陳運家, 洪友廉, 陳廣熙, 陳彩霞 (research team); 黃俊賢 (compiler), Badminton Teaching Handbook (Chinese University of Hong Kong research team) (2000), p 14 (overhead clear, action analysis). teaching material. Licence: not stated. http://ihome.cuhk.edu.hk/~b573775/qef*

`edcity-2000-clear-arm-straight-at-contact`

### 25. Forehand clear follow-through: turn, step, relax the arm down

After a forehand clear, let the follow-through carry on: your body keeps turning left, your weight moves forward and your right foot steps forward with it. Let the racket hand relax and finish low on your left side. This comes from a Hong Kong teaching handbook written for right-handed players.

*陳運家, 洪友廉, 陳廣熙, 陳彩霞 (research team); 黃俊賢 (compiler), Badminton Teaching Handbook (Chinese University of Hong Kong research team) (2000), p 14 (forehand clear, follow-through). teaching material. Licence: not stated. http://ihome.cuhk.edu.hk/~b573775/qef*

`edcity-2000-clear-follow-through`

### 26. Forehand clear preparation: side-on, weight back, elbow up

To prepare a forehand clear, stand side-on with your left shoulder to the net and your weight on your back foot. Keep the left shoulder slightly higher than the right. Then lift your right elbow high and take the forearm back. This comes from a Hong Kong teaching handbook written for right-handed players.

*陳運家, 洪友廉, 陳廣熙, 陳彩霞 (research team); 黃俊賢 (compiler), Badminton Teaching Handbook (Chinese University of Hong Kong research team) (2000), p 14 (forehand clear, preparation and backswing). teaching material. Licence: not stated. http://ihome.cuhk.edu.hk/~b573775/qef*

`edcity-2000-clear-preparation`

### 27. Smash cue and a target drill

For a forehand smash, remember the cue "legs push, waist turns, hand swings". The motion is the same as the drop shot, but with more force. Hit at the highest point in front of you, angled downward. To practise, aim at red, yellow and green targets on the other side of the court. This comes from a school lesson plan in Taiwan.

*Lin Yuan-ping (teacher named on the plan), Badminton forehand smash lesson plan (teaching plan, Taiwan high school; teacher named in the plan) (not stated), p 2 (section 2, main activity) and p 3 (section 3, drill operation). teaching material. Licence: not stated. https://teachernet.moe.edu.tw/storage/files/jun/0dnpjrNGn78jUadWK4WnSQb2GiYkeAZclCyc2dwP.pdf*

`moe-2023-smash-cue-and-red-yellow-green-drill`

### 28. Smash: prepare early with the elbow armed

Prepare early for the smash, with the elbow cocked and the racket high, so you can take the shuttle early. Hit it high and in front of you, with the racket face vertical or tilted slightly down so the shuttle does not rise. Move forward into the stroke to add power. A French federation booklet for school teachers lists these as what to look for in a smash drill.

*Fédération Française de Badminton, Badminton en EPS, livret collège (2026 edition) (2026), p. 42. teaching material. Licence: all rights reserved. https://frontwebservice.ffbad.org/storage/documents/pages/Impacter/Education/Badminton_scolaire_et_universitaire/Livret_EPS_2026_VF.pdf*

`ffbad-livret-eps-2026-smash-early-preparation`

### 29. After the forehand smash: follow through and step back to the court

After a forehand smash, let your arm finish its movement while your body keeps moving forward onto the front leg. Go straight into a chassé step to get back into position. These are teaching points from a French coaching sheet, not measured results.

*F. Schampanier, Le Smash (coaching sheet) (not stated), p. 1. expert opinion. Licence: not stated. https://badmania.fr/divers/contributions/schampanier_fabien/smash.pdf*

`schampanier-smash-follow-through-recovery`

### 30. Racket back, contact in front, elbow extended

Before an overhead stroke, carry the racket behind your back, with your hitting elbow raised above shoulder height. If you rest it on your shoulder instead, it is hard to swing with the elbow up. Meet the shuttle in front of your face with the elbow extended. A Japanese university class teaches this on the drop first, then keeps the same contact point for the smash and clear.

**Quoted in the simulation.**

*新村博信, 実践報告（スポーツ方法Ⅰ）【バドミントンの授業】（資料4 ルール改定 含む） (2006), pp. 1, 4. teaching material. Licence: not stated. https://www.rdche.hit-u.ac.jp/sports/07kyouikusiryou4.pdf*

`niimura-2006-overhead-contact-and-racket-back`

### 31. Smash follow-through toward the hitting-side knee

To keep your smash swing straight while you are learning, let the racket follow through towards the knee on your hitting side. Start gently, then swing harder a little at a time. These cues come from a Japanese university class for beginners, not from a test.

*新村博信, 実践報告（スポーツ方法Ⅰ）【バドミントンの授業】（資料4 ルール改定 含む） (2006), pp. 4, 5. teaching material. Licence: not stated. https://www.rdche.hit-u.ac.jp/sports/07kyouikusiryou4.pdf*

`niimura-2006-smash-follow-through-straight`

### 32. Clear feeding drill: scissor jump, then feed and hit

To build the forehand overhead clear, start with the scissor jump in shadow work. Pupils stand sideways on a line with their weight on the racket leg, make a scissor jump on the signal, and move forward after landing. Then work in groups of three. Player 1 throws the shuttle high for player 2 to hit a forehand clear with rotation, while player 3 on the other side of the net catches it and throws it back. Players rotate positions after 10 repetitions, and the teaching points focus on a side-on position and elbows at shoulder height.

*Badminton World Federation, Schools Badminton Lesson Plans - Throw and Hit (Shuttle Time) (2017), pp. 60-62. teaching material. Licence: all rights reserved. https://media.specialolympics.org/resources/sports-essentials/developmental-sports/Developmental-Sports-Shuttle-Time-Lesson-Plans-English.pdf*

`shuttle-time-clear-feeding-drill`

### 33. Forehand overhead clear: reach, rotate, land

For a forehand clear, drive up and forwards off your rear leg and reach to hit the shuttle powerfully above and slightly in front of your racket shoulder. Pull your front arm in to control the turn of your body, and land with your rear foot as the new front foot. Use a slightly higher clear when you need more time to recover your balance and position.

*Badminton World Federation, Schools Badminton Teachers' Manual (Shuttle Time) (2017), p. 71. teaching material. Licence: all rights reserved. https://www.bwfbadminton.org*

`shuttle-time-overhead-clear-technique`

### 34. Load the back leg and lift the elbow for a smash

Before a forehand smash, step back to load the rear leg and take a sideways stance. For a jumping smash, bring the elbow up and forwards as the racket goes back in the air, and keep an angle between the arm and the racket.

The body rotation also starts in the air, with the elbow leading and the forearm turning outwards.

*Badminton World Federation, BWF Badminton Coach Education Level 1 Coaches' Manual, Module 7 (2011), p 119 (Module 7, b. forehand smash). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2011-smash-preparation`

### 35. Keep the arm straight when smashing

If a forehand overhead smash goes flat instead of steeply downwards, check the elbow and arm at contact. A bent arm at contact usually comes from dropping the elbow, which makes the player push at the shuttle rather than throw at it.

The correction involves an upward throw with the arm at full stretch, though Downey leaves the details to the coach. Let the wrist whip the racket head over the top of the shuttle, so the smash is hit downwards. Advice like this comes from one coach's worked example, not from a measured study. The author also notes that no book can list every fault.

*Jake Downey, Better Badminton for All (1969), p 184 (worked example 2, overhead forehand smash). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-smash-bent-arm`

### 36. Finish the smash low with the elbow

After a forehand smash, let the racket head keep moving downwards through the finish, and let the forearm continue its turn. Then lower the elbow and bring it in close to the body.

A forehand smash starts from the middle or back of the court and travels quickly downwards toward the middle or back of the opponent's court.

*Th. Richard et al., Badminton: Technique de déplacement et de frappe (2016), p 2 (phase finale). teaching material. Licence: not stated. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1682014344/mobilesport-badminton--technique-de-frappe-smash-coup-droit.pdf*

`richard-2016-smash-finish`

### 37. Meet the smash above the head or shoulder

Aim to hit the smash with the shuttle above your head or shoulder, in line with the middle of your body, whenever you can. Lean the upper body slightly forward into the hit, and do not fully straighten the elbow at contact.

The sheet notes that a higher contact point, as in a jumping smash, gives a steeply angled hit. The sheet gives no measured data on this. A German lesson sheet places the contact point slightly in front of the body, so coaches should check which contact point suits each player.

*Th. Richard et al., Badminton: Technique de frappe: Smash coup droit (2016), p 1-2 (phase de frappe; variante). teaching material. Licence: all rights reserved. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1682014344/mobilesport-badminton--technique-de-frappe-smash-coup-droit.pdf*

`swiss-smash-contact-above-head`

### 38. Open the hip and lift the elbow before the forehand smash

Start the forehand smash with the hip and shoulder open and the elbow pulled back. Then push the hip forward quickly, and lift the elbow up and forward with force while the arm and forearm turn outward, so the racket face moves away from the contact point.

The teaching sheet describes this sequence in phases, but it reports no measurements of how the movement changes smash speed or accuracy. Treat it as a model of good form, not as proof that this order is the best one.

*Th. Richard et al., Badminton: Technique de frappe: Smash coup droit (2016), p 1-2 (phases de départ et d'élan). teaching material. Licence: all rights reserved. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1682014344/mobilesport-badminton--technique-de-frappe-smash-coup-droit.pdf*

`swiss-smash-elbow-lift-hip-turn`

### 39. Beginner high clear: elbow leads the swing

For a beginner's high clear, turn your body side-on to the net and pull the racket back with your racket hand. Lift the non-racket hand a little to help balance and to aim at the contact point. Start the swing by leading with the elbow, so the racket falls back naturally into the backswing. At contact, let the speed from the elbow pass into the wrist so the racket flicks out.

*安東 (badminton coach named in the article), 羽球新手老是肩膀痛手腕痠？教練親授正確握拍＆發力遠離運動傷害 (2026), section: 高遠球架拍三步驟 (high clear set-up steps). expert opinion. Licence: not stated. https://edh.tw/videos/421KUtx*

`anton-2026-high-clear-elbow`

### 40. Forehand-side clear: set-up, swing and contact

Use a forehand grip for the forehand-side clear, with the elbow and shoulder in a straight line at the start and the racket aimed at the shuttle. Move the hip forward, then lift and advance the elbow while the forearm turns, so the racket face moves away from the contact point. At contact, drive the arm and forearm into an explosive forward turn, and keep the elbow short of fully straight. Aim to hit the shuttle in line with your body or just behind it, above the head or shoulder, and let the racket finish moving downward after the hit.

*Th. Richard et al., Badminton: Technique de frappe: Dégagement côté coup droit (2016), p. 1. teaching material. Licence: not stated. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1682014344/mobilesport-badminton--technique-de-frappe-degagement-cte-coup-droit.pdf*

`baspo-2016-forehand-clear`

### 41. Teaching steps for the overhead clear

Players who cannot yet keep an overhead clear going back and forth often have several separate faults, not one. Before teaching the clear, make sure they have practised overhand throwing, which has a similar structure. In the racket swing, stress swinging the racket face through at the end of the stroke. Make the length of the incoming shuttle's path longer step by step, so the clear is built up gradually.

*Yasushi Iwata, Toshihiko Sanjo, Ayumi Imaeda, バドミントンの打動作における学習内容の抽出に向けての予備的研究―オーバーハンド・クリアに焦点を当てて― (2017), section 6. teaching material. Licence: not stated. https://soar-ir.repo.nii.ac.jp/record/19288/files/cril16-23.pdf*

`iwata-2017-clear-learning-steps`

### 42. Overhead smash contact and elbow height

When you smash, contact the shuttle at the highest point you can reach. If you jump, time the hit for while you are in the air; you can first practise the stroke without the jump. Lift your racket elbow up and forward as the racket swings over your head, then straighten the arm so the racket meets the shuttle at full reach. Your shoulders and hips turn toward the shuttle to move your body weight forward. Your non-racket arm stays bent at your side and extends the shoulder to help your trunk twist into the stroke.

**Quoted in the simulation.**

*Alfonso Moral Abásolo, José Antonio Rodríguez García, Análisis sistemático del remate en el bádminton, descomposición de la tarea motriz y progresión de ejercicios para su enseñanza (2009), section 2 and section 6. expert opinion. Licence: all rights reserved. https://efdeportes.com/efd129/analisis-sistematico-del-remate-en-el-badminton.htm*

`moral-2009-smash-cues`

### 43. Three drills for beginners' overhead clear

For players with no sports background, the authors suggest three drills for the overhead clear. First, shadow swings beside a wall help you swing the racket as close to a side-on plane as possible while you learn waist rotation and arm whip. Second, throwing a tube or a shuttle from a half-turned stance, turning the waist, helps create a late elbow. Third, hitting a shuttle hung at arm and racket height builds your sense of distance to the shuttle. The authors judged these drills useful from the faults they observed, but the paper does not report testing them.

*Yuko Ochi, Keisuke Arimura, Masahiro Hidaka, Yukihiro Goto, スポーツ経験の違いがバドミントンの打動作に及ぼす影響―オーバーハンドストローク練習のための基礎的資料として― (2021), p. 384. teaching material. Licence: not stated. https://shitennojiuniversity.repo.nii.ac.jp/record/368/files/Daigaku69-20.pdf*

`ochi-2021-clear-drills`

### 44. Smash: get the racket up early and hit high in front

To smash, get the racket up early. Keep the elbow bent and ready, with the racket head raised high, before the shuttle arrives. Meet the shuttle high in front of your body, with the racket face vertical or tipped slightly down, so the shuttle does not travel upward. Move forward into the hit for more power.

The source is a French school PE booklet written for teachers. Its success measure is the share of smashes that score in a drill, so it describes practice criteria rather than measured results.

**Quoted in the simulation.**

*Fédération Française de Badminton (FFBaD), Badminton en EPS, Livret Collège (Smash en multivolant, pp. 42 and 45) (not stated), pp 42 and 45. teaching material. Licence: not stated. https://frontwebservice.ffbad.org/api/documents/visit/3335*

`fr-ffbad-smash-early-preparation`

### 45. Move a clear from elbow-only swing to trunk turn

Watch whether a beginner's high clear is driven by the elbow alone. In one Japanese technical high school class, more than half of the students could only just hit the shuttle, bending only the elbow to avoid missing. To move a beginner on from an elbow-only clear, first raise the upper arm, then turn side-on and swing with trunk rotation. Last, take the racket back in front of the face so the clear travels far.

The stage order comes from a 2016 coaching theory by 升佑二郎 that the report cites, not from this class's data.

**Quoted in the simulation.**

*菅澤 悠 (romanised by the editor as Suga Yu), 空いた場所をめぐる攻防ができる 球技:ネット型バドミントンの授業 ～オーバーヘッドストロークの投動作プログラムによる学習を通して～ (2016), pp 3, 7 and 41 (PDF pages). expert opinion. Licence: not stated. https://www.pref.kanagawa.jp/documents/12027/907014.pdf*

`jp-kanagawa-clear-elbow-only-stages`

### 46. Throwing drill: elbow height and side-on stance

To build a high clear, practise a throwing drill first, and check two things: whether the elbow rises to ear height, and whether the body turns side-on to the net. In a Japanese technical high school class of 26 first-year students, 5 students had their elbow at ear height before the drill and 22 did after it. Side-on stance rose from 5 students to 20.

The study covers one class, measured in lessons 1 and 2 before the drill and in lessons 5 and 6 after it. The authors used chi-square tests and report the elbow change as significant at below 1 percent. The result shows an association within one class, not proof that the drill caused the change.

*菅澤 悠 (romanised by the editor as Suga Yu), 空いた場所をめぐる攻防ができる 球技:ネット型バドミントンの授業 ～オーバーヘッドストロークの投動作プログラムによる学習を通して～ (2016), pp 3, 7, 10 and 29 (PDF pages). measured study. Licence: not stated. https://www.pref.kanagawa.jp/documents/12027/907014.pdf*

`jp-kanagawa-throw-drill-elbow-side-on-measured`

### 47. Overhead backswing: elbow up and back

On the overhead forehand, bring your hitting elbow up and back as you prepare, so your hand finishes behind your head near the back of your neck. Keep the wrist bent so the lower end of the racket handle rests on the top of your shoulder. Hashman and Jones say this is the best position for building maximum racket head speed through the zip area of the stroke. Make this backswing while you move into position, on the same line as the oncoming shuttle.

**Quoted in the simulation.**

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), pp. 16-28 (PDF pages 22-34). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-overhead-backswing-elbow`

### 48. Lower body in the preparation for a standing smash

For a standing forehand smash, lower your body during the preparation so that your centre of mass is low just before the hit, then rise up into the shuttle. In a conference study of seven elite men and four college men, the elite players lowered their body more than the college players during the standing smash. The authors say the lower start conserves energy and lets the body release power in the action, and the elite players also moved upward faster before contact. The groups were small and the study measured the movement only, so it does not show that copying the pattern would improve a player's smash.

*Chien-Lu Tsai, Shaw-Shiun Chang, Chenfu Huang, Biomechanical analysis of differences in the badminton smash and jump smash between Taiwan elite and collegiate players (1998), pp 259-262, sections Methods and Results and Discussion; Table 1. measured study. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/990*

`tsai-1998-smash-body-lowering`

### 49. Turn the trunk and back leg away at take-back

On a smash, turn your trunk and your non-racket leg back, away from the net, as you take the racket back. Experienced university players turned their trunk and back leg further than students with no racket-sport training did. In a lab test, the club players rotated the trunk and non-racket leg further in the opposite direction of the swing during take-back, and the difference was significant. The authors read the back turn as a way to build a bigger swing. A Japanese study covered only 20 male students, so check the turn on your own video before you rely on it.

*Mikiya Shimizu, Takashi Uemura, Keita Ogawara, Eiji Ito, Hiroshi Yamada, A study on the kinetic chain during the smash motion of experienced and inexperienced badminton players (バドミントン競技経験者と未経験者のスマッシュ動作中の運動連鎖に関する研究) (2021), p 7 (abstract, result 1); pp 9-10 (method, sample). measured study. Licence: not stated. https://www.u-tokai.ac.jp/uploads/2024/02/ttj_of_sms_33_p07-14.pdf*

`shimizu-2021-smash-back-turn-at-takeback`

### 50. Squat and push off the rear leg before a jump smash

Before a jump smash, squat down with your knees and hips bent, and sit back as you bend at the ankles. Then push aggressively up and forwards off the rear leg to start the jump.

The advice comes from a federation manual's general jump coaching, not from a measured result for smashes. The manual shows the squat in its jump drills and does not name a knee angle to copy.

**Quoted in the simulation.**

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 7: Performance factor 2, technical (hitting skills) (overhead strokes) and Badminton Coach Education Coaches' Manual Level 1, Module 6: Performance factor 1, technical (movement skills) (jumping basics) (2017), p 61 and p 63 (PDF 85 and 87); p 118 and p 120 (PDF 145 and 147). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-jump-smash-squat-before-jump`

### 51. Start the overhead backswing early

For a forehand clear, take the racket back while you are still moving into position, not after you arrive. Lift your elbow and shoulder up as quickly as you can from wherever the racket finished your last shot, and turn side-on to the net. Then swing forward with only the slightest pause.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), p scan page 33-34 (printed numbers not verified). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-prepare-overhead-early`

### 52. Get back to base straight after the shot

As soon as you have hit a clear or a drop from the backhand corner, hurry back to your base in mid-court. Court position matters most right after the shot, because you need to regain base urgently and immediately. Learn court geometry so thoroughly that you can tell with your eyes shut where your opponent's back boundary line is, from any part of your court.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), pp 27-28. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-regain-base-after-clear`

## Group B: useful coaching knowledge

Good to store, but players will not see these until the app has somewhere to ask a question.

## Faults and fixes (group B)

### 53. Backhand dropshot faults

If your fast backhand dropshot hits the net, check your hitting position and racket face angle, and use a fast push action. If the fast backhand drop carries too far, slow the racket head and hit more gently. If it goes out at the side, stay in the hitting position until after impact, because starting to recover too early is one possible cause.

If a slow backhand dropshot falls into the net, check your hitting position and racket face angle, speed up the racket head, and push the shuttle. The advice comes from one coach's fault table, not from a measured study.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 78. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-backhand-drop-faults`

### 54. Falling backwards or off balance when you hit

If your weight falls backwards after you hit the shuttle, practise stopping before the hit and correct where you stand under the shuttle. If you jumped, practise landing in balance too. Falling backwards can come from poor posture, not stopping, a wrong hitting position or a poor landing.

If you reach the shuttle late, work on the start: use a bounce or a split jump, and check your stance. If you are slow to get back after hitting, practise light landings and quick changes of direction.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 61. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-balance-faults`

### 55. Block and push faults when returning a smash

If your block or push hits the net or floats too high, check your grip and the racket face angle, and stay still while you hit. If the block travels too far into the other court, you may be using too much force. Slow the racket head and push the shuttle, or try a glancing hit.

If the block goes off line, cock your hand fully by pointing the end of the racket handle at the shuttle before you hit, then follow through where you want the shuttle to go. The advice comes from one coach's fault table, not from a measured study.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 86. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-block-faults`

### 56. Clear faults: wrong flight, off line, late or slow to recover

If a clear flies on the wrong path or off line, check two things first: your hitting position and the angle of the racket face at contact. If you arrive late for the clear, choose the right start and correct your steps on the way to the shuttle.

If you are slow to get back after a clear, look at your balance during the swing and start moving as soon as the shuttle has gone. Steps that are too large also slow the recovery after a clear. Jake Downey lists these causes from coaching experience, not from measurements.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 68. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-clear-faults`

### 57. Drive faults and a two-stage drive practice

If your drive rises or hits the net, check the grip and the racket face angle. If the drive lacks speed, prepare earlier and throw the racket head at the shuttle. If the drive goes off line, follow through along the path you want instead of across your body.

Practise drives in two stages, in sets of ten. First stand in the midcourt and rally at medium pace, on the forehand, on the backhand and then mixed, and build up the speed slowly. Then add movement: start in the centre, travel to the side to hit, and return to the centre before the next drive.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 83. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-drive-faults`

### 58. Drop shot faults: in the net, too long, too high or read early

When a fast drop hits the net, check your hitting position and the racket face, and use a pushing action. When a fast drop carries too far, slow the racket head and hit more gently. When a slow drop floats too high, correct the hitting position and the racket face angle.

If your opponent keeps reaching your drop early, take up the smash position and start the swing as if to smash, then check it. Jake Downey's fault list for the drop comes from coaching experience.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 71. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-drop-faults`

### 59. Net shot faults on a low hairpin reply

If your low net reply hits the net, adjust your hitting position and the racket face angle, and push the shuttle. If the net shot goes too high, use a gentler push with a slower racket head, stay in your hitting position while you hit, or try a glancing hit.

If the net shot rises high enough but does not cross the net, change the racket face angle and follow through along the line of flight. The advice comes from one coach's fault table, not from a measured study.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 105. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-hairpin-net-faults`

### 60. High serve faults: too low, too short or too long

If your high serve is too low, check your hitting position and racket face angle, use a faster underarm throw with a whip action, and follow through fully. If the high serve falls short, cock your hand fully before you hit and speed up the racket head. If the high serve goes too long, slow the racket head down.

Practise high serves in sets of ten from both service courts, aiming near the centre line, the sideline or between them. The advice comes from one coach's fault table, not from a measured study.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 96. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-high-serve-faults`

### 61. Lift faults: too short, too low or off line

If your lift lands short of the rear court, check your grip and the racket face angle, then hit with a stronger tap or whip the racket head through faster. If the lift stays too low, make sure the racket face is under the shuttle so you hit it from below.

If the lift goes out at the back, use less force and check the racket face. If it goes off line, follow through in the direction you want the shuttle to travel. The book calls this stroke a lob. The advice comes from one coach's fault table, not from a measured study.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 107. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-lift-faults`

### 62. Practising the lift as a smash return

Practise lifting a smash in sets of ten. First stand in the centre of the midcourt while a partner smashes to your backhand and then to your forehand, and keep the smasher at the back with deep lifts. Then add movement from the midcourt to the side and back again.

Lift high enough to give yourself time to get back to a defensive stance before the next smash. If the practice is too hard, ask your partner for medium-paced smashes first. The practice comes from one coach's book, not from a measured study.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 91. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-lift-smash-return-practice`

### 63. Diagnose your own stroke step by step

Start with the problem you can see or feel: the shuttle does not go where you want, or the swing feels slow, awkward or out of control. Then go through the stroke in order and mark each part as fine or not: starting position, movement to the shuttle, hitting position, racket preparation, grip, racket head speed, racket face, follow-through and recovery.

The visible problem and the real cause can be in different parts of the stroke. In Jake Downey's own example, a flat smash came from stepping forward just before the hit, which left the player under the shuttle instead of behind it.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 109. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-self-diagnosis`

### 64. Smash faults: flat, in the net, off line or weak

A smash that flies flat or hits the net usually points to two things: where you stood and which way the racket face pointed. Get your shoulders behind the shuttle, with the shuttle high and in front of you, and point the racket face down at contact. If the smash goes off line, also check that the racket follows through toward the target.

A smash that lacks power can come from a poor hitting position, an incomplete preparation, a slow racket head or an accidental slice. Grip the racket gently, throw the arm faster in the hitting phase, and meet the shuttle with a flat racket face. The causes and corrections are one national coach's checklist, not test results.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 64. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-smash-faults`

### 65. Standard, attacking and defensive clears

Choose the clear by what you need from it. A standard clear moves your opponent to the back of the court. An attacking clear flies lower and faster, so your opponent gets to the shuttle late. A defensive clear moves your opponent back and buys you time to return to position.

All three clears use the same sideways throwing position. Meet the clear with a flat racket face that points upward, and tilt the face to suit the height you want.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 67. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-three-clears`

### 66. Check footwork when the clear is late

If your overhead forehand clear arrives late and rushed, check your footwork before your arm. In one coach's worked example, the player moved late for the stroke, so the hit became a quick attempt at the shuttle. The coach judged that slow footwork had affected the whole stroke, with each phase getting worse. The fix was footwork practice to quicken the feet. The advice comes from one coach's example, not from a measured study.

*Jake Downey, Better Badminton for All (1969), p. 184 (worked example 1, overhead forehand clear). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-clear-slow-footwork`

### 67. Hold the racket lightly so the hand can cock

If you grip the racket handle too tightly, your hand will not cock easily and changing grip will be slow. Try this drill: hold the handle with your thumb and first two or three fingers only, and rally with a partner, changing grip as the shuttle requires. Your hand should cock fully and the racket should feel loose. Then hold the handle gently with all your fingers, keeping the hand fully cocked. The drill comes from one coach's book, not from a measured study.

*Jake Downey, Excelling at Badminton (1993), p. 47 (grip tension practices, racket skill section). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-gripping-too-tight`

### 68. Stay behind the shuttle to smash steeply

If your forehand smash goes flat instead of steeply down, check whether you step forwards before you hit. Stay in your hitting position, behind the shuttle, until after impact, and only then start to recover. Stepping forward puts you under the shuttle, so the racket face points forwards and the racket head has not reached full speed at contact. Both direction and power are lost. To practise this, have a partner feed single shuttles that drop in front of you, so you must stay behind each one until the hit is finished. The advice comes from one coach's worked analysis, not from a measured study.

*Jake Downey, Excelling at Badminton (1993), pp. 109-110 (worked analysis, correction and practice for the smash). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-smash-steps-forward-flat`

### 69. Backhand clear and drop: elbow up too early and long swings

On a backhand clear or drop, lifting the elbow too early loses flow and power. Keep it down in the preparation, then flow quickly into the hit without a pause.

If the swing is long, turn the upper and lower arm instead of swinging from the shoulder. On the clear, punch the shuttle and let the racket rebound. If you miss the shuttle, practise on a hanging balloon first.

*Badminton England, Key Stage 3 Badminton England Smash Up Resource (v2) (2023), p. 22, 24. coaching manual. Licence: all rights reserved. https://www.pescholar.com/wp-content/uploads/2023/05/Key-Stage-3-Badminton-England-Smash-Up-Resource-v2.pdf*

`be-smash-up-backhand-overhead-faults`

### 70. Drives: use arm rotation instead of a big shoulder swing

A big swing from the shoulder is a common drive fault on both sides. On the forehand, make power by turning the arm, and let the racket rebound so the follow-through stays short.

On the backhand, stand with your back to the net, close enough to feel it on the back of your head, and shadow the drive without the racket head touching the net on the backswing. Then repeat it with a shuttle. To check balance on the forehand drive, freeze at impact and look at where your non-racket arm is.

*Badminton England, Key Stage 3 Badminton England Smash Up Resource (v2) (2023), p. 15-16. coaching manual. Licence: all rights reserved. https://www.pescholar.com/wp-content/uploads/2023/05/Key-Stage-3-Badminton-England-Smash-Up-Resource-v2.pdf*

`be-smash-up-drive-faults`

### 71. Forehand drop: keep the throwing action, then slow the racket

A common fault on the drop is to stop throwing and simply point and poke at the shuttle. The fix is to throw, then slow the racket: start the same throwing swing and take the speed off afterwards.

If contact is too low, practise striking a balloon hung at a height that makes you reach. Aim to meet the shuttle above the racket shoulder.

*Badminton England, Key Stage 3 Badminton England Smash Up Resource (v2) (2023), p. 11. coaching manual. Licence: all rights reserved. https://www.pescholar.com/wp-content/uploads/2023/05/Key-Stage-3-Badminton-England-Smash-Up-Resource-v2.pdf*

`be-smash-up-drop-faults`

### 72. Forehand lift: long swings, dragged shuttles and a twisted lunge

If your lift drifts cross-court, hit along the line you want. Shadow the shot with the racket head travelling along the tramline for as long as possible, then have a partner throw shuttles along that line for you to lift back.

If your swing is too long, flick the shuttle instead, and count how many lifts you can play without the racket head going behind your body. In the lunge, check that the knee bends in the direction the foot points.

*Badminton England, Key Stage 3 Badminton England Smash Up Resource (v2) (2023), p. 7. coaching manual. Licence: all rights reserved. https://www.pescholar.com/wp-content/uploads/2023/05/Key-Stage-3-Badminton-England-Smash-Up-Resource-v2.pdf*

`be-smash-up-lift-faults`

### 73. Net shot: tilted strings, a soft push and a high contact

On a forehand net shot, keep your hand above the racket head and let the strings slope towards the net. If you lack control, push the shuttle rather than hit it, with a relaxed grip and a firm wrist.

If you take it too low, fix a spare shuttle in the net 30 cm below the tape and practise net shots with the racket above that mark.

*Badminton England, Key Stage 3 Badminton England Smash Up Resource (v2) (2023), p. 5. coaching manual. Licence: all rights reserved. https://www.pescholar.com/wp-content/uploads/2023/05/Key-Stage-3-Badminton-England-Smash-Up-Resource-v2.pdf*

`be-smash-up-net-shot-faults`

### 74. Power from the forearm, not a wrist flick

On a forehand smash or clear, do not try to add power with a flick of the wrist. Swing the racket forward by turning the upper arm inward at the shoulder and turning the forearm over. In early filming by these authors, those two rotations together were estimated to supply 53% of the final speed in the smash.

To build the forearm turn, clear from one back doubles service line to the other using only the forearm turn, with as little elbow straightening as possible. This is a first stage only: once the power is satisfactory, add the elbow and shoulder back into the full swing. The source is a review by the coaches who did the filming, and it does not test the drill.

*David B. Waddell, Barbara A. Gowitzke, Biomechanical principles applied to badminton power strokes (2000), pp. 1-2 and 4-5 (Introduction; Results and Discussion; Practical Applications). review. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/2233*

`waddell-2000-smash-forearm-not-wrist`

### 75. Keep the smash swing continuous

On an overhead forehand smash or clear, keep the swing one continuous movement, with no pause between the backswing and the forward swing. Take a quick backswing rather than a long one, and let the trunk start the forward swing, with the shoulder and then the forearm following it.

A review of laboratory filming quotes an earlier coaching source that says there must not be any break between the preparation and the hit. The review gives this as a biomechanical principle. The review does not test whether a continuous swing produces more power in players.

*David B. Waddell, Barbara A. Gowitzke, Biomechanical principles applied to badminton power strokes (2000), p. 3 (Results and Discussion, principles 2 and 3). review. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/2233*

`waddell-2000-smash-no-pause-hips-first`

### 76. Bunch the fingers for a power smash grip

One grip described for overhead power is to bunch your fingers around the handle and bend them well, instead of spreading them in a shake-hands grip. The bunched-finger grip lets the racket form a sharp angle with the forearm, which can be as large as ninety degrees, so the shoulder and forearm rotations sweep the racket head through a larger arc.

The review calls this a power grip, a term it attributes to earlier researchers, Rantzmayer and Niesner. The review does not report a test that compares this grip with other grips for shuttle speed.

*David B. Waddell, Barbara A. Gowitzke, Biomechanical principles applied to badminton power strokes (2000), p. 2 (Results and Discussion, power grip). review. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/2233*

`waddell-2000-smash-power-grip-bunched-fingers`

### 77. Grip and sideways stance for overhead clears

For an overhead clear, hold the racket with a shake hand grip, not like a frying pan. Use a sideways stance so you can get power and accuracy into the shot.

Do not keep squatting lower to reach each overhead clear. Learn when to hit underarm instead of hitting everything above the head.

*Oak National Academy, Underarm and overhead clears to maintain a rally (KS3 PE, Net and wall games: technical proficiency and problem solving through badminton) (2026), section Key learning points. teaching material. Licence: Open Government Licence version 3.0. https://www.thenational.academy/teachers/programmes/physical-education-secondary-ks3/units/net-and-wall-games-technical-proficiency-and-problem-solving-through-badminton/lessons/underarm-and-overhead-clears-to-maintain-a-rally*

`oak-2026-clear-grip-and-stance`

### 78. Small swing on drop and net shots

On a drop shot or a net shot, do not swing at the shuttle. Reduce your backswing and almost stop your follow through, so the shuttle trickles just over the net.

Drop shots from the back need very little follow through, and a racket held close to the net gives a soft net shot.

*Oak National Academy, Drop shots and net play (KS3 PE, Net and wall games: understand effective performance in badminton) (2026), section Key learning points. teaching material. Licence: Open Government Licence version 3.0. https://www.thenational.academy/teachers/programmes/physical-education-secondary-ks3/units/net-and-wall-games-understand-effective-performance-in-badminton/lessons/drop-shots-and-net-play*

`oak-2026-drop-net-small-swing`

### 79. Get behind the shuttle for an overhead attack

To attack an overhead forehand, get behind and underneath the shuttle before you swing. Adjust your footwork to the shuttle's flight so you have room to swing and make a clean contact.

*Oak National Academy, Forehand shots (KS4 GCSE PE, Non-examined assessment badminton practical) (2026), section Key learning points. teaching material. Licence: Open Government Licence version 3.0. https://www.thenational.academy/teachers/programmes/physical-education-secondary-ks4-gcse-aqa/units/non-examined-assessment-badminton-practical/lessons/forehand-shots*

`oak-2026-forehand-overhead-behind-shuttle`

### 80. Vary pace and angle rather than hitting hard

Do not make hitting hard and fast your top priority. Vary the pace, angle and place where you hit the shuttle to create chances to win the point.

*Oak National Academy, Forehand shots (KS4 GCSE PE, Non-examined assessment badminton practical) (2026), section Key learning points. teaching material. Licence: Open Government Licence version 3.0. https://www.thenational.academy/teachers/programmes/physical-education-secondary-ks4-gcse-aqa/units/non-examined-assessment-badminton-practical/lessons/forehand-shots*

`oak-2026-vary-pace-angle-not-hard`

### 81. Weight on the back leg before an overhead stroke

Before an overhead stroke, stand with the racket-side leg behind you and your feet one behind the other, pointing in the direction you want to hit. Keep most of your weight on the back leg while you wait for the shuttle. On the scissor jump, take off from both legs together, with most of the push coming from the back leg.

The source is a German online badminton textbook (Wikibooks, translated and shortened). The textbook describes this ready position as the preparation for the stroke and for the jump around, not as a measured result.

*Wikibooks contributors, Badminton: Lauftechnik (Wikibooks, German) (2018), section Vorbereitung and section Absprung (Umsprung). teaching material. Licence: CC BY-SA (Creative Commons Namensnennung - Weitergabe unter gleichen Bedingungen, as printed on the page). https://de.wikibooks.org/wiki/Badminton:_Lauftechnik*

`wikibooks-de-overhead-rear-leg-weight`

### 82. Learn to hit in front of you with your back to a wall

To learn to hit the shuttle from in front of you, rally with your back against a wall. Press your back flat to it, with your feet about 15 cm away and your knees comfortably bent, and exchange taps and pushes with a partner about 8 metres away. If your elbow knocks the wall as the racket arm goes back, that reminds you to meet the shuttle in front of your body.

*Jake Downey, Excelling at Badminton (Beyond the Basics series) (1993), pp 46-47 (PDF pages). teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-wall-hit-from-front`

### 83. Practise alone against a wall

To practise on your own, find a flat, smooth wall and rally against it with taps and pushes. A tap action makes the shuttle travel quickly, and a push action makes it travel slowly, so use the wall to train both. The shuttle rebounds well enough from a smooth wall to practise hitting technique, grips and changing your grip. Regular practice of this kind also builds the muscular endurance and strength you need in your fingers and racket arm. If the wall is high enough, you can also practise backhand clears, clears and smashes against it.

*Jake Downey, Excelling at Badminton (Beyond the Basics series) (1993), pp 46-47 (PDF pages). teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-wall-taps-pushes`

### 84. Overhead clear and smash feed drill in pairs

Practise overhead clears and smashes in pairs. One partner hits a high underarm feed, and the other hits back aiming for a marked area. The feeder judges where the shuttle lands, and each player attempts 10 shots before swapping roles. Make the target area smaller to progress the game, or larger to make it easier.

*Student unit, not stated, OverHEAD CLEAR & SMASH (2010), section Overhead Clear & Smash: progressive game structure. teaching material. Licence: not stated. https://web.uvic.ca/~thopper/WEB/452/Units_2010/SteveRoxie/EPHE452/Overhead_Clear_Smash.html*

`uvic-ephe452-2010-overhead-feed-drill`

### 85. Smash drilling with a coach against routine practice

To make your smash more accurate, repeat it in drills with a clear target, and have a coach correct faults as you go. In a 2026 study at an Indonesian school, players aged 11 to 12 did 16 drill sessions with a coach feeding and correcting. Their accuracy score rose from 18.83 to 24.50, while a group that kept its usual training stayed near 18.

The drill group improved by 6 points more than the other group, but the final scores of the two groups were not significantly different. There were only six boys in each group, they were not assigned at random, and nobody checked whether the gain lasted.

*M. Alawi Sani, R. Hariyo Padmoyo, Bayu Purwo Adhi, Pengaruh Latihan Drilling Smash terhadap Ketepatan Smash Badminton pada Siswa MTs NW Lenek 1 (2026), pp. 368, 373. measured study. Licence: CC BY-SA 4.0 (as printed in the article). https://ejurnal.ung.ac.id/index.php/tominisports/article/view/42603*

`sani-2026-smash-drilling-vs-routine`

### 86. Drill and shot-pattern training for smash accuracy

For smash accuracy, repeated smash drills can raise test scores, but read the comparison with care. In a 2016 Yogyakarta study, 18 male junior players aged 10 to 12 trained for 16 sessions at six sessions a week. One group did drill training and the other did a shot-pattern routine.

Both groups improved on the PBSI smash test. The drill group's mean rose from 13.11 to 21.11, and the pattern group's from 15.67 to 18.22. The study had no untreated control group, and the post-test gap between the two methods was not significant.

*Sukmara Aldo Wiratama, Pengaruh Metode Latihan Drill dan Pola Pukulan terhadap Ketepatan Smash Atlet Bulutangkis Putra Usia 10-12 Tahun di PB Jaya Raya Satria Yogyakarta (2016), section Hasil Penelitian and Pembahasan. measured study. Licence: not stated. https://journal.student.uny.ac.id/pko/article/download/2106/1803*

`wiratama-2016-smash-drill-vs-shot-pattern`

### 87. Contact point for the clear and the smash

For a high clear, meet the shuttle above and behind the body, with the racket face up and to the front, and send it up and high from the rear court toward the opponent's rear court. For a smash, meet the shuttle above and in front of the body, with the racket face front and downward, and hit it downward forcefully toward the opponent's mid-court or rear court. The handout gives these as the aims of each shot.

*Physical Education Unit, The Chinese University of Hong Kong (no individual author named), Badminton (teaching handout, Physical Education Unit) (2024), section 2 (Overhead Strokes), Skill analysis. teaching material. Licence: not stated. https://cuhk.edu.hk/peu/Intranet/subjectmaterials/handouts/2024/NBD_e.pdf*

`cuhk-2024-clear-smash-contact-point`

### 88. Overhead drop: same preparation as the clear, contact further forward

Prepare and swing back for an overhead drop exactly as you would for a forehand clear. Contact the shuttle above and slightly in front of your right shoulder, further forward than on a clear. At contact, turn the racket face slightly to the side and slow the forearm suddenly. This comes from a Hong Kong teaching handbook written for right-handed players.

*陳運家, 洪友廉, 陳廣熙, 陳彩霞 (research team); 黃俊賢 (compiler), Badminton Teaching Handbook (Chinese University of Hong Kong research team) (2000), p 18 (drop shot). teaching material. Licence: not stated. http://ihome.cuhk.edu.hk/~b573775/qef*

`edcity-2000-drop-contact`

### 89. Smash contact at the highest point

On a smash, hit the shuttle at the highest point you can, slightly in front of and above your right shoulder. Tilt the racket slightly forward at contact and hit with the full face. Time it so the shuttle meets the middle of the strings. This comes from a Hong Kong teaching handbook written for right-handed players.

*陳運家, 洪友廉, 陳廣熙, 陳彩霞 (research team); 黃俊賢 (compiler), Badminton Teaching Handbook (Chinese University of Hong Kong research team) (2000), p 20 (smash, action analysis). teaching material. Licence: not stated. http://ihome.cuhk.edu.hk/~b573775/qef*

`edcity-2000-smash-contact-highest-point`

### 90. Multi-shuttle smash drill with targets

Practise the smash in a multi-shuttle drill. The server varies the length of the serve, and the smasher aims at marked zones. Work for about one and a half to two minutes, then swap roles. Each target hit scores more or less according to how hard it is. For a constant block, the smasher only smashes; for a variable block, the smasher alternates smash and clear depending on where the shuttle is hit. Count the points scored from smashes divided by the smashes attempted.

*Fédération Française de Badminton, Badminton en EPS, livret collège (2026 edition) (2026), p. 42. teaching material. Licence: all rights reserved. https://frontwebservice.ffbad.org/storage/documents/pages/Impacter/Education/Badminton_scolaire_et_universitaire/Livret_EPS_2026_VF.pdf*

`ffbad-livret-eps-2026-smash-multishuttle-drill`

### 91. Drive the smash with the back leg

For a forehand smash, take support on your back leg and push your body forward as the arm starts its swing. A small jump at that moment adds your body weight to the hit and can make the smash more powerful. These are teaching points from a French coaching sheet, not measured results.

*F. Schampanier, Le Smash (coaching sheet) (not stated), p. 1. expert opinion. Licence: not stated. https://badmania.fr/divers/contributions/schampanier_fabien/smash.pdf*

`schampanier-smash-back-leg-drive`

### 92. Forehand smash: hit in front, racket face down

On a forehand smash, hit the shuttle well in front of your body with the racket face angled towards the floor. The swing follows the clear, but contact is further forward so the shuttle travels down. Turn the body faster than on a clear and extend the forearm more fully for power. These are teaching points from a French coaching sheet, not measured results.

*F. Schampanier, Le Smash (coaching sheet) (not stated), p. 1. expert opinion. Licence: not stated. https://badmania.fr/divers/contributions/schampanier_fabien/smash.pdf*

`schampanier-smash-contact-in-front`

### 93. Same preparation for clear, smash and drop

Prepare your smash, clear and drop in the same way, so your opponent gets no early hint about which shot is coming. Do not smash without thinking against good, well-placed defenders: a soft return can catch you off balance after the swing. These are teaching points from a French coaching sheet, not measured results.

*F. Schampanier, Le Smash (coaching sheet) (not stated), p. 1. expert opinion. Licence: not stated. https://badmania.fr/divers/contributions/schampanier_fabien/smash.pdf*

`schampanier-smash-same-preparation`

### 94. Weight shift when the shuttle must be chased

When you have to move to reach a high clear, read the shuttle's path and speed and get under it early. That gives you time to move your weight smoothly from the back foot to the front foot.

In a five-session class for 20 beginners at a Japanese university, weight transfer was the part the fewest students managed in the drill where they had to move to the shuttle.

*藤田育郎, 竹内玲, バドミントンのハイクリアの学習指導に関する検討 ―動いてくるシャトルへの対処に着目した運動課題の有効性― (2020), p. 17. teaching material. Licence: not stated. https://soar-ir.repo.nii.ac.jp/record/21543/files/nagano_JPES26_11.pdf*

`fujita-takeuchi-2020-clear-weight-shift-moving-shuttle`

### 95. Clear: same contact point, bigger step

To turn your smash swing into a high clear, keep the same contact point in front of your body and take a bigger step, moving your weight from the hitting-side foot to the other foot. The direction of your step sets the direction of the shuttle. These cues come from a Japanese university class for beginners, not from a test.

*新村博信, 実践報告（スポーツ方法Ⅰ）【バドミントンの授業】（資料4 ルール改定 含む） (2006), pp. 4, 5. teaching material. Licence: not stated. https://www.rdche.hit-u.ac.jp/sports/07kyouikusiryou4.pdf*

`niimura-2006-clear-bigger-weight-shift`

### 96. Light swing with the elbow as pivot first

When you first learn the smash, do not hit hard. Swing lightly and use the elbow as the pivot point of the swing.

Players who push for power tend to drop the elbow and swing like a throw. The shuttle then goes into the net or over the back line. The advice in Hitotsubashi University's beginner class report comes from classroom practice, not from a measured study.

*新村博信, 実践報告（スポーツ方法Ⅰ）【バドミントンの授業】（資料4 ルール改定 含む） (2006), p. 2. teaching material. Licence: not stated. https://www.rdche.hit-u.ac.jp/sports/07kyouikusiryou4.pdf*

`niimura-2006-smash-light-swing-elbow-pivot`

### 97. Clear distance game with a marker

To train clear length, put a marker five big steps back from the net and take turns to clear past it. If your shuttle falls short of the marker, your partner wins the point. Keep your elbows at shoulder height, move the racket hand actively to the shuttle and hit it at a high point. Use a smaller target to make it harder.

*Badminton World Federation, Schools Badminton Lesson Plans - Throw and Hit (Shuttle Time) (2017), p. 66 (Lesson 14). teaching material. Licence: all rights reserved. https://media.specialolympics.org/resources/sports-essentials/developmental-sports/Developmental-Sports-Shuttle-Time-Lesson-Plans-English.pdf*

`shuttle-time-clear-marker-game`

### 98. Partner drill: forehand clear rally for height and length

To practise forehand clears with a partner, start with a high lift to the rear court and rally only with forehand clears, each hitting as high and as long as you can. Move back to the centre between shots and tell each other how long the clears are. To make it harder, touch the short service line with your racket between shots. You can also play it without a net.

*Badminton World Federation, Schools Badminton Lesson Plans - Throw and Hit (Shuttle Time) (2017), pp. 62-65 (Lessons 13 and 14). teaching material. Licence: all rights reserved. https://media.specialolympics.org/resources/sports-essentials/developmental-sports/Developmental-Sports-Shuttle-Time-Lesson-Plans-English.pdf*

`shuttle-time-clear-pair-rally`

### 99. Forehand smash: interception in front and downward hit

For a forehand smash, prepare as you would for a clear, then speed up the racket and upper body much more at the end of the shot. Hit the shuttle in front of your body, with a strong throwing action, in a downward direction. The net can be lowered in practice where needed.

*Badminton World Federation, Schools Badminton Lesson Plans - Throw and Hit (Shuttle Time) (2017), pp. 77-78. teaching material. Licence: all rights reserved. https://media.specialolympics.org/resources/sports-essentials/developmental-sports/Developmental-Sports-Shuttle-Time-Lesson-Plans-English.pdf*

`shuttle-time-forehand-smash-contact`

### 100. Drop drill: same feed, push at contact

To practise the overhead drop shot, use the same feed as the clear. Player 1 throws the shuttle high for player 2 to hit a forehand drop with rotation, and player 3 on the other side of the net throws it back. Keep a high interception point, but check the throwing action before impact and strike the shuttle with a pushing action. Player 3 gives feedback on accuracy, and players rotate after 10 repetitions.

*Badminton World Federation, Schools Badminton Lesson Plans - Throw and Hit (Shuttle Time) (2017), pp. 68-70. teaching material. Licence: all rights reserved. https://media.specialolympics.org/resources/sports-essentials/developmental-sports/Developmental-Sports-Shuttle-Time-Lesson-Plans-English.pdf*

`shuttle-time-overhead-drop-drill`

### 101. Forehand overhead drop: same action, push at contact

For a forehand overhead drop shot, use the same hitting action as the clear, then finish with a push instead of a full hit. Just before contact, stop the rotation of the arm and push through the shuttle. A drop goes from your rear court to the forecourt of your opponent. A longer drop tends to land just beyond the low service line, and a shorter drop lands between that line and the net. Use the drop in the attacking zone to make space in the rear court and to make your opponent off-balance.

*Badminton World Federation, Schools Badminton Teachers' Manual (Shuttle Time) (2017), p. 73. teaching material. Licence: all rights reserved. https://www.bwfbadminton.org*

`shuttle-time-overhead-drop-technique`

### 102. Overhead strokes: grip, forearm rotation and early interception

Use throwing games to learn the forehand overhead stroke, because the technique is basically an overhead throwing action. The manual lists a basic grip, supination on the backswing, pronation on the forward swing, and intercepting the shuttle as early as possible as very important for every overhead stroke. The manual says the throwing games in the lessons greatly assist in developing this technique.

*Badminton World Federation, Schools Badminton Teachers' Manual (Shuttle Time) (2017), p. 78. teaching material. Licence: all rights reserved. https://www.bwfbadminton.org*

`shuttle-time-overhead-general-elements`

### 103. Overhead throwing game: side on, full shoulder turn

Use a throwing game with the scissor jump to teach the overhead action. Pupils run backwards, throw a shuttle, beanbag or sponge ball for maximum distance, then run forward to pick it up. Use the racket arm only, stay side on, turn the shoulders fully and release high. The teaching points say to stay side on for maximum efficiency. Reduce the number of players to make the game harder, or change the playing area to vary the difficulty.

*Badminton World Federation, Schools Badminton Lesson Plans - Throw and Hit (Shuttle Time) (2017), p. 64. teaching material. Licence: all rights reserved. https://media.specialolympics.org/resources/sports-essentials/developmental-sports/Developmental-Sports-Shuttle-Time-Lesson-Plans-English.pdf*

`shuttle-time-throw-body-turn`

### 104. Forehand short serve that gets attacked: skim the net

If your short serve gets hit down at you, it is probably crossing the net too high. It should skim the net and start to drop straight after it, so the receiver has to hit upwards. On a forehand short serve, keep the wrist cocked, push the shuttle gently rather than flicking it, and keep the racket head low as it follows the shuttle.

*Jake Downey, Better Badminton for All (1969), p. 28-29 (PDF). teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-short-serve-attacked`

### 105. Short clear: slicing the racket face

If your clear lands short of the back of the court, you may be slicing across the shuttle. A sliced hit pushes the force off-centre and spins the shuttle, so less of it goes into distance. Adjust the racket face so it meets the shuttle flat, and put the force straight through it.

*Jake Downey, Excelling at Badminton (Beyond the Basics) (1993), p. 44 (PDF page 44 of the saved text). teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-clear-short-slicing`

### 106. Forehand low serve: flat path and forward follow-through

To keep a low serve safe from attack, keep the shuttle's path as flat as you can. Look at the net and the target first, then fix your eyes on the shuttle until you have hit it. Follow through gently but firmly along the line of the shuttle, moving the racket forward rather than up, because receivers come in fast to kill serves that go too high.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), p. 48 (PDF). teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-low-serve-flat-path`

### 107. Solo overhead practice with a hanging shuttle

To practise overhead hits without a partner, hang a shuttle and hit it. Hold a basic grip and strike it with a forehand overhead action, then turn, change to a corner grip and strike the same shuttle with a backhand overhead hit. For the backhand on its own, stand with your back to the net and hit a hanging object from slightly behind your body, at shoulder height or above your head.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 109-110 (PDF). teaching material. Licence: all rights reserved. https://bwfbadminton.org*

`bwf-l1-hanging-shuttle-solo-overhead`

### 108. Stop and balance before the overhead hit after running back

When a high, deep serve sends you backwards for an overhead smash or clear, move quickly to get behind the shuttle, then stop and balance before you hit. Downey says the situation is then similar to any overhead stroke.

You can start the racket preparation while you are still travelling to the back of the court, or once you arrive there. Downey leaves that choice to the player and says it is made naturally, according to the time available in the situation.

*Jake Downey, Better Badminton for All (1969), pp 32-33. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-backward-travel-hit`

### 109. High serve in singles: how high, and how to check it

In singles, hit your high serve high enough to pass over an opponent who has arm and racket stretched up. To check it, stand in the receiver's place yourself while someone else serves. A high enough serve falls slowly and almost straight down near the back line. When you practise alone, chalk target areas on the court, hit ten serves at a time and write down your score to see your progress.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), pp. 44-55 (PDF). teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-high-serve-height`

### 110. Wrist pain when gripping: home care and when to get help

If your wrist hurts when you grip the racket, rest it when you can and stop or cut down the activities that cause the pain. The NHS says not to grip anything too tightly, and not to try to work out the cause yourself.

See a doctor if the pain stops your normal activities, gets worse, keeps coming back, or has not improved after 2 weeks of care at home. Also see one if you have tingling or loss of sensation, have diabetes, have a high temperature and feel unwell, or your wrist is painful, warm, swollen and stiff.

Get urgent medical help (NHS 111 in the UK) if the pain is severe, you feel faint, sick or unwell, you heard a snap or pop when it was injured, you cannot move your wrist or hold things, it has changed shape or colour, you have a very painful, hot or red lump, or you have lost feeling in your hand. This is general health information, not a diagnosis.

*NHS (National Health Service), Wrist pain (2025), section Wrist pain (page last reviewed 5 November 2025). teaching material. Licence: all rights reserved. https://www.nhs.uk/conditions/hand-pain/wrist-pain/*

`nhs-2025-wrist-pain-grip`

### 111. Shadow a stroke, then repeat it with your eyes closed

To learn the feel of a new stroke, shadow it before you hit a shuttle. Copy a coach's movement first, then shadow the stroke without the coach to copy, then shadow it with your eyes closed. The BWF Level 1 manual starts its net kill, block and backhand drive practices this way, before moving on to hand-fed shuttles.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 106-113 (net kill, block and drive practices). teaching material. Licence: all rights reserved. https://bwfbadminton.org*

`bwf-l1-shadow-stroke-eyes-closed`

### 112. Learn the smash slowly, in three stages

The hardest parts of a forehand smash are the wrist action and the timing of the hit, so learn the swing slowly in three stages. First practise the backswing. Then practise the throwing action, with the wrist whipping forwards and down. Last, practise the follow-through and getting back in balance. Once each stage feels right, join them into one continuous movement.

*Jake Downey, Better Badminton for All (1969), p. 21 (PDF). teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-smash-in-slow-stages`

### 113. Move back under a falling shuttle

If a clear goes deep to your backhand corner and you are slightly forward of base, keep your eyes on the shuttle and move backwards quickly. Chasse lightly and rapidly, aiming to get slightly behind and in line with the falling shuttle. Your racket should be ready to hit as you move.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), p 33. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-falling-shuttle-position`

### 114. Start the forward swing as the shuttle drops

On a high serve, begin your forward swing as you release the shuttle. You may feel hurried at first and rush at the shuttle. There is more time than you think. With concentrated practice you will acquire the timing that lets you make contact at the desired spot in the swing of your racket.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), p 45. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-high-serve-timing`

## Smash and clear (group B)

### 115. When to use the stik smash

Use the forehand overhead stik smash in response to a lift or clear. Jump sideways, and sometimes slightly backwards, to the shuttle, and use your non-racket arm to help the jump.

Strike the shuttle powerfully in a downwards direction, then recover the racket quickly for the next stroke. The shot can also be played jumping out to the forehand and backhand sides.

*Badminton World Federation, BWF Badminton Coach Education Level 2 Coaches' Manual, Module 5 (2013), p 72 (Module 5, section 16). teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-stik-smash-use`

### 116. Clears that lack force

If a forehand clear lacks force, check three parts of the stroke: the hitting position, the racket head speed, and the racket face angle at impact. The fault table lists slow racket head speed and a wrong racket face angle as causes of a clear that lacks force.

Adjust your hitting position and your throwing action, increase the racket head speed, and use a flat racket face at impact.

*Jake Downey, Excelling at Badminton (Beyond the Basics series) (1993), p 68 (clear fault table). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-clear-short`

### 117. Turn the forearm out on the backswing and in on the forward swing

On the backswing of an overhead or rearcourt stroke, turn the upper and lower arm outwards so the forearm supinates, and bring the elbow up and forwards at the same time. On the forward swing, turn the upper and lower arm inwards so the forearm pronates. In the reverse slice, this brings the racket head across the shuttle. The manual shows this same pattern in several rearcourt strokes. The manual describes the movement and does not measure how much rotation a player needs.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 2 (first published 2013) (2013), pp. 70-74. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-forearm-turn-backswing-forward-swing`

### 118. Forehand slice from the backhand side of the rearcourt

Turn the forearm outwards as you bring the racket back for a forehand slice from the backhand side of the rearcourt. Throw the racket head towards the shuttle with a relaxed reach, then slice along its side at a fast racket head speed. The manual says this slice is usually most effective with a scissor kick or kick-through. The manual suggests moving forwards after this attacking shot. The shot is used to force the opponent to take the shuttle low and late.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 2 (first published 2013) (2013), p. 74. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-forehand-slice-from-backhand-rearcourt`

### 119. Slice and reverse slice: what changes at the hit

For a slice, throw the racket head towards the shuttle with a relaxed reach, then slice along its outside at a fast racket head speed. For a reverse slice, bring the racket head across the shuttle from out to in, so the forearm turns inwards through the hit. Both shots start with the upper and lower arm rotated outwards on the backswing. The manual notes that some players adjust the grip slightly, but opponents may spot the change. The manual gives these as coaching descriptions, not as measured speeds or angles.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 2 (first published 2013) (2013), pp. 70-74. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-slice-versus-reverse-slice`

### 120. Backhand clear: contact and stopping the hand

Meet the backhand clear at the side of your body or slightly behind you, with your hand below the shuttle. Punch the shuttle, hitting hard, and stop the hand immediately on impact while the racket head carries on. Keep the elbow bent through the backswing, let the backswing flow straight into the forward swing, then straighten the arm in a relaxed reach. The manual says backhand clears give the striking player time to turn and rebalance. The guidance is from the manual and is not a measured result.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1 (second edition, 2017) (2017), p. 125. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-backhand-clear-contact`

### 121. Backhand pulled dropshot: grip, elbow and contact

Use a corner grip for the backhand pulled dropshot, and turn towards a panhandle grip when the shuttle is deeper. Approach with the elbow down and the racket head up. Start to raise the elbow and drop the racket head, and let the backswing flow straight into the forward swing. Reduce the arm rotation just before striking, push through the shuttle, and keep the hand below it at impact. The manual describes this as a defensive shot used when the shuttle is behind you in the backhand corner.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1 (second edition, 2017) (2017), pp. 127-128. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-backhand-pulled-dropshot`

### 122. Build force with a backswing and a big-to-small sequence

To hit with real force, start the stroke with a backswing, because stretching the muscles on the way back lets them recoil and add power to the forward swing. Let the movement run in a sequence, so the big muscles start the action and the smaller muscles finish it. The manual says the final force is greatest when the sequence runs this way. Hitting the shuttle is the result of muscle forces that produce a series of coordinated joint movements. The points are general principles from the manual, not measured results.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1 (second edition, 2017) (2017), pp. 74-75. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-backswing-and-force-sequence`

### 123. Forehand dropshot: reach, slow the arm, push through

Set up the forehand dropshot with a basic grip, the racket up in the overhead ready position, and a sideways stance. Reach to strike the shuttle above and slightly in front of the striking shoulder. Just before contact, stop the rotation of the arm and push through the shuttle. The manual gives the dropshot three jobs: to make space in the rearcourt, to make the opponent off-balance, and to encourage a lift. Longer drops tend to land just beyond the low service line.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1 (second edition, 2017) (2017), pp. 121-122. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-forehand-dropshot-technique`

### 124. Forehand pulled dropshot from the forehand corner

Use a pulled forehand dropshot when the shuttle is behind you in the forehand corner and you need to relieve pressure. Carry the racket head above the hand, then turn the racket in your hand towards a thumb grip. Aim to get the racket hand underneath the shuttle, reduce the arm rotation just before striking, and push through. The contact is slightly behind the body. The manual says the shot makes it harder for the opponent to play tight to the net and limits the angle of their return.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1 (second edition, 2017) (2017), p. 123. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-forehand-pulled-dropshot`

### 125. Overarm throwing as the base of the overhead stroke

Practise an overarm throw with a partner before you attempt an overhead racket stroke. Start with the throw seated or kneeling, then move to standing side-on with your feet apart. When that feels smooth, stand with your feet together, step back onto the rear leg, and use that drive to throw. Overarm throwing is the basis of the forehand overhead hit, so it teaches the body to generate force when throwing. The manual also suggests a throwing game in which a player who does not rotate in the air as they throw overhead loses the point. The advice is manual guidance, not a measured result.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1 (second edition, 2017) (2017), p. 76. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-overarm-throw-progression`

### 126. Smash, clear and drop: what stays the same and what changes

Use the same overhead set-up for the forehand clear, smash and dropshot: a relaxed ready position, a sideways stance, and the elbow moving up and forwards on the backswing. The clear reaches to strike the shuttle powerfully. The smash uses a V-grip and throws the racket head powerfully through the shuttle. The dropshot uses a basic grip and stops the arm rotation just before contact, then pushes through.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1 (second edition, 2017) (2017), pp. 117-122. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-overhead-compare-smash-clear-drop`

### 127. Practice progression for the pulled dropshot

Start the pulled dropshot by copying the coach's shadow strokes, then repeat them alone. Next, shadow the stroke with eyes closed so you feel the movement. Stand sideways to a net or wall, and use it to keep the racket head above the hand on the forward pull. Then stand with the shuttle slightly behind and to your side, step towards it, and strike it. Finish with a racket feed over the net, turning and stepping into each stroke. The manual presents this order as a teaching sequence, not as a test of skill.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1 (second edition, 2017) (2017), p. 124. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-pulled-dropshot-practice-progression`

### 128. Lift the elbow in the backhand clear backswing

On the backhand clear, start with the elbow bent to the side of the body and the racket shaft pointing roughly upward. In the backswing, bring the elbow forward and up while you pronate the forearm strongly, so the racket head drops away from the contact point.

Hit with the elbow held still and a fast supination of the forearm and upper arm, meeting the shuttle beside or slightly behind the body. The sheet gives these phases but no measured data, so treat them as a model of the order rather than proof of their effect.

*Th. Richard et al., Badminton: Schlagtechnik: Clear Rückhand (2016), p 1-2 (Ausgangsposition; Ausholphase; Schlagphase). teaching material. Licence: all rights reserved. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1681899085/mobilesport-badminton--schlagtechnik-clear-rueckhand.pdf*

`swiss-backhand-clear-elbow-lift`

### 129. Disguise a cross-court cut drop as a straight shot

For a cross-court cut drop from the forehand side, open the hip and shoulder wide and pull the elbow back, as if you were about to play a straight shot. Then push the racket forward with a short, explosive movement, with the frame aimed at the shuttle, and lower the racket towards your body at the end.

Use almost no forearm pronation, and meet the shuttle on its right side, where possible above the head or shoulder and in the body's centre line. The sheet describes the shot as a diagonal drop to the front left of the opponent's court. The sheet gives no measured data on how often the disguise works.

*Th. Richard et al., Badminton: Technique de frappe: Amorti coupé croisé en coup droit depuis le côté coup droit (2016), p 1-2 (phase d'élan; phase de frappe; phase finale). teaching material. Licence: all rights reserved. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1681899048/mobilesport-badminton--technique-de-frappe-amorti-coupe-croise-en-coup-droit-depuis-le-cte-coup-droit.pdf*

`swiss-cut-drop-forehand-cross`

### 130. Play the straight cut drop with the forehand from the back court

For a straight cut drop from the back court on the forehand side, lift the elbow forward and turn the arm and forearm outward early in the swing. Then turn the forearm hard into the shuttle, meeting it on its left side in the centre line of your body, above the head or shoulder.

Finish by letting the racket head come down and bringing the elbow close to the body. The sheet describes the drop as a straight shot to the front right of the opponent's court, and says it can also be played with a rush-style grip or a scissor jump. The sheet gives no measured data on how deep or how deceptive the drop is.

*Th. Richard et al., Badminton: Technique de frappe: Amorti coupé droit en coup droit depuis le côté coup droit (2016), p 1-2 (trajectoire; phase de frappe; phase finale; remarque). teaching material. Licence: all rights reserved. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1681898733/mobilesport-badminton--technique-de-frappe-drive-cte-coup-droit.pdf*

`swiss-cut-drop-forehand-straight`

### 131. Return a forehand smash high and deep

When you must return a forehand smash, lift the shuttle high and deep to the back of the opponent's court with an active forward swing. Bring the racket and elbow in front of you early, with the shaft pointing down and the racket head close to the expected contact point.

Accelerate the racket to a contact point in front of the body and to the side, with strong forearm pronation and the elbow raised, and keep the racket moving in the direction of the shot. In singles the sheet says the shot makes the opponent back up while moving forward after the smash. In doubles it makes them move to the back court on a diagonal. The sheet gives no measured data on how often the defence succeeds.

*Th. Richard et al., Badminton: Technique de frappe: Défense longue côté coup droit (2016), p 1-2 (quand le coup est-il utilisé; position de départ; phase de frappe). teaching material. Licence: all rights reserved. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1681898911/mobilesport-badminton--technique-de-frappe-defense-longue-cte-coup-droit.pdf*

`swiss-defence-long-forehand`

### 132. Block a forehand smash short so it crosses just over the net

To return a smash on your forehand side with a short block, send the shuttle straight and just over the net, so it lands at the front of the opponent's court. Bring the racket and elbow in front of your body quickly, with the racket head close to where you expect to meet the shuttle.

In the strike, move the racket head straight to the contact point beside the body, with the elbow and shoulder pointing toward the net, and keep the finish very short. The sheet describes these steps but gives no measured data on how well they stop a smash, so it is a technique guide.

*Th. Richard et al., Badminton: Technique de frappe: Défense courte droite côté coup droit (2016), p 1-2 (quand le coup est-il utilisé; phase de frappe; phase finale). teaching material. Licence: all rights reserved. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1681898894/mobilesport-badminton--technique-de-frappe-defense-courte-droite-cte-coup-droit.pdf*

`swiss-defence-short-forehand`

### 133. Forehand drive: quick ready position and firm grip at contact

On the forehand drive, bring the racket up quickly to a ready position in front of the body, with the racket head above or beside the hand and the elbow slightly bent. Start the swing by turning the forearm outward, then turn it hard into the shuttle, extend the elbow slightly and squeeze the handle at contact.

Finish with a short follow-through, then bring the racket back quickly to the ready position at net height. The sheet gives these steps for a flat drive from the middle of the court. The sheet reports no measured data on speed or accuracy, so the points are technique guidance only.

*Th. Richard et al., Badminton: Technique de frappe: Drive côté coup droit (2016), p 1 (position de départ; phase d'élan; phase de frappe; phase finale). teaching material. Licence: all rights reserved. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1681898733/mobilesport-badminton--technique-de-frappe-drive-cte-coup-droit.pdf*

`swiss-drive-forehand`

### 134. Forehand net drop with almost no backswing

For a forehand net drop, hold the racket head close to where you expect to hit the shuttle, with the elbow slightly bent. Use almost no backswing. Plant the heel in a lunge and hit the shuttle just under the net tape, as high in front of your body as you can, then bring the racket back quickly to the ready position.

The sheet says the shot is used to pull the opponent forward to the net, or to force a high lift or a high net reply. The sheet describes the technique only, with no measured data on success, so it does not prove that the drop wins points at the net.

*Th. Richard et al., Badminton: Technique de frappe: Amorti au filet droit côté coup droit (2016), p 1-2 (position de départ; phase de frappe; phase finale). teaching material. Licence: all rights reserved. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1681898563/mobilesport-badminton--technique-de-frappe-amorti-au-filet-droit-cte-coup-droit.pdf*

`swiss-net-drop-forehand`

### 135. Use a scissor jump for a high forehand on the backhand side

When a high forehand shot drops behind you on the backhand side, use a scissor jump and meet the shuttle in the centre line of your body. Move the racket-side part of your body back before you strike, and take off from the racket-side leg.

In the air the body turns slightly, so the racket-side leg lands in front. The back foot turns about 45 degrees outward and touches the ground a little before the front foot, which helps you return quickly towards the centre of play. The sheet gives these points without measured data on balance or timing.

*Th. Richard et al., Badminton: Technique de déplacement: Saut ciseaux (2016), p 1 (caractéristiques; où et quand). teaching material. Licence: all rights reserved. https://mobilesport.ch/assets/lbwp-cdn/mobilesport/files/1681898165/mobilesport-badminton--technique-de-deplacement-saut-ciseaux.pdf*

`swiss-scissor-jump-backhand-side`

### 136. Use the stick smash to hit steeply down

Use the forehand stick smash when you are at the back or middle of the court and the shuttle comes over too flat. Lift and push the elbow forward explosively, turn the forearm hard into the shuttle, and do not fully straighten the elbow. Aim it steeply downward toward the middle or front of the opponent's court.

After the hit, lock the elbow and shoulder and let the forearm keep turning until the racket face comes back. The sheet notes that the stick smash is often played with a jump. The sheet describes the movement but reports no measured effect on speed, accuracy or success rate.

*Th. Richard et al., Badminton: Technique de frappe: Stick-smash coup droit (2016), p 1-2 (quand le coup est-il utilisé; phase finale). teaching material. Licence: all rights reserved. https://assets01.sdd1.ch/assets/lbwp-cdn/mobilesport/files/1682014380/mobilesport-badminton--technique-de-frappe-stick-smash-coup-droit.pdf*

`swiss-stick-smash-steep-down`

### 137. Teaching order for the overhead smash

Teach the overhead smash from simple to hard. Start with hits above the head and behind you, then hits above the head and in front of you, then hits that follow through to the end. Add coordinated leg movement next, and only after that practise the smash with a jump.

Begin without the airborne phase so the movement is easier to learn. Once the hit runs without problems, add the airborne phase.

*Alfonso Moral Abásolo, José Antonio Rodríguez García, Análisis sistemático del remate en el bádminton, descomposición de la tarea motriz y progresión de ejercicios para su enseñanza (2009), section 5 and section 7. expert opinion. Licence: all rights reserved. https://efdeportes.com/efd129/analisis-sistematico-del-remate-en-el-badminton.htm*

`moral-2009-smash-progression`

### 138. Teach overhead strokes straight before cross-court

When you first teach overhead strokes to children, hit them straight down the line before you introduce cross-court shots. The German Level 2 playbook takes this order, because stroke and movement techniques for the back-hand corner do not yet play a role at that stage. Cross-court overhead shots come later.

The playbook is a children's coaching course, not a study, and it gives no test results for this order.

*Badminton NRW, Level 2 Playbook (Starting Badminton) (not stated), p 2. teaching material. Licence: not stated. https://www.badminton.nrw/fileadmin/Grafiken/Sonstige/Starting_Badminton/Level_2/Level_2_Playbook.pdf*

`de-nrw-l2-overhead-straight-before-cross`

### 139. Split each back-court swing into four phases

Split each back-court swing into four phases. Zero is the racket's position at the start of the stroke. One is the racket moving away from the shuttle, and two is the racket moving back towards the shuttle to hit it. Three is the follow-through after the hit. The Level 2 playbook uses these four labels when it introduces back-court strokes.

The playbook is a children's coaching course. The playbook describes the phases in words with linked videos and gives no test results.

*Badminton NRW, Level 2 Playbook (Starting Badminton) (not stated), p 6. teaching material. Licence: not stated. https://www.badminton.nrw/fileadmin/Grafiken/Sonstige/Starting_Badminton/Level_2/Level_2_Playbook.pdf*

`de-nrw-l2-swing-phases-zero-one-two-three`

### 140. Demonstrate the whole stroke, then fix one part

When teaching a stroke to children, first demonstrate the whole movement and let them copy all of it. When a stumbling block shows up, break the movement into parts and work on that part. Picture comparisons also help, such as 'like a roof' or 'like an archer'.

The playbook presents this as its approach for children's technique learning. The playbook gives no test results comparing this approach with other methods.

*Badminton NRW, Level 2 Playbook (Starting Badminton) (not stated), p 5. teaching material. Licence: not stated. https://www.badminton.nrw/fileadmin/Grafiken/Sonstige/Starting_Badminton/Level_2/Level_2_Playbook.pdf*

`de-nrw-l2-whole-movement-then-break-down`

### 141. Overhead return: hit above the head, in front, downward

When a long serve comes to you, attack by hitting the shuttle above your head and in front of you, not behind you. Turn side-on early with the racket drawn behind you, because side-on positioning is what lets the power come through the shoulder, arm, forearm and hand. Your racket leg goes behind before the hit and swings forward during it. Tilt the racket face downward through the contact so the shuttle travels downward.

The source is a French school PE booklet with drill criteria. In its drill, a return that passes under a higher extra net counts as a downward attack. The booklet gives criteria, not measured results.

*Fédération Française de Badminton (FFBaD), Badminton en EPS, Livret Collège (Retour service long, pp. 30 and 31) (not stated), pp 30 and 31. teaching material. Licence: not stated. https://frontwebservice.ffbad.org/api/documents/visit/3335*

`fr-ffbad-long-serve-return-downward-attack`

### 142. Move back side-on with the racket leg behind

When you move back towards the back of the court, turn your side to the net first. Step back with sliding steps, and let the racket leg pass behind you so your shoulders turn. The racket leg is the leg on the same side as the hand that holds the racket. When you move forward, the racket leg faces the net and you finish with a lunge on that leg.

The source is a French school PE booklet, not a measured study. The booklet presents side-on movement as a habit to build for every stroke.

*Fédération Française de Badminton (FFBaD), Badminton en EPS, Livret Collège (La mise de profil systématique, pp. 7 and 8) (not stated), pp 7 and 8. teaching material. Licence: not stated. https://frontwebservice.ffbad.org/api/documents/visit/3335*

`fr-ffbad-side-on-racket-leg-backward-movement`

### 143. Teach the clear first by throwing the shuttle

Teach the clear first with throws, without a racket. Have each beginner throw the shuttle as far as possible, so they learn where it lands. Then have each beginner throw the shuttle overhead to a partner, to simulate the clear.

The federation's long-term development document lists these as beginner exercises. The document gives no test results for these exercises.

*Federação Portuguesa de Badminton, Metodologia de Aprendizagem a Longo Prazo (LTAD1) (not stated), p 11. teaching material. Licence: not stated. https://fpbadminton.pt/portal/wp-content/uploads/Metodologia-da-Aprendizagem.pdf*

`pt-ltad-throw-overhead-before-racket`

### 144. Hit the backhand clear with the shuttle in line

On the backhand clear, hit the shuttle when it is in line with your body, not behind it. Have a partner send some shuttles into your backhand area. Let each one drop without hitting it, and watch where it lands relative to your body. Adjust your position and try again until the landing spot is the same each time.

One coach says most errors come from hitting the shuttle from behind the body, which he calls the hardest position to master. The observation comes from coaching, not from a study, so use the drill to check your own contact point.

*Paul Stewart, 7 Common Causes of a Poor Badminton Backhand Clear and How To Correct Them (2010), section "4) Position of the shuttle", tip 4. expert opinion. Licence: all rights reserved. https://badminton-coach.co.uk/524/7-common-causes-of-a-poor-badminton-backhand-clear-and-how-to-correct-them/*

`stewart-2010-backhand-clear-contact-line`

### 145. Keep the backhand clear a short bounce-back hit

On the backhand clear, play a short bounce-back hit rather than swinging the whole arm through the shuttle. Keep the elbow aimed at the shuttle as the pivot, and do not extend the arm fully. Let the racket move on only as part of your recovery.

One coach likens the power to flicking a towel, where the pull-back creates the power. Throwing the whole arm gives no power or direction, so the clear stays weak. One coach's view of the stroke is not a measured study.

*Paul Stewart, 7 Common Causes of a Poor Badminton Backhand Clear and How To Correct Them (2010), section "5) Hitting action", tip 5. expert opinion. Licence: all rights reserved. https://badminton-coach.co.uk/524/7-common-causes-of-a-poor-badminton-backhand-clear-and-how-to-correct-them/*

`stewart-2010-backhand-clear-follow-through`

### 146. Get back to base after every stroke

After any stroke, move back to your base straight away rather than admiring the shot. Use a short count: hit, then count two and three, and be on your base by the time you say three. Keep your eyes on the shuttle while you move.

Use this habit with every shot. The point is coaching opinion, not a measured result.

*Paul Stewart, 7 Common Causes of a Poor Badminton Backhand Clear and How To Correct Them (2010), section "6) Recovery", tip 6. expert opinion. Licence: all rights reserved. https://badminton-coach.co.uk/524/7-common-causes-of-a-poor-badminton-backhand-clear-and-how-to-correct-them/*

`stewart-2010-backhand-clear-recover`

### 147. Check your feet get you behind the smash

Before you work on smash power, check that your feet get you behind the shuttle. From the front service line, have a feeder lift a shuttle towards the back line. Hold your racket and race the shuttle to the spot, but do not strike it. Let it land, then note where it lands relative to your body.

If the shuttle does not land in front of you, you have found a footwork gap to work on. One coach's ideal is that the shuttle lands slightly ahead of the non-racket leg and in line with the racket shoulder. Hitting it from there lets you move your bodyweight forward, which adds power. Move faster than you normally would, then repeat until the landing spot is right. The drill needs a feeder, and it is one coach's test, not a measured study.

*Paul Stewart, Three Simple Tips To Increase The Power Of Your Badminton Smash (2010), section "Let’s Begin With Your Feet!", exercise 1. expert opinion. Licence: all rights reserved. https://badminton-coach.co.uk/484/three-simple-tips-to-increase-the-power-of-your-badminton-smash/*

`stewart-2010-smash-feet-behind-shuttle`

### 148. Squeeze the grip only at contact on the smash

For power on the smash, keep the grip light through the swing and squeeze a little tighter only in the instant before the racket meets the shuttle. Keep the grip secure enough that the racket cannot slip, but not so hard that your knuckles turn white. Practise a few overhead shots this way on court. One coach expects the looser grip to add pace, but this is his own court observation, not a controlled test.

Tight muscles in the arm and hand cannot accelerate the racket as freely. One coach has seen many club and league players who hit with too much tension, and he says a looser grip lets the racket speed up without the tension acting as a brake.

*Paul Stewart, Three Simple Tips To Increase The Power Of Your Badminton Smash (2010), section "Grip", exercise 2. expert opinion. Licence: all rights reserved. https://badminton-coach.co.uk/484/three-simple-tips-to-increase-the-power-of-your-badminton-smash/*

`stewart-2010-smash-grip-squeeze`

### 149. Backhand clear that falls short

If a backhand clear does not reach the rearcourt, use a strong tap action and do not follow through. Let the racket head rebound on impact, then recover it in front of you. Fully cock the hand in the preparation, and alter your hitting position and increase racket head speed. Downey lists these as the corrections for a clear that lacks power. If the shuttle goes the wrong way, adjust the racket face angle.

*Jake Downey, Excelling at Badminton (1993), p. 73 (PDF page 71). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-backhand-clear-power-faults`

### 150. Backhand smash: whip, stop the arm, check the face

On the backhand smash, use a whip action and stop the arm movement at impact, with no follow through of the arm. Hold the hit position for a moment, then recover the racket in front of you. If the shuttle goes into the net, check your hitting position and racket face angle, and stop the arm at impact. If the smash loses power, check for an arm that follows through, too little racket head speed, or too much slice.

*Jake Downey, Excelling at Badminton (1993), p. 75 (PDF page 73). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-backhand-smash-faults`

### 151. Cock the hand before each hit

Before each hit, cock your hand so the racket head goes back and the end of the handle points at the shuttle. Downey prefers the phrase cock the hand to cock the wrist, because he says it is more accurate. Get the racket ready before the shuttle arrives, since the hand has to be set before you hit. Downey then describes three basic hitting techniques that control the racket head: tap, push and whip.

*Jake Downey, Excelling at Badminton (1993), p. 44 (PDF page 42). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-cock-the-hand`

### 152. Flat face for a full-length clear

For a full-length clear, meet the shuttle with a flat racket face, so the force goes straight through its centre. A glancing face makes the shuttle rotate and reduces the force, so a sliced clear can fall short of the rearcourt. Downey calls the fix a simple racket face adjustment. Rally with a partner using flat and glancing hits, and notice that a flat hit feels and sounds more solid.

*Jake Downey, Excelling at Badminton (1993), pp. 45-49 (PDF pages 43-47). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-flat-face-clear-distance`

### 153. Practise the kill with three-shot rallies

Practise the kill from the forecourt with three-shot rallies. Rally two shots at speed with your feeder, then kill the third shot to the floor and recover. Use a strong tap, and let the racket rebound on impact before you recover. Downey says it is important to see the shuttle hit the floor, because it helps you build an adventurous attitude and confidence. At first you will make many errors, so keep going for the kill.

*Jake Downey, Excelling at Badminton (1993), pp. 98-100 (PDF pages 96-98). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-kill-three-shot-practice`

### 154. Choose tap, push or whip for the hand action

Choose the hand action before you hit. A tap action makes the shuttle travel quickly, and a push action makes it travel slowly through the air. Save the whip, where the hand uncocks fully, for strong hits such as the clear, the smash or the lob. Downey names a common fault as uncocking completely on a push or a tap, which costs control and accuracy.

*Jake Downey, Excelling at Badminton (1993), pp. 45-48 (PDF pages 43-46). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-tap-push-whip-choice`

### 155. Tumbler: a glancing push at the net

Play the tumbler from the forecourt, with the shuttle in front of you at arm's reach. Cock your hand, then use an upward push with a glancing racket face, so the shuttle rotates. Keep the racket moving along the line of the shuttle for a moment before you recover it in front of you. Downey describes the tumbler as a building shot that makes it hard for the opponent to make a controlled reply from close to the net. Practise it with a feeder who throws the shuttle underarm over the net, on both forehand and backhand.

*Jake Downey, Excelling at Badminton (1993), pp. 102-104 (PDF pages 100-102). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-tumbler-net-reply`

### 156. Free arm points at the shuttle; eyes stay on contact

Point your non-racket arm at the falling shuttle, and watch it all the way down as you reach up to hit. Keep your eyes on the point of impact for a moment after the stroke. The free arm also helps you balance while you hit. Hashman and Jones describe the free arm as a sighter for the falling shuttle. The book gives this as coaching advice, not as a measured result.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), pp. 16-28 (PDF pages 22-34). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-free-arm-and-eyes`

### 157. Backswing fear: throwing games and shadow exercises

Use throwing games and shadow exercises to help beginners with the backswing. Many beginners are afraid to miss the shuttle, and the manual links that fear to difficulty with the backswing. Shuttle Time, the BWF schools programme, uses throwing games and shadow exercises to help players gain confidence. The manual gives no measured result for this method, so treat it as the programme's teaching approach.

*Badminton World Federation, Shuttle Time Schools Badminton Teachers Manual (not stated), p. 69 (PDF page 73). teaching material. Licence: all rights reserved. https://badminton.gr/wp-content/uploads/2025/11/Shuttle-Time-Manual.pdf*

`shuttle-time-backswing-fear-beginners`

### 158. Forehand smash: jump, rotate, brush your hair

For a forehand smash, step back to load the rear leg and turn into a sideways stance. Jump and start rotating in the air, bringing the elbow up and forward while you turn the forearm up, as if you were brushing your hair. Continue the rotation, throw the racket head powerfully, and reach up to hit the shuttle in front of your striking shoulder. Keep the racket in front of your body after the hit. The teaching hint is to get behind the shuttle, so you can hit it from in front of your body.

*Badminton World Federation, Shuttle Time Schools Badminton Teachers Manual (not stated), pp. 75-76 (PDF pages 79-80). teaching material. Licence: all rights reserved. https://badminton.gr/wp-content/uploads/2025/11/Shuttle-Time-Manual.pdf*

`shuttle-time-forehand-smash-jump`

### 159. Scissor jump to reach a rear-court shuttle

To reach a rear-court shuttle, step back with the racket leg into a side-on position, with your weight on that leg. Jump from the racket foot and turn in the air, then land on the non-racket foot behind the point where you started. Then take one step with the racket foot and one chasse or running step with the other foot, with no pause between. The scissor jump lets you meet the shuttle as high as possible and recover quickly into a ready position.

*Badminton World Federation, Shuttle Time Schools Badminton Teachers Manual (not stated), p. 70 (PDF page 74). teaching material. Licence: all rights reserved. https://badminton.gr/wp-content/uploads/2025/11/Shuttle-Time-Manual.pdf*

`shuttle-time-scissor-jump`

## Measured swing studies (group B)

### 160. Arm strength and flexibility linked to smash accuracy

In 28 sub-elite players aged 18 to 24, a push-up test of hand and arm strength correlated with smash accuracy (r = 0.69). Shoulder flexibility (r = 0.58) and wrist flexibility (r = 0.41) also correlated with accuracy, to a lesser degree.

The design shows association only, so the study cannot tell whether building strength or flexibility would raise smash accuracy. The authors say longitudinal and intervention studies are still needed. The sample was small and came from one region, so these figures should not be used as training targets.

*Shantanu Kshirsagar, Smita C Patil, Alexander Muacevic, John R Adler, Correlation Between Shoulder and Wrist Muscle Flexibility, Hand Muscle Strength, and Smash Accuracy in Sub-elite Badminton Players (2026), sections Participants, Results and Limitations. measured study. Licence: CC BY 4.0. https://doi.org/10.7759/cureus.115083*

`kshirsagar-2026-smash-accuracy-strength`

### 161. Impact point on the racket face and smash speed

Where the shuttle meets the racket face changes how fast it leaves and where it goes. In 2386 smashes by 65 international players, the side-to-side and up-down impact positions together explained 26.2 percent of the variation in shuttle speed. Side-to-side impact position was also linearly related to the sideways direction of the shuttle.

The impact positions were measured with motion capture, and the authors predict that a hit within one standard deviation of the average impact point can cost up to 5.3 percent of a player's maximal shuttle speed. The 5.3 percent figure is a prediction from elite players, not a test of coaching a club player to hit a particular spot on the racket.

*S.A. McErlain-Naylor, H. Towler, I.A. Afzal, P.J. Felton, M.J. Hiley, M.A. King, Effect of racket-shuttlecock impact location on shot outcome for badminton smashes by elite players (2020), sections Abstract and Results. measured study. Licence: not stated (accepted manuscript copy; no licence line in the text read). https://doi.org/10.1080/02640414.2020.1792132*

`mcerlain-naylor-2020-smash-impact-location`

### 162. Racket weight and muscle use in the jump smash

Experience changed how players coped with a heavier racket during the jump smash. In a study of nine male advanced players with more than 7 years of training, the advanced players changed their postural muscle activity when racket weight was increased. Nine male beginners with less than a year of training instead changed the activity of their upper-limb muscles.

The authors conclude that experience did not change how many muscle patterns were used, but it changed the timing of those patterns. With nine players per group, the study describes muscle patterns during the jump smash. The study does not measure whether those changes improved the shot.

*Zhengye Pan, Lushuai Liu, X. Li, Y. Ma, A Study of Racket Weight Adaptation in Advanced and Beginner Badminton Players (2024), sections Abstract and Conclusions. measured study. Licence: CC BY 4.0. https://doi.org/10.1155/2024/8908294*

`pan-2024-racket-weight-smash`

### 163. Wrist share of racket-head speed in the smash

In the smash, the wrist made the largest single share of racket-head speed at impact. In an analysis of 13 male international players recorded at the 2000 Thomas/Uber Cup, the wrist accounted for 26.5 percent of that speed.

Racket speed at impact did not correlate significantly with shuttle speed after impact in this group. The figures come from 3D video analysis of the joints, so they describe how the joints shared racket speed. The figures do not show which movement a club player should practise.

*Azmin Sham Rambely, Noor Azuan Abu Osman, Juliana Usman, Wan Abu Bakar Wan Abas, The Contribution of Upper Limb Joints in the Development of Racket Velocity in the Badminton Smash (2005), section Abstract. measured study. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/789/725*

`rambely-2005-smash-wrist-share`

### 164. Consistent contact spot on a jump smash

On a jump smash, aim to meet the shuttle at the same spot on the stringbed every time. Once racket head speed is high, consistent contact is the priority. In the same study, slow smashes had the shuttle struck further from the centre of the racket face, by 13.41 mm on average, a difference that was statistically significant.

The comparison was made within 19 elite male players, so it does not show what a club player should change. The authors note that part of the difference could be due to muscular fatigue, and no specific fatigue test was carried out.

*Yuvaraj Ramasamy, Yeap Ming Wei, Harley Towler, Mark King, Intra-Individual Variation in the Jump Smash for Elite Malaysian Male Badminton Players (2025), section 3 Results and section 4 Discussion. measured study. Licence: CC BY (version not stated in the article). https://doi.org/10.3390/app15020844*

`ramasamy-2025-smash-impact-consistency`

### 165. Balanced landing after a jump high clear

After a jump high clear, aim to land balanced, with your centre of mass close to your centre of pressure. In plain terms, that means your weight sits over your feet. In a Korean study of ten expert and ten novice female middle-school players, the experts' centre of mass sat closer to their centre of pressure front to back at landing. The experts also moved their body up and down more during the stroke, while the novices moved their body sideways more. The measured differences come from two small groups, so they show a pattern rather than proof that landing this way improves the next shot.

*KiHoon Han, JoonSung Park, WooMoon Kwon, JaeWoong Kim, Comparative analysis of high-clear motion of female middle school student using COM and COP parameter (2020), section Abstract and 3.1; Table 1. measured study. Licence: not stated. https://doi.org/10.12925/jkocs.2020.37.4.786*

`han-2020-high-clear-landing`

### 166. Bigger shoulder turn for the overhead backhand clear

For an overhead backhand clear, turn the shoulders further in the backswing than you would for an underhand or sideways backhand clear. In a Korean study of seven elite university men, the overhead backhand clear had the largest shoulder and pelvis turn in the backswing. The authors conclude that this stroke needs the bigger shoulder turn, followed by the forearm speeding up to a fast, short hit. The study compared stroke types within the same players, not player levels, and the sample was seven players, so treat the advice as a starting point rather than proof.

*Ho-Mook Kim, Sang-Yeon Woo, Kinematic and Electromyographic Analysis of Backhand Clear Motion according to the Type of Hitting in Badminton (2014), section Abstract and III Results; section V Conclusion; Table 1. measured study. Licence: not stated. https://doi.org/10.5103/KJSB.2014.24.1.011*

`kim-woo-2014-backhand-clear-shoulder-turn`

### 167. Running the backhand clear swing in order

In the backhand clear, aim for the swing to run in order: the upper arm first, then the forearm, then the wrist. In a Danish thesis, on average the skilled boys' forearms carried about 18.35 J of peak energy from the joint forces, against 6.49 J for the less skilled boys. The less skilled boys often did not follow this order in the backhand clear. The energy values come from a computer model driven by motion capture data, and the thesis says more research is needed before concluding that this pattern causes better clears.

*Kasper Sorensen, A Biomechanical Analysis of Clear Strokes in Badminton Executed by Youth Players of Different Skill Levels (2010), section 3.2.2 and Table 8; section 2.3. measured study. Licence: not stated. https://projekter.aau.dk/projekter/files/42678547/ArticleDone.pdf*

`sorensen-2010-backhand-clear-energy-flow`

### 168. Upper arm and forearm speed in the backhand clear

In the backhand clear, aim to turn the upper arm outward, turn the forearm, and bend the wrist back quickly in the moments before contact. In a Danish thesis, 10 skilled boys aged 13 to 14 reached significantly higher peak speeds for these three movements than 10 less skilled boys of the same age. The skilled boys' upper arm rotated outward, their forearm turned and their wrist extended faster during the backhand clear. Their forehand clears showed no significant difference from the less skilled boys, so the gap was on the backhand side. The motion capture study measured speed only, not accuracy, so it shows a difference in technique rather than proof that copying the pattern will improve a clear.

*Kasper Sorensen, A Biomechanical Analysis of Clear Strokes in Badminton Executed by Youth Players of Different Skill Levels (2010), section 3.2 and Tables 5 and 6; section 2.1. measured study. Licence: not stated. https://projekter.aau.dk/projekter/files/42678547/ArticleDone.pdf*

`sorensen-2010-backhand-clear-upper-arm`

### 169. Upswing and contact height: forehand versus backhand smash

When you compare your forehand and backhand smashes, check the height of contact and the length of your upswing. In eight elite Taiwanese men, the forehand smash sent the shuttle off faster than the backhand smash (76.0 against 63.6 metres per second). Contact was higher, and the racket travelled further and faster in the upswing. The authors suggest the longer upswing helps explain the faster forehand shot, but this is their interpretation from eight players, not a tested cause. Use this pattern as a check on your own shape, not as a fixed target.

*Chien-Lu Tsai, Chan-Chang Yang, Mei-Shiu Lin, Kuei-Shu Huang, Shaw-Shiun Chang, The surface EMG activity of the upper limb muscles of badminton forehand and backhand smashes (2006), section Results and Discussion; Table 1 (kinematics). measured study. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/291*

`tsai-2006-smash-upswing`

### 170. Shoulder inward turn in forehand smash and clear

Do not rely on the wrist alone for a forehand smash or clear, because the upper arm turns very fast too. In a 3D study of seven elite women, the fastest upper-arm movement in both strokes was the shoulder turning inward, at about 3,500 degrees per second. In the drop shot it was far slower, at about 600 degrees per second.

For bending speeds in the clear and the smash, the study reports the wrist as fastest, then the elbow, then the shoulder. The authors suggest shoulder strength training matters for these players, but they did not test any training programme. The group was small and all elite, so the figures are not targets.

*Chien-Lu Tsai, Yin-Chang Hsueh, Kuang-Min Pan, Shaw-Shiun Chang, Biomechanical analysis of different badminton forehand overhead strokes of Taiwan elite female players (2008), section Abstract and Results; section Conclusion. measured study. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/1997*

`tsai-2008-overhead-shoulder-rotation`

### 171. Use less arm effort on a drop

On a drop, use less forearm and shoulder effort than you use for a smash or clear. In a study of seven male players from a Japanese university team that placed third at the national intercollegiate championship, muscle activity in the forearm and shoulder was lower on drops than on smashes or clears. The authors suggested that the lower effort helps place the shuttle accurately. Muscle signals show when a muscle works, not how hard the shot should feel, and the group was small.

*Noboru Kojima, Yujiro Masu, Kouji Kamimura, 日本トップレベルの大学バドミントン選手におけるオーバーヘッドストロークの筋活動 (Muscle activity of the overhead strokes in elite badminton players) (2014), p 33 (abstract); pp 34-35 (method); p 38 (discussion). measured study. Licence: not stated. https://doi.org/10.15002/00009698*

`kojima-2014-drop-less-arm-effort`

### 172. Start the smash rotation from the back leg

In the forward swing of a smash, start the rotation with the leg on the non-racket side, then pass it up through the hips to the upper trunk. Experienced university players showed this order in a lab test, with the lower trunk peaking before the upper trunk. The authors read the order as a kinetic chain running from the lower limbs to the trunk, not an arm action alone. The group was small (20 male students in total), so check the order on your own video before you rely on it.

*Mikiya Shimizu, Takashi Uemura, Keita Ogawara, Eiji Ito, Hiroshi Yamada, A study on the kinetic chain during the smash motion of experienced and inexperienced badminton players (バドミントン競技経験者と未経験者のスマッシュ動作中の運動連鎖に関する研究) (2021), p 7 (abstract, result 2); p 13 (discussion). measured study. Licence: not stated. https://www.u-tokai.ac.jp/uploads/2024/02/ttj_of_sms_33_p07-14.pdf*

`shimizu-2021-smash-leg-first-kinetic-chain`

### 173. Where to look before the singles serve

Before a singles serve, look at the court and the net as well as at the shuttle. In one study, 12 skilled and 12 less skilled singles players each hit 30 serves to a live opponent while an eye tracker recorded where they looked. The skilled players took longer to prepare before serving and spent more time fixating on the court and the net, while the less skilled players found the shuttle more informative. Quiet eye duration, a measure linked to better performance, did not differ between the two groups. The result is an association between gaze and skill, not proof that the gaze pattern makes serves better.

*Chia JS, Burns SF, Barrett LA, Chow JY, Increased Complexities in Visual Search Behavior in Skilled Players for a Self-Paced Aiming Task (2017), section 3 (Results). measured study. Licence: CC BY (version not stated). https://doi.org/10.3389/fpsyg.2017.00987*

`chia-2017-serve-gaze`

### 174. Listen for the smash as well as watch it

When receiving a smash, listen for the hit as well as watching the shuttle. In a lab test of 19 elite players, reactions to a recorded smash or drop sound were faster than reactions to the matching video alone, and fastest when sound and picture were played together. Average reaction times were 236.6 ms for sound, 287.7 ms for picture and 224.4 ms for both. Smashes were answered faster than drops, at 233.2 ms against 265.9 ms. The sound was delayed by 26 ms to match what happens on court. The test used recorded strokes and no training, so it shows what helps reaction time, not that sound training improves match play.

*Hülsdünker T, Riedel D, Käsbauer H, Ruhnow D, Mierau A, Auditory Information Accelerates the Visuomotor Reaction Speed of Elite Badminton Players in Multisensory Situations (2021), section 4 (Discussion). measured study. Licence: CC BY 4.0. https://doi.org/10.3389/fnhum.2021.779343*

`hulsdunker-2021-smash-sound-reaction`

### 175. Balance block for footwork and push-off

Add a 30-minute balance block before your usual badminton session, twice a week for eight weeks. Use single-leg, double-leg and tandem stances, lunges in several directions, and exercises on an unstable surface such as a BOSU or wobble board, progressing from the floor to the BOSU and then the wobble board. In a controlled trial of 20 competitive boys aged 13 to 15, the group that did the balance block improved its shuttle-run time, and its push-off time on three shots: front forehand, side forehand and rear around-the-head. The group that trained normally for two hours did not improve on these. Those are changes within each group, which is weaker evidence than a direct difference between the groups. The sample was small, 10 of the 30 recruited players dropped out, and the authors note that the coach feeding the shuttles added error, so check the result with your own squad before relying on it.

*Malwanage KT, Senadheera VV, Dassanayake TL, Effect of balance training on footwork performance in badminton: An interventional study (2022), section 2 (Study protocol and intervention), section 3 (Results) and Discussion. measured study. Licence: CC BY 4.0. https://doi.org/10.1371/journal.pone.0277775*

`malwanage-2022-balance-footwork`

## Net, serve, drive and defence (group B)

### 176. Backhand cross-court net shot: early, short contact

Play a backhand cross-court net shot from a relaxed, basic grip, with the arm extended. Pronate the forearm so the racket head sits slightly outside the line of the shuttle's flight, then rotate the arm outwards through the shuttle. Keep a slight angle between forearm and racket, and keep the contact with the shuttle short.

Take the shuttle early, while you are on balance, so your opponent has to change direction and take it late. Keep the follow-through minimal and anticipate the opponent's next reply. Do not play the backhand cross-court net shot off balance under pressure, because that can help your opponent use the space on the forehand side.

*Badminton World Federation, BWF Badminton Coach Education, Level 2 Coaches' Manual, Module 5: Performance Factor 1, Technical (Hitting Skills) (2013), pp. 60. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-backhand-cross-court-net-shot`

### 177. Backhand drive defence off the body

Defend a smash or drive on your backhand side by carrying the racket out in front of your body and moving into a split-step. Land the split-step with your knees slightly bent. Move the elbow up and forwards with the elbow bent, rotate the lower arm inwards, and create an angle between the racket and forearm.

On the forward swing, rotate the lower arm outwards and straighten the elbow. Let the racket momentum turn the forearm further as the arm relaxes, then recover the racket quickly for the next stroke. With less time, shorten the action, which may leave less of an angle between the racket and forearm.

*Badminton World Federation, BWF Badminton Coach Education, Level 2 Coaches' Manual, Module 5: Performance Factor 1, Technical (Hitting Skills) (2013), pp. 64-65. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-backhand-drive-defence`

### 178. Forehand cross-court block against a wide smash

When you return a wide smash with a forehand cross-court block, use a relaxed basic grip and carry the racket out in front of your body. Time your split-step to the opponent's stroke, then lunge out to the side and take the racket back by supinating the forearm and hyperextending the wrist.

As you swing forward, pronate the forearm, straighten the wrist, tighten your grip, and guide the shuttle in a cross-court direction. A cross-court block makes the smasher cover more distance to follow up a straight smash, so recover the racket quickly to anticipate possible returns.

*Badminton World Federation, BWF Badminton Coach Education, Level 2 Coaches' Manual, Module 5: Performance Factor 1, Technical (Hitting Skills) (2013), pp. 68. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-forehand-cross-court-block-smash`

### 179. Forehand spin net shot from in to out

Play a forehand spin net shot from in to out. Use a relaxed, basic grip, carry the racket in front of your body, extend the racket arm, supinate the forearm, and present the strings to the shuttle. Move the racket across the shuttle so that the racket creates a shallow arc.

Use the forehand spin net shot when you intercept the shuttle close to the net, after it has been played cross-court to you. The stroke aims to force an inaccurate net reply or a short defensive lift. Complete the shallow arc, and keep the racket high to look for a weak net return.

*Badminton World Federation, BWF Badminton Coach Education, Level 2 Coaches' Manual, Module 5: Performance Factor 1, Technical (Hitting Skills) (2013), pp. 61-62. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-forehand-spin-net-shot`

### 180. Backhand drive: flat, thumb grip in front

Play the backhand drive flat and hard through the shuttle. Keep a basic grip if the shuttle is at your side, and adjust to a thumb grip when you strike in front of your body. Move the elbow up, forwards and bent, and rotate the upper and lower arm inwards.

Straighten the elbow and rotate the lower arm outwards to hit hard through the shuttle. Recover the racket quickly with a rebound action, ready for the next shot. Backhand drives are used in neutral situations, and also when the shuttle is directly in front of your body. With less time, you cannot pronate the forearm as much, so the angle between the arm and racket is greater.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 112-113. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-backhand-drive`

### 181. Backhand low serve

For a backhand low serve, push the shuttle over the net rather than hitting it. Stand close to the T, usually with the racket foot forward. Hold the racket out in front of your body with a short, relaxed thumb grip, and place the shuttle on the strings. Take the racket back only a short distance with the face slightly open, then push through the shuttle.

Aim for the backhand low serve to pass close to the top of the net and land at the front of the diagonal service box. Bring the racket up straight after the serve so you are ready for the reply. A low serve gives your opponent less chance to attack.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), p. 88. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-backhand-low-serve`

### 182. Basic grip and changing your grip

Use a basic grip, also called the 'v' grip, for strokes where the shuttle is level with you on the forehand or backhand side. Form the 'v' with your thumb and first finger on the handle, and pay attention to where the bottom of the 'v' sits, because that position matters.

Change your grip to suit where the shuttle is. Grips need adjusting when the shuttle is in front of you, at your side or behind you, and on the forehand or backhand side. To practise, keep a shuttle in the air with a basic grip on the forehand and a thumb grip on the backhand, and reduce the number of hits until you change grip after every shot.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 80, 83. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-basic-grip-and-changes`

### 183. Backhand block off the body

Block a backhand off the body with a relaxed thumb grip. Move the elbow forwards, bend it, and open the racket face as the upper and lower arm rotate.

On the forward swing, extend the elbow and keep the racket face open to hit slightly underneath the shuttle. Push through the shuttle, then re-establish your basic grip and racket position in front of your body. The racket momentum turns the arm outwards as it relaxes, so recover quickly. To lift the shuttle, strike underneath it and hit harder. To drive it, hit flatter and harder. Backhand blocks are used mainly in doubles, and less often in singles.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 110-111. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-block-off-the-body`

### 184. Backhand flick serve: deceive, then flick

In doubles, start a backhand flick serve with a short, relaxed thumb grip. Place the racket out in front of your body and put the shuttle on the strings. Bend your wrist and rotate your forearm slightly, and take the racket back a short distance with the face open. Accelerate the racket head forwards and flick the shuttle out of your hand.

Use the backhand flick at the start of a rally when you are in a defensive or neutral position. Make the backhand flick look like your low serve to confuse your opponent, because the flick aims to push your opponent backwards and off balance. In singles, the flick can go to the back line, and it can use a longer grip and go deeper in the court.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 86-87. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-flick-serve`

### 185. Forehand drive: flat, grip by position

Play the forehand drive as a flat shot. Keep a basic grip when you strike at the side of your body, and use a panhandle grip when you strike in front of your body. In the backswing, use a raised but bent elbow, rotate the upper and lower arm outwards, and bend the wrist.

Straighten your elbow as you swing forward, and rotate the upper and lower arm inwards. Let the forearm keep rotating after impact, then recover the racket quickly in preparation for the next shot. A panhandle grip can be used to hit a drive when the shuttle is further in front of you. With less time, you cannot turn the forearm as much, so the angle between the arm and racket is greater.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 114-115. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-forehand-drive`

### 186. Forehand net shot: close to the tape, push through

For a forehand net shot, hold a basic grip with the racket out in front of your body. Present the strings to the shuttle with a relaxed reach, use the momentum of your whole body, and push through the shuttle. Aim to send it as close to the top of the net as possible.

The aim is to force your opponent to lift, which gives you an attacking chance. Bring the racket up quickly after the shot, ready to anticipate the opponent's next stroke.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 99-100. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-forehand-net-shot`

### 187. Keep the grip relaxed, let it tighten at contact

Keep your grip relaxed on the racket. A relaxed grip makes grip changes easier, and it can add power and deception while reducing fatigue.

Let the grip tighten naturally as you hit the shuttle. The tightening is more noticeable on powerful strokes such as drives than on soft shots such as net shots. Short grips suit quick movements or shots that need more control.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 78-79. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-grip-tightness`

### 188. Forehand high serve: learn the flick first

Hit a forehand high serve with a basic grip, holding the racket and shuttle high before you serve. Create a short backswing by cocking your wrist, then keep the wrist bent as you flick the shuttle. Learn the flick serve first, then build a longer swing that hits more underneath the shuttle.

Strike under the shuttle hard, in front of you and to the side of your body. High serves travel to the rear of the opponent's service box and drop vertically. Keep the serve towards the centre of the court, which limits the angles of return.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 94-95. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-high-serve`

### 189. Forehand low serve

For a forehand low serve, stand sideways in the service box with a basic grip, holding the racket and shuttle high. Create a short backswing by bending the wrist and supinating the forearm. Keep the wrist cocked, and push through the shuttle.

Check the current service height rule before you train the low serve, because older manuals describe a limit that has since changed. Aim for a low serve that lands near the front of the opponent's service box. In singles, serve slightly further into the court to stop the opponent from playing tight to the net.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 85, 92-93. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-low-serve`

### 190. Forehand net kill: short, downward, straight elbow

Hit a forehand net kill downwards from the forecourt. Start with a basic grip and the racket held out in front of your body, then adjust to a panhandle grip and bend the elbow. Reach forwards by straightening the elbow, rotate the upper and lower arm inwards, and hit powerfully downwards.

Close to the net the action is very short, so you may need to hit across the shuttle to avoid the net. Kill into the opponent's body as well as into space. A kill is used to try to win the rally or to force a weak return, so recover the racket quickly to anticipate a return.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 107-108. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-net-kill`

### 191. Forehand net lift: look like a net shot

When the shuttle has dropped just below tape height as you strike it, play a forehand net lift with a basic grip. Hold the racket out in front of your body with a relaxed reach, rotate the arm outwards, then straighten the wrist and hit through the shuttle.

Attacking lifts aim to get the shuttle behind your opponent, which can force a weaker return. For a cross-court lift, use a shorter action and hit the side of the shuttle. For a straight lift, use a longer action so you can get under the shuttle. Make your lifts look like net shots wherever possible, in preparation for the stroke.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 103-104. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-net-lift`

### 192. Thumb, corner and panhandle grips

Use a thumb grip for backhand strokes played in front of your body. Place your thumb on the back of the handle, with a slight gap between your hand and the handle. Net shots, net lifts, net kills, backhand serves and backhand drives struck in front of the body all use this grip.

Use a corner grip when the shuttle is level with you or slightly behind you and you play a backhand. The corner grip is used for backhand drives and blocks, backhand clears, backhand dropshots and backhand smashes. Use a panhandle grip when the shuttle is well behind you on the backhand side, as in a backhand dropshot, or well in front of you on the forehand side, as in a net kill.

*Badminton World Federation, BWF Badminton Coach Education, Level 1 Coaches' Manual, Module 7: Performance Factor 2, Technical (Hitting Skills) (2017), pp. 81-83. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-thumb-corner-panhandle-grips`

### 193. Backhand spin net shot, in to out

Play a backhand spin net shot in to out with a relaxed, basic grip. Start with the racket head slightly inside the intended impact point. Move the racket outward so it travels in an arc underneath the shuttle, and strike just before or at the bottom of that arc. Keep the racket high after contact so you can look for a net kill.

Use this shot when you take the shuttle early and close to the net. The spin can force an error or a short defensive lift. Land your front lunging foot on or just after contact.

*Badminton World Federation, BWF Level 2 Coach Education Coaches' Manual, Module 5 (Performance Factor 1, Technical: hitting skills), section 02 (2013), p 58 (printed page number). teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-backhand-spin-net-shot-in-out`

### 194. Forehand cross-court reverse slice

Play the forehand cross-court reverse slice with the racket held in the overhead ready position. Bring the elbow up and forward, and turn the upper and lower arm outward so the forearm supinates. Reach for the shuttle, then turn the forearm inward and bring the racket head across the shuttle so it sends the shuttle cross-court.

Use this stroke in reply to an opponent's lift or clear. Its purpose is to make the opponent take the shuttle low and late, or to try for a winner. Some players move the grip slightly toward a panhandle, but some opponents may see the change when you are about to play the stroke.

*Badminton World Federation, BWF Level 2 Coach Education Coaches' Manual, Module 5 (Performance Factor 1, Technical: hitting skills), section 14 (2013), p 70 (printed page number). teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-forehand-cross-court-reverse-slice`

### 195. High serve: forearm pronation and upper-arm rotation

For the high singles serve, world class players in a 1985 film study gained much of their power by pronating the forearm and rotating the upper arm inward. Eight players at the World Badminton Championships in Calgary were analysed qualitatively, so the result describes what those players did, not proof of what makes a serve work.

The review also quotes the Laws of Badminton on this point: the racket head, once started forward, must not stop or move backward.

*B. A. Gowitzke, D. B. Waddell, Biomechanical studies of badminton underarm power strokes, court movement, and flexibility: a review (not stated), section Underarm power strokes. review. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/2662/2493*

`gowitzke-waddell-1985-high-serve-pronation`

### 196. Forehand net shots: dab, stab and cross-court

In a forehand net shot, the cross-court shot used the body differently from the dab and stab shots. In a study of eight elite collegiate male players in Taiwan, the cross-court net shot had its contact point closer to the midline of the body than the other two shots. The cross-court shot also had the greatest angular velocity of shoulder internal rotation and forearm pronation of the three.

The dab net shot had less joint speed in the racket arm, which suits a gentle shot over the net. The stab net shot used faster forearm supination and wrist ulnar flexion at contact. The motion-capture data come from eight players, so they show patterns, not proof of what makes a net shot work.

*Yi-Chang Hsueh, Yu-Yuan Chen, Kuang-Min Pan, Chien-Lu Tsai, Biomechanical analysis of badminton forehand net shots (2012), pp 256-258 (proceedings page numbers). measured study. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/5367/4936*

`hsueh-2012-forehand-net-shot-kinematics`

### 197. Backhand drop, clear and smash at contact

On the backhand side, the drop shot is played with a smaller elbow angle at contact than the clear or the smash. In a study of eight male players, a larger shoulder angle at contact was positively correlated with faster drop shuttle speed. Correlation is not proof of cause, so check this pattern on video before changing a player's technique.

The same study measured the clear and the smash. For those two shots, faster wrist angular velocity at contact was positively correlated with shuttle speed. The data came from two high-speed video cameras at 250 Hz, analysed in three dimensions.

*Kuei-Shu Huang, Chenfu Huang, Shaw Shiun Chang, Chien-Lu Tsai, Kinematic analysis of three different badminton backhand overhead strokes (2002), pp 200-202 (proceedings page numbers). measured study. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/686/606*

`huang-2002-backhand-overhead-drop`

### 198. Forehand reverse slice drop compared with the regular drop

In a study of eight elite male players, a forehand reverse slice drop shot and a regular forehand drop shot looked alike in most measures. The contact height was similar, and both shots had the same swing durations. The clear difference was the racket face angle: in the reverse slice, the racket face was turned further outward.

The authors suggest the reverse slice may use shoulder movement similar to the smash, and they call for further work that measures force and muscle activity. Treat this as an early finding from eight players, not a settled rule for every player.

*Wei-Cheng Liao, Kuang-Min Pan, Yi-Chang Hsueh, Chien-Lu Tsai, Kinematical analysis of two different forehand badminton drop shots techniques (not stated), pp 272-275 (proceedings page numbers). measured study. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/6096/5576*

`liao-nd-forehand-reverse-slice-drop`

### 199. Backhand clear: mirror image of the forehand

The backhand clear is almost a mirror image of the forehand clear. The elbow should be high, with the upper arm well away from the trunk. On the backswing the racket head drops quickly as the elbow moves up and forward. On the forward swing, the elbow rises and then straightens, and the racket is drawn up on edge when seen from behind.

The forearm supplies much of the power. Supination on the backhand side should give enough power to clear the shuttle to the back doubles service line, so drill the forearm turn first, with as little elbow extension as possible. Add the elbow and shoulder once the forearm action is reliable.

*David B. Waddell, Barbara A. Gowitzke, Biomechanical principles applied to badminton power strokes (not stated), section Backhand clear and forearm action. review. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/2233/2089*

`waddell-gowitzke-backhand-clear-mirror-forehand`

## Footwork and landing (group B)

### 200. Split step stance and timing in top players' match footage

In match footage of three top players, the split step was usually taken near the base. Their stance width was about half of their height, and their reaction time from stance until one foot left the ground averaged 0.25 seconds. The habits of three elite players are observations, not targets for club players. The footage came from a fixed camera, and many factors in each rally were not controlled.

*Shishido Hidehiko, Nishijima Takeshi, Abedanzadeh Rasool, Characteristics of split-step skills of the world's top athletes in badminton (2025), section Results (Analysis 1) and section Discussion. measured study. Licence: CC BY (version not stated). https://doi.org/10.1371/journal.pone.0316632*

`shishido-2025-split-step-rear-court`

### 201. Recovering after a clear with a kick through

After a clear, recover with a kick through and a running step. Kick through and a running step is a natural way to get back, and the step covers a large distance, so you travel a long way back into court. Use this recovery when your clear has put your opponent under pressure. If your opponent intercepts the clear early, this recovery can disturb the timing of your split step.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 2 (Module 6, Performance Factor 2, Technical Movement Skills) (2013), section 'Recovery from the rearcourt', Module 6, p 80. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`woodward-2013-clear-recovery`

### 202. Backhand defence: split step, then bent elbow up and forwards

When you defend a smash or drive on the backhand side, carry the racket out in front of your body and start your split step in anticipation of the opponent's hit. Take a relaxed thumb grip. Land the split step with your knees slightly bent, then move the elbow up and forwards while it is still bent, ready for the backswing.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 2 (Module 5, Performance Factor 1, Technical Hitting Skills) (2013), section 08 Backhand drive defence (off the body) and 'Returning a smash or drive', Module 5. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`woodward-2013-drive-split-step`

### 203. Split step after a dropshot or smash

After a dropshot or a smash, kick through and split step at once, timed with your opponent's hit. The shuttle is in the air only a short time before your opponent replies, so an immediate split step lets you match the timing of their stroke. Use that timing to follow up your attack, and to change direction more effectively. A kick through and a running step with a hop is very effective when your opponent is under pressure and likely to play a weak return to the net.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 2 (Module 6, Performance Factor 2, Technical Movement Skills) (2013), section 'Recovery from the rearcourt', Module 6, p 80. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`woodward-2013-smash-dropshot-recovery`

### 204. Keep your centre of gravity over your base and hop to train balance

Keep your centre of gravity over your base of support while you move and stop. The lower your centre of gravity, the more stable you are.

To train this, hop along the tramlines and pause on each landing so you can check that you are balanced. The manual says there is no clear evidence that training one type of balance helps the other, so train both for general development.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 2, Module 8: Performance factor 4, physical (balance) (2013), p 121 and p 125 (PDF 146 and 150), balance and dynamic balance. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-centre-over-base-dynamic-balance`

### 205. Ladder drills with mixed stride lengths and changing commands

Set up a ladder along the tramlines, and consider making the boxes of different sizes, because badminton involves strides of different lengths. Do not always work in one direction. Use both forwards and backwards moves, and both left and right moves.

Give commands so that players change direction when they hear the call, which increases the unpredictability of the movement. Challenge players to make up their own ladder footwork routines. The manual gives this as coaching guidance, not a measured result.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 2, Module 8: Performance factor 4, physical (speed, agility and quickness; ladder work) (2013), p 130 (PDF 155), ladder work. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-ladder-footwork-drills`

### 206. Use a chasse for short moves to the rear court

Use a chasse, a quick step where one foot chases the other and never quite catches it, for short moves to the rear court. Keep your ground contact short so you skim across the floor.

Covering long distances, such as the diagonals, with chasses is slow and should be discouraged. Chasses normally happen singly or in pairs, so practise them that way.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 6: Performance factor 1, technical (movement skills) (approach and recovery) (2017), p 57 (PDF 81), approach and recovery. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-chasse-to-rear-court`

### 207. Cross behind and chasse to get side-on to a rear-court shuttle

When the shuttle is behind you, cross-behind so that the non-racket leg passes behind the racket leg. Then take a chasse or pivot so that you arrive side-on to the shuttle.

The manual says the split step and chasse tend to make an arc, which helps the player get more side-on to the shuttle. The manual gives this as teaching guidance, not a measured result.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 6: Performance factor 1, technical (movement skills) (approach and recovery; movement patterns) (2017), p 57 and p 66 (PDF 81 and 91). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-cross-behind-get-side-on`

### 208. Land on the balls of the feet and bend the knees after a jump smash

After a jump smash, land on the balls of both feet first. Bend your ankles, knees and hips so you control the landing, and sit back as you come down.

The manual says to sit back as you bend on the way down. The jump drills behind these cues come from a federation coaching manual, so they are teaching guidance, not a measured result.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 6: Performance factor 1, technical (movement skills) (jumping basics and jumping practices) (2017), p 61 and p 63 (PDF 85 and 87). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-jump-smash-landing-knees`

### 209. Let the back foot kick through after an overhead shot

After an overhead shot, let the kick-through happen. The back foot lands first, and the front foot follows in quick succession.

The manual says an overhead slice is usually played most effectively with a scissor kick or kick-through. The slice uses a fast racket head speed along the side of the shuttle. The manual presents this as teaching guidance, not a measured result.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 7: Performance factor 2, technical (hitting skills) (forehand clear and smash practices); Badminton Coach Education Coaches' Manual Level 2, Module 6: Performance factor 2, technical (movement skills) (hitting section on overhead slices) (2017), p 118 and p 120 (PDF 145 and 147); p 91 (PDF 91) of the Level 2 hitting section. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2017-kick-through-after-overhead`

### 210. Point the lead foot and knee at the shuttle when you lunge

When you lunge for a shuttle, point the lead foot and knee toward the place where you expect to hit it. Bend the rear knee to reduce strain on it, and extend the rear arm to help your balance.

Use a wide stance when you practise the lunge, and sink down with both knees bent. The manual gives this as coaching guidance, not a measured result.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 6: Performance factor 1, technical (movement skills) (lunging, movement practices) (2017), p 61 and p 66 (PDF 85 and 90). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-lunge-racket-leg`

### 211. Let the first foot to land set your direction on a split step

Take a split step just before your opponent hits, a shallow jump that lands with a wider base and bent knees. The foot that lands first decides your direction: if the left foot lands first, move to the right, and if the right foot lands first, move to the left.

Keep your upper body relaxed and between your feet while you land. Split steps can occur all around the court, depending on where you are when your opponent strikes the shuttle.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 6: Performance factor 1, technical (movement skills) (split-step) (2017), p 53 (PDF 77), split-step. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-split-step-first-foot`

## Practice and drills (group B)

### 212. Hold the racket speed late to disguise the slow overhead drop

Play the slow forehand overhead drop with the same preparation you use for the forehand overhead clear. Throw the racket head up at the shuttle with the wrist leading. Just before impact, brake the racket head and let the face stroke the shuttle gently forwards and upwards. The drop works because your opponent only realises at the last moment that a drop is coming.

Keep the deception by delaying the check: the later you slow the racket before impact, the greater the deception. Do not stop the racket speed; slow it down only.

*Jake Downey, Better Badminton for All (1969), p 22 (PDF page 21); printed page number not verified. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-overhead-slow-drop-deception`

### 213. Zone practice to build accuracy across the whole court

To stay accurate when a rally is fast and long, practise in zones. Divide the court into zones and work in one until you can reach and return any shuttle hit into it. Then link several zones together to make it harder. Downey uses these practices to train technical skill under pressure.

*Jake Downey, Excelling at Badminton (Beyond the Basics series) (1993), p scan page 117 (printed number not verified). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-zone-practice-control`

### 214. Firm but gentle grip; hold tight only when smashing

Hold the racket firmly but gently: support the handle with your middle, ring and little fingers, and use your first finger and thumb for feel. Tighten your hold only during and after the hit on a smash, mainly so the racket does not fly out of your hand.

To hit harder, do not squeeze and force it. Once you grip fiercely, tension in the arm and wrist slows the racket down and you lose power. Let the racket swing freely and do the work.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), p scan page 17; printed page number not verified. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-grip-firm-tight-only-smash`

### 215. Smash when you can hit down, clear when you must hit up

Learn the court well enough to know where your opponent's back line is from anywhere on your side. Then you can choose between a smash, a deceptive drop and a clear. If you are able to hit the shuttle down into your opponent's court, smash it rather than hitting it up. Treat the clear as mainly a defensive shot.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), p scan page 33; printed page number not verified. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-smash-clear-drop-choice`

### 216. Turn the body for the overhead backhand clear

For an overhead backhand clear, turn your body until your back almost faces the net, with your weight on the rear foot. Then step across onto the other foot and throw the elbow upwards towards the shuttle, letting the arm straighten and the racket travel through at speed. To send the clear down the line, turn your back fully to the net so the arm and racket travel along that line.

To learn the feel, practise without a racket first. Twist slowly to the left, then flick upwards with an explosive movement, and repeat it several times. Then add the racket and a step across. The method comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 23; p 116. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-backhand-clear-turn`

### 217. Thirty-smash drill for the backhand smash down the line

For a backhand smash down the line, step across, hit straight down the line, and turn your back fully to the net as you swing. Then turn back to face your partner before the next shot. Keep a few spare shuttles near the feeder so no time is lost picking up shots that go into the net. Change roles after thirty smashes.

The book calls the backhand smash extremely difficult to hit with real power, and says it needs wrist strength and perfect timing. Practise it as a drill rather than expecting a winner in every rally. The sequence comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 124; p 125. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-backhand-smash-drill`

### 218. Step into the drive and finish the stroke

Hit the drive from about shoulder height so the shuttle skims the net. Step quickly into the stroke with light steps, stay with the swing until it finishes, and then move straight back to the centre. Do not reach across and lower your body, because that makes the drive too low. Drill straight forehand drives down the line from two feeders, with ten shuttles each.

The two faults the book lists most often are going back to take the drive instead of stepping in, and moving away before the stroke is finished. The advice comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 27; p 135; p 136; p 138. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-drive-practice`

### 219. Delay the flick serve and aim the drive serve at the backhand

For the flick serve, start the swing exactly as for a short serve, then flick the wrist forwards just before impact so the shuttle rises over the receiver's reach. Delay the flick as long as you can, because the later it comes, the more the receiver hesitates. For the drive serve, aim at the receiver's face or backhand side, since a drive to the forehand is easy to block back.

Build the drive serve in three steps. Start with a slow short-serve swing, then increase the swing speed, then swing faster still, until you can move quickly without letting the racket follow through high. Keep the serve low, because the shuttle keeps rising after it crosses the net. The advice comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 30; p 31. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-flick-and-drive-serve`

### 220. Travel, balance, then hit: footwork drills

Move with quick, light steps, then stop suddenly and balance before you hit. Practise running and skipping forwards and backwards, and stop on each change of direction. Each stop should leave you balanced before the racket moves.

Once you can stop cleanly, join the whole pattern into one flowing movement: travel, balance, prepare, hit, recover, then return to the ready position. Keep unnecessary foot movements out of the hitting action, because they upset the rhythm and the accuracy of the stroke. The method comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 36. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-footwork-travel-balance`

### 221. Improvise from awkward positions: rally and fixed-player drills

When you are caught out of position, do not panic. Keep the racket face in line with the path of the shuttle so it crosses the net, and let your body adjust around the stroke. If the racket head can be taken back by wrist action alone, you can still apply force. Balance comes first, so be balanced before you hit.

Practise this in a rally where each player may move only one foot when needed. In a second drill, one player stays still and hits anywhere, while the other must return every shot to that player. The fixed-player drill teaches control of the racket face from awkward positions. A round-the-head smash is the same idea, taken with the body side-on to the shuttle. The approach comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 62; p 63; p 64; p 144. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-improvise-unorthodox-strokes`

### 222. Net play: meet the shuttle early and keep the racket head up

At the net, keep the racket head up and watch the shuttle. If the shuttle is below net height, play the stroke as early as possible, near the top of the net, and stroke it gently upwards so it drops steeply after it crosses. Aim for a shot that drops very close to the net. Practise with a partner who throws the shuttle over the net to start each rally.

Once that is steady, rally for 30 diagonal forehand net replies, keeping the shuttle low as it crosses. Then repeat the drill on the backhand side, where the book stresses control. The drills come from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 35; p 44; p 151; p 152. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-net-play-practice`

### 223. Order of learning the strokes, from grip to overhead backhand

Learn the basics in this order: the ready position, the forehand grip, the backhand grip, and then the overhead forehand clear. Next come the four underarm strokes, which share one action, then the short and high serves so you can play games. After that, add the smash, the drop shots, the net shots and receiving the serve. Learn the flick and drive serves, the forehand and backhand drives, and the overhead backhand strokes last.

The book says the order is shaped by how a learner usually develops, and that it may not suit everyone. The book notes that a learner gains most satisfaction from playing a rally, so the early strokes keep a rally going. The sequence comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 65; p 66. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-order-of-learning-strokes`

### 224. Clear rally to build the overhead forehand clear

Start each game with a rally of overhead forehand clears. Stand sideways to the shuttle, keep your weight on the rear foot with the racket held back, and throw the racket up to full stretch so your weight moves onto the front foot. Each clear should go a little higher and deeper than the one before, working towards the back of the court.

Count the shots in the rally before it breaks down, then try to beat that score next time. The book describes this as a few minutes at the start of each game that improves stroke production. The routine comes from one coach's book, not a measured study, so judge it by how your clears land in real play.

*Jake Downey, Better Badminton for All (1969), p 21; p 39. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-overhead-clear-rally`

### 225. Slow the racket for the overhead drop shot

For a slow overhead forehand drop, prepare exactly as you would for a clear, then slow the racket just before impact without stopping it, so the shuttle drops close to the net. The later you delay that slowing, the harder it is for your opponent to read. For a fast drop, meet the shuttle a little further forward so it carries deeper into the court.

Practise with a partner who feeds underarm clears. Play the slow drop to a target between the net and the front service line, then swap roles after five to ten drops. A common error the book warns against is stopping the racket dead before impact. The advice comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 22; p 24; p 40. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-overhead-drop-slow-fast`

### 226. Feed-and-smash drill for the overhead forehand smash

Ask a partner to serve high to you, then smash the shuttle so it lands in front of them. Smash straight or to the centre, since the book recommends those targets from the rear court. If your partner can return with an underarm clear, keep the rally going; if not, they start again with a high serve. Swap roles after five to ten smashes.

Once that feels steady, build towards 50 smashes in a sequence, moving from the forehand corner straight down the line. The book says these sequences build power, strength and stamina, but the drill is one coach's method, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 40; p 60; p 127. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-overhead-smash-feed-drill`

### 227. Push back and smash the high serve

When a high serve comes to the back of the court, push off the front foot and move quickly backwards so your feet get behind the shuttle, then smash down the line and recover to the receiving position. Stand well up to the service line when you receive, so your follow-through carries you forward. You change over after 20 smashes.

The book notes that a smash back at the retreating server is the usual answer, because it is the easiest return from an unstable position, so balance matters most. Round-the-head smashes from the backhand side need a flexible spine and good footwork. The drills come from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 33; p 143; p 144; p 146. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-receive-high-serve-smash`

### 228. Dab and creep-over net shot for the short serve

When the short serve arrives, stand in the forehand court with the racket head held up and your weight on your front foot, then step in to meet it. For a dab, reach out with the racket head raised and wrist cocked, and tap the shuttle down with a quick, light wrist movement. The racket rebounds after impact, so do not follow through.

Practise the dab by standing on the front service line and tapping the top of the net with a light, continuous action. Then play the underarm net shot, aiming to stroke the shuttle so it almost creeps over the net. The method comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 32; p 33. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-receive-short-serve`

### 229. Short and high serve practice with a landing check

For the short serve, aim the shuttle to land on the front service line. Keep both feet on the floor. Ask your partner to let each serve land so you can see where it fell, then serve again. Swap roles after five to ten serves.

For the high serve, aim to land the shuttle at the centre or the side of the back service line. The book calls the high serve a tactical serve, so practise hitting it high and deep to both corners of the opposite service court. The advice comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 32; p 44; p 45. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-serve-short-and-high-practice`

### 230. Four-player smash and return rally

Practise the return of a smash with four players. In this rally, C serves high to B, B smashes straight to D, D returns high to A, and A smashes straight to C, and so on. Each smasher must get the feet behind every shuttle, so the weight goes into the shot and the player stays balanced. The players who receive the smash should clear high, which gives the smasher more time between shots.

Keep the rally going for 60 strokes. If it breaks down, the first server starts again with a high serve. The book asks for controlled smashing here, so the receivers can feed the shuttle back more easily. The drill comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 133; p 134. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-smash-and-return-of-smash`

### 231. Low underarm return rally, then a high underarm clear

Play the underarm low return so the shuttle skims the net and lands about mid-court. Keep the wrist cocked through the hit so the racket head stays low and the racket face points forwards. Practise it in a rally with a partner, aiming for ten shots, then twenty, before you change over.

Once the low return is steady, vary it: send the same low action through the shuttle with a quick forward whip of the racket head, and it rises high to the back of the opposite court. The author says this takes little effort and improves quickly with practice. The drill comes from one coach's book, not a measured study.

*Jake Downey, Better Badminton for All (1969), p 25; p 43. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-underarm-low-return-rally`

### 232. Rotating serve practice and match transfer

Mixing several skills in a fixed rotation may help a serve hold up in match play. In a tennis study, 16 skilled youth players practised first serves down the T over 10 sessions. One group practised each skill in isolation, which is blocked practice, while the other rotated between skills in a predictable order. The rotation group improved in match-play serving but not in the closed test, and the blocked group improved only in the closed test. The study was small and used tennis, so check the idea in your own squad before relying on it.

*Tim Buszard, Machar Reid, Lyndon Krause, Stephanie Kovalchik, Damian Farrow, Quantifying Contextual Interference and Its Effect on Skill Transfer in Skilled Youth Tennis Players (2017), section Methods (Study 2) and Abstract. measured study. Licence: CC BY 4.0. https://doi.org/10.3389/fpsyg.2017.01931*

`buszard-2017-serve-variability-tennis`

### 233. Introductory practices for a forehand clear

Start a forehand clear with the shuttle held in the hand, then move to a suspended shuttle. The player holds the racket at the T, holds the shuttle above and slightly in front of the racket shoulder, and strikes it out of the hand using forearm rotation. Next, the shuttle hangs at a relaxed hitting height, the player takes a sideways stance, pushes the rear hip forwards, and rotates the forearm to bring the bottom of the grip to the shuttle. The same drills can then be repeated with a hand-fed shuttle.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 7: Introductory practices for a forehand clear (2017), p 118. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-clear-introductory-practices`

### 234. Stepped practice for a forehand smash

Build a forehand smash in steps, starting with the stroke alone. Begin with a shuttle suspended at a relaxed hitting height, load the rear leg, push up and forwards, and strike it in front of you. Then have a feeder place the shuttle high with an underarm action, move on to a racket feed, and add targets to encourage steeper and more accurate hits. A game can finish the session: a rally won with a smash, or the shot after one, scores three points instead of one.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 7: Introductory practices for a forehand smash (2017), p 120. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-smash-introductory-progression`

### 235. A staged plan for changing an ingrained technique

Changing a technique that is already set needs a planned sequence, not only repetition. Carson and Collins propose a five-stage model for elite performers. The model starts by deciding which part of the technique to change, uses awareness drills that set the old and new movement side by side, then adjusts the new movement and automates it through continued drills. A final assurance stage aims to keep the change secure under competitive pressure. The model draws on coaching practice and the wider literature, and the authors call for research to test it.

*Howie J. Carson, Dave Collins, Refining and Regaining Skills in Fixation/Diversification Stage Performers: The Five-A Model (2011), section Abstract and Table 1. expert opinion. Licence: not stated. https://doi.org/10.1080/1750984X.2011.613682*

`carson-2011-five-a-technical-change`

### 236. Random practice order and skill retention

Mixed practice order may help a skill last, but the evidence for sport skills is weak. In a meta-analysis of 54 studies, random practice gave better delayed retention than blocked practice, and the advantage was large in laboratory tasks. Retention here means tests run 24 hours after practice. In studies run in field settings with typical sports skills, the advantage was small and not statistically significant, and after removing outlying results it all but disappeared. Treat mixed practice as a reasonable option to try in drills, not as a proven gain.

*Stanisław H. Czyż, Aleksandra M. Wójcik, Petra Solarská, Paweł Kiper, High contextual interference improves retention in motor learning: systematic review and meta-analysis (2024), section Results and Discussion. review. Licence: CC BY 4.0. https://doi.org/10.1038/s41598-024-65753-3*

`czyz-2024-contextual-interference-retention`

### 237. Smaller court and lower net for young players

For players under 11, a lower net and a smaller court can make match play richer. In a study of 28 young players, mini-badminton matches with a lower net and a shorter court produced more frequent and more varied strokes and play patterns than matches under the standard rules. Players may hit different shots without those shots becoming more effective, so the format changes what players try, not necessarily how well they play.

*Enrique Ortega-Toro, Juan Carlos Blanca-Torres, José María Giménez-Egido, Gema Torres-Luque, Effect of Scaling Task Constraints on the Learning Processes of Under-11 Badminton Players during Match-Play (2020), section Abstract and Discussion. measured study. Licence: CC BY 4.0. https://doi.org/10.3390/children7100164*

`ortega-toro-2020-scaled-mini-badminton`

### 238. Cue the effect of the stroke, with limits

Choose cues carefully when you teach a stroke. In a systematic review of racket sport studies, nine studies were included, and most found that directing attention to the external effect of the stroke helped learning and performance. An example is a target marked on a table tennis table. For precise technique adjustments, however, the review says internal instructions may be worth considering, and an umbrella review found too little evidence that external instructions help technique training in sport. The review also notes a newer analysis that questions the usual view, because earlier results may have been affected by reporting bias.

*Marcin Starzak, Anna Starzak, Michał Biegajło, Andrzej Mastalerz, Marta Nogal, Tomasz Łuba, Attentional focus strategies in racket sports: A systematic review (2024), section Abstract, Discussion and Conclusions. review. Licence: CC BY (version not stated). https://doi.org/10.1371/journal.pone.0285239*

`starzak-2024-external-focus-racket-sports`

### 239. Adapt equipment and rules for young players

With young players, change the equipment and the rules to suit them. The manual's adaptations include shorter rackets, a lower net, a slower object being struck and modified rules, which make the shot easier to control. Where you can, keep the shape of the stroke the same as an adult's, such as a net shot played around shoulder height. Balloons let children succeed early and give them time to think about grip and forearm rotation. Bend the rules to help learning, for example with bonus points for a rally won with a chosen stroke, or a second serve after a fault.

The BWF Level 1 manual says children mature at different rates, and that a growth spurt between about ten and sixteen can bring temporary balance and co-ordination problems. Reassure them when that happens. The manual also defines success as learning new skills well, not only winning.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 4: Coaching Children (2017), pp. 44-45 (PDF pages 62-64). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-children-adapt-equipment-and-rules`

### 240. Demonstrate silently, with and without the shuttle

Demonstrate the stroke silently first, with a shuttle, so players can see where it goes. Then repeat the demonstration without a shuttle, so they can focus on the shape of the stroke. Keep each demonstration to the one point you want to make, and let most players watch from the racket side, with a few views from other angles. When you finish, reinforce it with one or two key points and invite questions.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 3: Coaching Process (2017), p. 29 (PDF page 46). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-demonstration-silent-then-key-points`

### 241. Feed the shuttle to shape the practice

Feed from a safe position, even if that means compromising on the ideal spot, because eye injuries are a real risk. Match the flight path of the feed to the game, such as an overhead throw from the rear court that mimics a drop shot. Feed slowly enough for the player to reflect on the last attempt and prepare for the next one. Move the feeder a little further back when a net shot is being learnt, so the player has time to make the stroke. Use racket feeding as soon as the practice needs real pace, because a thrown shuttle cannot match a struck one.

Hold back the next shuttle until the player shows the right grip or racket position. The BWF Level 1 manual says a feeder who stares at the wrong area can prompt the player to correct it themselves.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 3: Coaching Process (2017), p. 35 (PDF page 52). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-feeding-shapes-practice`

### 242. Set goals as dated, observable actions

Write each goal as what the player will be able to do by a set date. Start with "By the end of" and the date, then use an action word such as demonstrate, perform or explain. For example, the player will consistently perform a stable lunge with correct knee and foot alignment in a predictable rally. Base the goal on what you saw when you observed the player, and when you coach a group, choose goals that benefit the group as a whole.

The BWF Level 1 manual says goals help focus training, monitor progress, motivate and show whether your coaching is working. Jake Downey, writing in 1993, adds that performance goals, which measure how well you play whether you win or lose, are the ones you can control most, so set them alongside competition goals.

*Badminton World Federation; Jake Downey, BWF Badminton Coach Education Coaches' Manual Level 1, Module 3: Coaching Process; Excelling at Badminton (2017), pp. 21-22 (PDF pages 38-39); Downey 1993 p. 23 (PDF copy page). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-goal-by-date-with-doing-word`

### 243. Let the player judge the stroke first

Let the player judge their own stroke before you speak. Ask a question that helps them compare what they did with the picture they hold of the stroke. When they can see the error, help them correct it themselves, so they learn to self-correct rather than wait for you. When you do speak, start with something the player did well, then add one constructive point, such as using more forearm rotation to hit harder. The BWF Level 1 manual calls the player's own comparison internal feedback, and it says coaches should help players use it as soon as possible.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 3: Coaching Process (2017), p. 28 (PDF page 45). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-let-player-judge-first`

### 244. Give one or two corrections at a time

Limit your correction to one or two simple, specific points each time you speak. Choose the point that matters most for the stroke you are working on, and say it in a few words. The BWF Level 1 manual sets this limit for external feedback, which is the coach's correction and not the player's own sense of the stroke. The Level 2 manual adds that too much feedback can overload a player and pull attention away from the most crucial part of the skill. Both manuals give these points as coaching practice, not as the result of a trial.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 3: Coaching Process; Level 2 Coaches' Manual, Module 2: How to Coach (2017), p. 28 (PDF page 45); p. 41 (PDF page 51). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-limit-feedback-to-two-points`

### 245. Watch one part of the stroke at a time

Watch the stroke one part at a time, such as footwork, balance, racket skill or tactical choice, rather than trying to see everything at once. Watch from more than one position, because one view can hide what another shows. Note only what you see, without marking it right or wrong. Then compare it with the ideal stroke in your mind and choose the most important area to work on. Mix predictable practice with game play, so you see the stroke both in a set pattern and in a live rally. The first session with a player is mainly for watching and analysing, before you set goals.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 3: Coaching Process (2017), p. 20 (PDF page 37). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-observe-stroke-one-part`

### 246. Make a drill harder only when the stroke holds up

Make a drill harder only once the player keeps the quality of the stroke. Move one step at a time, from a suspended shuttle to a hand-fed shuttle, then to a racket-fed shuttle, and then into a simple predictable rally. The BWF Level 1 manual says the key is not to move on until the player is reasonably competent at each level. To make a drill easier, vary the height of the feed, for example giving more time when the player is learning a footwork pattern.

If the stroke falls apart, pause and go back a stage. Jake Downey, writing in 1993, advised the same: get the feel of the stroke first, and when you move forward again, go back a stage if the stroke breaks down.

*Badminton World Federation; Jake Downey, BWF Badminton Coach Education Coaches' Manual Level 1, Module 3: Coaching Process; Excelling at Badminton (2017), p. 34 (PDF page 51); p. 38 (PDF page 55); Downey 1993 p. 31 (PDF copy page). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-progress-practice-only-when-quality-holds`

### 247. Match coaching to the stage of learning for each skill

Match your coaching to the stage the player has reached with that particular skill, not to their overall standard. In the cognitive stage, keep points short and simple and give accurate demonstrations. In the associative stage, which is the longest, move through practices that increase in complexity and speed, but only when the standard of the skill holds. In the autonomous stage, provide challenging practice and expect the skill at full match speed.

The BWF Level 2 manual says the stage refers to the player's level in relation to the skill, not their level in the sport. Its example is an elite player who is new to a movement pattern, who counts as a beginner for that pattern. The three-stage model comes from Fitts and Posner (1967), which the BWF Level 1 manual cites.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 3: Coaching Process; Level 2 Coaches' Manual, Module 2: How to Coach (2017), p. 31 (PDF page 48); p. 27 (PDF page 37); p. 28 (PDF page 38). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-stages-of-learning-match-coaching`

### 248. Blocked practice first, then mixed and varied practice

Use blocked practice, one skill for a set period, early on while a player is still forming the shape of a stroke. Once the basic shape holds, mix strokes so the player has to choose and adjust. Random practice mixes different skills, such as a clear, a drop shot, a net shot and a lift, and the BWF Level 2 manual says it is closer to the demands of a match. Varied practice keeps one family of strokes but changes the force and flight path of each shot, such as clears, drops and smashes practised together to build one overhead action.

The manual says blocked practice can give short-term gains within a session, but long-term learning is weaker than with other designs. The manual also says random practice may fit best in the associative and autonomous stages. The manual refers to studies on these points without naming them, so treat them as coaching guidance rather than settled fact.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 2, Module 2: How to Coach (2013), pp. 29-31 (PDF pages 39-41). teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-l2-blocked-random-varied-practice`

### 249. Use guidance to change a habit, then test it without the guidance

Use a physical or equipment guide to change a habit, then test whether the new movement holds without it. A coach can physically guide the player through the movement, or use a suspended shuttle or balloon, which can help with reach on an overhead. Keep the guide only while the new movement is forming, and check the change once it is removed. The BWF Level 2 manual warns that care is needed, because the habit formed under guidance may not be kept when that guidance is taken away.

Jake Downey, writing in 1993, warns that a player can practise the wrong technique and end up worse than before. Know exactly what each practice is meant to improve before you use it to change a habit.

*Badminton World Federation; Jake Downey, BWF Badminton Coach Education Coaches' Manual Level 2, Module 2: How to Coach; Excelling at Badminton (2013), pp. 39-40 (PDF pages 49-50), coaching methods; Downey 1993 p. 27 (PDF copy page). teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-l2-guidance-and-habit-retention`

### 250. Review what happened, then evaluate the session

After each session, write down what happened without judging it. Record what the players did, what you did as the coach, and what was delivered, for example that the warm-up lasted 20 minutes, or that 4 out of 5 players used a basic grip in the drop-shot practice. Leave out words such as good, poor or excellent, because they tell you nothing about the standard produced.

Evaluate afterwards. Ask whether the session goals were achieved, how you would change the session content, and how you would change your own coaching. The BWF Level 1 manual asks these same questions at the end of each session.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 3: Coaching Process; Level 2 Coaches' Manual, Module 2: How to Coach (2017), p. 39 (PDF page 56); p. 40 (PDF page 57); p. 47 (PDF page 57). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l2-review-describe-then-evaluate`

### 251. Use video for the whole stroke and stills for one moment

Show a video clip when players need to see the whole flow of a stroke, such as a skilled player's full swing. Still pictures can lose that flow and make the stroke look like disjointed stages, so use a still only to highlight one moment, such as the point of impact. A video needs equipment to play, and a small screen is hard to see for a large group.

In a 2026 scoping review of coach communication, the experimental studies examined correction cues, error information, positive feedback and summary feedback, and it suggests video recording for future research on how coaches communicate in matches.

*Badminton World Federation; Manunyanon S, Hareebin Y, Eden C, Tawanwongsri W, BWF Badminton Coach Education Coaches' Manual Level 2, Module 2: How to Coach; Coach-to-Athlete Communication in Badminton: A Scoping Review of Content, Delivery, and Context (2013), p. 39 (PDF page 49), coaching methods, video and still pictures; review Table 2 and section 4.3. teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-l2-video-and-stills-in-demonstration`

### 252. Match corrective feedback to the difficulty of the stroke

Match how much corrective feedback you give to how hard the stroke is. For a difficult stroke, such as the backhand clear, give positive comments, correction cues and error cues together. For an easier stroke, such as the forehand clear, one kind of cue did as well as the combined message or better. In a trial of 48 boys aged 10 to 14, the combined group scored best on the retention test for the difficult backhand clear, while the groups with positive and correction cues, or error cues alone, scored higher than the combined group on the easy clear.

Error cues alone did not improve the difficult clear over time, so a hard skill needed correction information as well. The coach in this trial gave corrective feedback about ten times per skill in each session, with summary feedback every five trials, so the schedule is a detail of that study rather than a recommended frequency. The authors say their results should not be generalised beyond their study.

*George Tzetzis, Evandros Votsis, Thomas Kourtessis, The Effect of Different Corrective Feedback Methods on the Outcome and Self Confidence of Young Athletes (2008), p. 371 (abstract); sections Methods and Procedures and Discussion. measured study. Licence: not stated. https://pmc.ncbi.nlm.nih.gov/articles/PMC3761887/*

`tzetzis-2008-feedback-by-skill-difficulty`

## Tactics, deception and reading the opponent (group B)

### 253. Block a smash so it cannot be followed

When you return a smash with a block, let the shuttle travel slightly further into court. Letting the shuttle travel further stops the smasher from following up with a spin net shot.

Strike the side of the shuttle so that the block travels cross-court. Prepare with a relaxed basic grip, the racket carried out in front of your body, and a split step with a wide stance parallel to the net.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 2, Module 5 (backhand singles cross-court block) (2013), pp 66-67 (Level 2 manual, cross-court block). teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-cross-court-block-stop-follow`

### 254. Attacking or defensive clear

Play an attacking clear when you are in position in the back court. Aim it to travel just out of your opponent's reach and to land behind them, which pushes them back and creates pressure.

When you are off balance, play a higher, defensive clear instead. A defensive clear gives you more time to recover your balance and your court position.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 7 (forehand clear) (2017), pp 117-118 (Level 1 manual, forehand clear). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-clear-attacking-or-defensive`

### 255. Hold and slice to hide the stroke

Hold the racket briefly between your backswing and your forward swing when you play an overhead clear. The manual says this pause can help deceive your opponent, as it affects their movement.

Also slice the shuttle from right to left and from left to right when you play overhead strokes, which adds range and deception. The manual presents the hold and the slice as tips to try, not as results from a measured study, so check them with a partner first.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Modules 7 (forehand clear and dropshot hints) (2017), pp 118 and 122 (Level 1 manual, hints). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-clear-hold-and-slice-deception`

### 256. Returning a flick when off balance

If a flick serve has put you off balance, consider a half smash, a drop shot or a straight clear. A half smash, a drop shot or a straight clear each gives you more time to regain your balance.

If the flick is wide and you are on balance, smash at the straight player or between the two players. If the flick is to the centre and you are on balance, smash at the retreating server or between the two players, and a drop placed between the two players is also an option.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 8 (women's doubles flick serve return) (2017), pp 152-153 (Level 1 manual, women's doubles). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-doubles-flick-return-off-balance`

### 257. Rear player smash and follow-in

As the rear player in doubles, aim most of your smashes at the straight opponent or at the middle between the two opponents. A smash by the rear player aims to win the rally or to force a very weak return.

When your opponent lifts short and wide, you may smash or follow your smash in toward the net. Your front partner should move across the court to give you room to follow up the smash.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 8 (men's doubles rearcourt attack) (2017), pp 163-165 (Level 1 manual, men's doubles rearcourt attack). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-doubles-rear-smash-follow-in`

### 258. Disguise the drop shot

Start your drop shot with the same aggressive body and racket speed you would use for a clear or a smash. Drive up and forwards off your rear leg, then slow the racket head just before it reaches the shuttle.

The manual says this aggressive start can make your opponent think the shot is a clear or a smash, which puts them off balance.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 7 (forehand dropshot) (2017), pp 121-123 (Level 1 manual, forehand dropshot). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-drop-start-like-smash`

### 259. Hit early to attack

Hit the shuttle early, while it is still high, so that you can attack. Early contact gives you more attacking situations, with more chances to hit the shuttle downwards into your opponent's court, and it gives your opponent less time to respond. Before each overhead stroke, judge whether you are attacking, neutral or defensive by how high the shuttle is when you strike it.

The point comes from the BWF coaching manual, which gives coaching advice rather than measured results, so test it in your own rallies.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 8 (Performance Factor 3, Tactics) (2017), pp 133-134 (Level 1 manual, Module 8). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-early-contact-attack`

### 260. Return a short high serve in singles

When your opponent's high serve falls short, you can smash it. Straight smashes are easier to follow up than cross-court smashes.

Use a dropshot against a short high serve as well, and play a cross-court dropshot as a contrast to the straight smash. Expect a greater distance to follow up after a cross-court drop. The manual presents the singles return options as court tactics, not as measured results.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 8 (singles return of high serve) (2017), pp 136-137 (Level 1 manual, Module 8). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-singles-high-serve-return-smash`

### 261. Where to aim the smash

Aim your smash either into the space on the court or into your opponent's body. Vary the pace of your smashes so that your opponent has to judge each return again.

Use a smash when you are attacking from the back court, because it is meant to win the rally or to force a very weak return. Add targets in practice to encourage steeper and more accurate hits.

*Badminton World Federation, Badminton Coach Education Coaches' Manual Level 1, Module 7 (forehand smash) (2017), pp 119-121 (Level 1 manual, forehand smash). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-smash-into-space-or-body`

### 262. Back-court smash and drop in singles

In singles, the smash and the drop are the back-court strokes that threaten opponents most, and good net play helps create chances for them. In a video study of men's singles matches at a world youth championship, the authors found that the smash and the drop were the most threatening back-court techniques.

The smash scoring rate did not differ between team and individual formats, while the drop scored more often in the individual format. The players were male juniors aged between 17 and 18 years, so treat this as an observation of match play rather than a proven method.

*Zhao Y, Zhu A, Zhang S, Zhang Y, Comparison of the temporal and technical-tactical characteristics in badminton men's singles under different competition formats (2025), sections 4.3 and 4.4. measured study. Licence: CC BY 4.0. https://doi.org/10.3389/fpsyg.2025.1634776*

`zhao-2025-backcourt-smash-drop-singles`

### 263. Training early reads of a drop shot

Receivers can train their early read of a forehand drop shot with video clips that stop before the shuttle is hit. In one 8-week trial, university players with at least two years of training judged whether the shuttle would land on the left or right side. The players who started with relatively complete clips and then had the video cut off earlier made larger accuracy gains at 40 ms before contact and at contact than players who trained with full clips at the same dose.

The apparent temporal specificity of the accuracy gains should be interpreted cautiously. The test used video clips rather than live play, so the result may not carry over to real rallies.

*Gao Wenkai, Gao Kexin, Liu Xingyu, Li Fengxin, Effects of progressive temporal-occlusion training on early anticipation of forehand drop-shot direction in badminton under temporal information constraints (2026), section Abstract, Participants and Methods. measured study. Licence: CC BY (version not stated). https://doi.org/10.3389/fpsyg.2026.2001694*

`gao-2026-drop-shot-occlusion`

### 264. Expert advantage in predicting the landing area

Expert players predict where a shuttle will land more accurately than novices, and the gap shows up in a simple laboratory task. In the study, 33 experts and 33 novices judged whether a return would land in the upper or lower region after seeing only sound or only video of the stroke. Experts were more accurate overall, but reaction time did not differ between the groups.

Sound alone gave higher accuracy than video alone, but answers took longer. The task used button presses on clips rather than real returns, and the study had no combined sight and sound condition. The findings should not be applied directly to anticipation in actual play.

*Lan S, Shi X, Gao Y, Zhou G, Yang Z, Wang C, Mao Y, Wang X, Cao J, Yang H (Senlin Lan et al.), Badminton Players' Expert Advantage in Anticipation Based on Visual and Auditory Cues: Evidence from the Drift Diffusion Model (2026), section Abstract, Methods and Discussion limitations. measured study. Licence: CC BY 4.0. https://doi.org/10.3390/bs16071203*

`lan-2026-expert-landing-anticipation`

### 265. Hearing the hit helps smash returns

Removing sound made skilled players worse at returning smashes in a field test. Thirty skilled players were tested with normal sound and with earplugs plus noise-canceling headphones. With sound blocked, their stroke scores fell and they failed more often, while reaction time in the predictable-shot task did not change.

When the depth and direction of the shot were unknown, blocking sound slowed the reaction and shortened the fixations on the shuttle. Eye tracking was available for only 26 of the thirty players, so the eye-movement result rests on a smaller group.

*Wang Xiaoting, Zhang Bin, Ren Pengfei, Li Ruiyuan, Auditory deprivation impairs badminton players' stroke and anticipatory performance: a field experimental study (2026), section Results and Methods. measured study. Licence: CC BY 4.0. https://pmc.ncbi.nlm.nih.gov/articles/PMC13823448/*

`wang-2026-auditory-smash-return`

## Warm-up, strength, load and health (group B)

### 266. Shoulder strength and smash speed in young players

In competitive under-11 badminton players, only the shoulder strength measures stayed linked to smash speed after adjustment. In a study of twenty-four players (12 males and 12 females, mean age 10 years), shoulder extension, shoulder flexion, and shoulder external and internal rotation strength remained linked to shuttlecock speed after adjusting for sex and upper-limb length. Elbow and wrist strength did not stay linked once sex and upper-limb length were taken into account.

The cross-sectional design shows an association, not that shoulder training raises smash speed. The authors describe the findings as exploratory and say larger, adequately powered studies are needed.

*Yalcin Aydin et al., Associations Between Segmental Upper-Extremity Isometric Strength and Shuttlecock Velocity in Young Badminton Players (2026), section Abstract and section Results. measured study. Licence: CC BY (version not stated). https://doi.org/10.3390/jfmk11030360*

`aydin-2026-shoulder-strength-smash-youth`

### 267. Resistance warm-up speeds early change of direction, not smash speed

Before a match, a warm-up with resistance on sport-specific plyometric moves may make your first change of direction sprints faster. In a study of fourteen national squad players, each player completed a bodyweight warm-up, a warm-up with weighted wearable resistance, and a warm-up with a resistance band, in random order, before a simulated match. Change of direction speed at the first test was faster after either resistance warm-up than after the bodyweight warm-up. The early gap was gone at the later test points.

Smash speed was faster at all four exercise blocks than at baseline under every warm-up type, but the warm-up type made no difference to smash speed. The authors suggest that resistance on plyometric moves may induce post-activation performance enhancement (PAPE), a short-term rise in muscle power after a conditioning activity, for change of direction speed but not for smash speed. The players were well trained, and the test was a controlled match simulation, so the study does not show that these warm-ups raise smash speed in real matches.

*Chua MT et al., Effectiveness of On-Court Resistive Warm-Ups on Change of Direction Speed and Smash Velocity during a Simulated Badminton Match Play in Well-Trained Players (2021), section Abstract and section 3 Results. measured study. Licence: CC BY 4.0. https://doi.org/10.3390/jfmk6040081*

`chua-2021-warmup-resistance-smash`

### 268. Core stability training and badminton performance

A systematic review and meta-analysis of core training for badminton players covered 13 studies. Its authors concluded that core stability training had a positive effect on muscle strength, stability, balance and some in-court skills. The front-court net lift result came from three studies, and the back-court height result also came from three studies.

Sample sizes in core training trials are relatively small, so these benefits need cautious reading.

*Ma et al., Effect of core strength training on the badminton player's performance: A systematic review & meta-analysis (2024), section Abstract and section Results. review. Licence: CC BY 4.0. https://doi.org/10.1371/journal.pone.0305116*

`ma-2024-core-training-meta`

### 269. Upper-limb plyometrics and smash speed in young players

For young badminton players, upper-limb plyometric exercise may help smash speed as well as arm power. In a randomized controlled trial of sixty-two male players aged 12 to 14, one group did generic upper-limb plyometric exercise and another did badminton-specific technical plyometrics. Each of those groups added one supervised session a week of 25 to 30 minutes, while a control group did no extra plyometric or strength sessions.

Both plyometric groups improved smash speed more than the control group did over six weeks. More mature players tended to gain more from the training. The evidence is a single trial in one age group, so the findings may not carry over to older or younger players.

*Yujie Shi et al., The role of maturation in upper-limb plyometric vs. technical plyometric training for youth badminton players (2026), section Abstract and section Methods. measured study. Licence: CC BY (version not stated). https://doi.org/10.3389/fphys.2026.1765643*

`shi-2026-upper-limb-plyometric-smash-youth`

### 270. Badminton injuries: mostly lower body, many from overuse

Across a systematic review of 19 studies in badminton, lower body injuries were the most frequent. Strains, sprains, tendinopathy and stress fractures were among the injury types reported. Overuse injuries made up 25 to 74 percent of injuries in the studies, and most injuries were mild or moderate.

The review authors said the risk of injury increases with a higher level of play and with a history of injury, but they described these risk factors as cautious findings because the studies varied widely. The injury rate was 1 to 4 injuries per 1000 hours, and elite-only studies tended to report the higher end. General advice, not from the review: if you have pain, stop playing and see a health professional.

*Brid Stepper, Anne Hecksteden, Hendrik Stagge, Oliver Faude, Donath, Systematic review on badminton injuries: incidence, characteristics and risk factors (2025), section Abstract and section Results. review. Licence: CC BY-NC 4.0. https://doi.org/10.1136/bmjsem-2024-002127*

`stepper-2025-badminton-injury-review`

### 271. Resistance training for badminton: what the review found

The systematic review of resistance training in competitive badminton players included 14 studies with 377 participants in total. Lower-limb resistance training had the strongest effects on jump performance, and core strength work was reported to enhance technical stability. Upper-limb training showed promising but limited gains in smash speed and accuracy, and only one study reported the smash speed gains.

Programs longer than 8 weeks did better than shorter ones in these studies. Most of the studies had relatively small samples, with a mean of 27 participants each, so the results should not be read as a proven training dose.

*Tao Wang, Yee Guan Ng, Saidon Amri, Tengku Fadilah Kamalden, Zhendong Gao, Effects of resistance training on performance in competitive badminton players: a systematic review (2025), section Abstract and section 3 Results. review. Licence: CC BY (version not stated). https://doi.org/10.3389/fphys.2025.1548869*

`wang-2025-resistance-training-review`

### 272. Fatigue lowers smash speed and accuracy

Under fatigue, the badminton forehand jump smash often gets worse. In a study of twenty-four national-level players, smash speed fell by 10.6% and accuracy by 46.1% from baseline to severe fatigue. The fatigue protocol combined vertical jumps, sprints and randomized target-hitting tasks, so players were tired physically and mentally at the same time.

At moderate and severe fatigue, the study found a significant negative correlation between smash speed and accuracy, which the authors call a speed-accuracy trade-off. The result is an association across the fatigue conditions, not proof that one causes the other.

*Bing Wang et al., Synergistic effects of physical-mental mixed fatigue on badminton forehand smash performance (2026), section Abstract and section Results. measured study. Licence: CC BY (version not stated). https://doi.org/10.1371/journal.pone.0337467*

`wang-2026-mixed-fatigue-smash`

### 273. Tiredness can hide what a player has learned

Be careful judging your swing when you are tired or nervous. Tiredness and nerves can make your technique look less well learned than it is. Look for a consistently high level over time instead.

*Badminton World Federation, BWF Coach Education Level 2 Coaching Manual (2013), section: stages of learning (motor learning and performance). teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-do-not-judge-swing-when-tired`

### 274. Rest between sets of shadow practice

When you practise a set of shadow swings or action phrases, rest between each set instead of going straight into the next one. Downey says this work needs a reasonable level of fitness, so he advises resting between sets, the same way interval training is done.

*Jake Downey, Excelling at Badminton (1993), section: shadow badminton action phrases (near chapter 13 reference). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-rest-between-shadow-sets`

### 275. Sore shoulder after smashing: when to get help

If your shoulder hurts after smashing, the NHS advice is not to do things that seem to make it worse, but not to stop using the shoulder completely either. Keep moving it gently. See a doctor if the pain is getting worse, has not improved after 2 weeks, or makes it very hard to move your arm or shoulder.

Get urgent medical help if the pain is sudden or very bad, started after an injury or fall, or is severe in both shoulders. Also get urgent help if you cannot move your arm, it has changed shape or is badly swollen, it is hot or cold to touch, you have lost feeling or have pins and needles that do not go away, or you feel feverish or unwell. In the UK that means an urgent GP appointment or NHS 111. This is general health information, not a diagnosis.

*NHS website (no named author), Shoulder pain (2026), section: When to get medical help (see a GP if / urgent advice) and Causes of shoulder pain. teaching material. Licence: all rights reserved. https://www.nhs.uk/symptoms/shoulder-pain/*

`nhs-2026-shoulder-pain-when-to-get-help`

### 276. Pain on the outside of the elbow after playing

If the outside of your elbow hurts after playing, it may be tennis elbow, which activities like racket sports can cause. It may be worse when you grip something or move your wrist. The NHS advice is to avoid or reduce the activities that make it worse; it usually gets better after resting the arm for a few weeks, but it can sometimes last longer.

See a doctor if it still hurts after at least 2 weeks of rest and self-care. This is general health information, not a diagnosis.

*NHS website (no named author), Tennis elbow (2026), section: Symptoms of tennis elbow, See a GP if, Causes and Treatments. teaching material. Licence: all rights reserved. https://www.nhs.uk/conditions/tennis-elbow/*

`nhs-2026-tennis-elbow`

### 277. Hard effort at the hit, lighter preparation

Save your hardest effort for the moment you hit the shuttle, and keep the preparation and follow-through lighter. Many players use the same strength through the whole stroke. Jake Downey writes that the muscles then have no chance to relax, and the player tires very quickly.

*Jake Downey, Better Badminton for All (1969), p 78 (PDF page 78 of the scan). expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-effort-through-stroke`

### 278. Relaxed grip to reduce tennis elbow

Keep your grip relaxed. The manual says gripping harder raises the chance of muscle strain and tennis elbow. Use a racket grip that is not slippery, and change it regularly. A slippery grip can make you squeeze the handle harder. Tennis elbow is an overuse problem that builds over time. If elbow pain does not settle, see a professionally qualified physiotherapist.

*Badminton World Federation, BWF Badminton Coach Education Coaches' Manual Level 1, Module 11: Performance Factor 6 - Lifestyle (2017), section 3 of the Module 11 safety list and section 4 (injury management), PDF pp 242-243. teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-l1-relaxed-grip-tennis-elbow`

### 279. Wrist and elbow overuse in young players

If your wrist or elbow keeps aching, look at your overhead load as well as your technique. In a 2026 scoping review of youth and adolescent players, wrist and elbow injuries were rare, and most were overuse injuries linked with repetitive smashing or overhead strokes. Older juniors had more overuse injuries, which the review says may be related to their cumulative training load, but a review of injury reports cannot show cause. If pain lasts, see a health professional.

*Payal Vasant Dhawale, Vishnu Vardhan, Sarath Babu, Ayyappan Jayavel, Injury epidemiology, patterns, and risk factors in youth and adolescent badminton players: a PRISMA-ScR-guided scoping review (2026), sections 3.2.4 and 3.4. review. Licence: CC BY 4.0. https://doi.org/10.3389/fspor.2026.1883485*

`dhawale-2026-youth-wrist-elbow-overuse`

### 280. Round-the-head or normal smash from the backhand corner

On a smash from your backhand corner, look at where you can stand before you choose the stroke. If you can get behind the shuttle and into a sideways hitting position, hit a normal smash cross-court. If you cannot get there, hit a round-the-head smash instead. The book presents these as training sequences to build smash power, strength and stamina.

*Jake Downey, Better Badminton for All (1969), p 131. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-round-the-head-or-normal-smash`

### 281. Round-the-head smash: side-on stance and balance

Round-the-head smashes ask a lot of your body. Practise them with your spine and shoulders turned side on to the shuttle, because that stance needs flexibility in the back and shoulders. Balance is hard to keep unless the whole body moves well. The round-the-head smash needs good footwork, balance and flexibility, so it is an important practice for balance and footwork.

*Jake Downey, Better Badminton for All (1969), p 144. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/BetterBadmintonForAll.pdf*

`downey-1969-round-the-head-side-on-balance`

### 282. One correction at a time

When you are correcting a stroke, work on one correction at a time. Trying to change several things at once only confuses you. Check each part of the stroke in turn to be sure each one is satisfactory, then repeat the process if the first change does not work. Expect to try several corrections before you find the right one, because even an experienced coach can misjudge a fault and have to start again.

*Jake Downey, Excelling at Badminton (Beyond the Basics series) (1993), section on analysing faults and making corrections. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-one-correction-at-a-time`

### 283. Stop when the warning signs show

Stop a smash session when your arm or body shows that you are getting too tired, rather than carrying on. Excessive repeated strokes in practice and training, with the early warning signs ignored, is one cause of overload injury. Rest is part of training because you need it to recover fully before you work again. Without it, you get progressively more tired and risk injury.

*Jake Downey, Excelling at Badminton (Beyond the Basics series) (1993), section 'Injuries and How You Can Try to Prevent Them' and section on rest. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-overload-warning-signs`

### 284. Shadow badminton in 30 to 60 second bursts

Practise shadow badminton, moving through your strokes and footwork with no shuttle, in bursts of 30 to 60 seconds at a medium pace. Take your time and focus on the quality of each movement. Use soft feet throughout, and vary the emphasis, such as posture and balance, or the lunge and recovery. The book does not give a number of sessions per week or a total time, so it cannot say how often to do it.

*Jake Downey, Excelling at Badminton (Beyond the Basics series) (1993), section 'Shadow Badminton Exercises'. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-shadow-badminton-duration`

### 285. Tiredness and the standard of your strokes

If a multi-feed session with too little rest has left you very tired, stop and tell your coach, because this kind of work is linked with a lower standard of technical skill. Continuous chase-and-get-back rallies with inadequate rest can leave you excessively tired, and in the book's view tiredness lowers the standard of your technical skill. The book states this as coaching opinion, and it does not measure swing quality or accuracy.

*Jake Downey, Excelling at Badminton (Beyond the Basics series) (1993), section on fitness training and injury, fitness chapter. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/ExcellingAtBadminton.pdf*

`downey-1993-tiredness-and-technical-standard`

### 286. Handle size and grip tension

Hold the racket with a gentle but firm grip, and choose a handle your hand can hold without clenching. A handle that is too small makes you clench your fingers hard, and that tension runs up the forearm to the elbow. The authors also say a tight hold limits the wrist flick they teach. The book says mis-hit shocks can cause tennis elbow, but this is the authors' opinion and was not measured.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), section on choosing a racket, paragraph on touch. expert opinion. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-handle-size-and-clenching`

### 287. Round-the-head: chase back and bend into the overhead

When a shuttle falls into your backhand corner, chase back with light, rapid chasse steps, aiming to finish behind it and in line with its fall. Then bend your back and angle the racket so you can play a forehand overhead stroke from the backhand side. Keep your eyes on the shuttle until it reaches your strings. The round-the-head stroke is this forehand overhead, played with the shuttle falling on your backhand side.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), pp 27-28. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-round-the-head-backhand-corner`

### 288. Round-the-head or backhand overhead

On a high shot to your backhand side, use the round-the-head forehand overhead if you can get to the shuttle in time. Use a backhand overhead only when that is not possible, and then let the shuttle drop a little before you hit it upwards. The backhand overhead needs precise timing and strength, and the book says beginners, novices and children should not use it. While you are learning, lean on the round-the-head shot, and add the backhand overhead to your game later.

*Judy Hashman and C. M. Jones, Beginning Badminton (1977), pp 51-53. teaching material. Licence: all rights reserved. https://worldbadminton.com/books/documents/beginningbadminton_hashman.pdf*

`hashman-1977-round-the-head-or-backhand`

## Equipment, filming and measurement (group B)

### 289. Swingweight and smash speed

A heavier swingweight does not automatically add shuttle speed on the smash. In a laboratory test, 20 experienced players hit forehand smashes with five rackets that differed in swingweight. Racket head speed fell as swingweight rose, but the shuttle was not hit any slower on average.

Towler and colleagues suggest that players may tune their contact point toward a feel they prefer. The players were of regional standard and the group was small, so the result describes average behaviour in that group, not a racket choice for any one player.

*Towler H, Mitchell SR, King MA, Effects of racket moment of inertia on racket head speed, impact location and shuttlecock speed during the badminton smash (2023), section Results and Conclusions. measured study. Licence: CC BY 4.0. https://doi.org/10.1038/s41598-023-37108-x*

`towler-2023-swingweight-smash`

### 290. Balance work inside the warm-up

Put one-leg leg swings and lunges into your warm-up as balance work. Stand on one foot with your hands on hips, and swing the other leg straight backwards and forwards, starting low and slow.

The manual says balance work in the warm-up may help injury prevention by activating the proprioceptive system. Do the static one-leg work before the dynamic jumping balances, which are more intense.

*Badminton World Federation, Badminton Coach Education Coaches Manual Level 2, Module 8: Performance Factor 4, Physical (Balance) (2013), pp 126 (PDF page 151). teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-level2-balance-in-warmup`

### 291. Load for growing players

In children who are still growing, avoid too many repeats of the same jump or lunge in one session. Build training load in small, planned steps.

The manual says growth end-plates are made up of cartilage, which is softer than the bone on either side. The manual advises avoiding excessive repetition to prevent potential damage to them, and training on sprung or cushioned floors where possible.

*Badminton World Federation, Badminton Coach Education Coaches Manual Level 2, Module 8: Performance Factor 4, Physical (Skeletal development) (2013), pp 99 (PDF page 124). teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-level2-growth-plate-load-children`

### 292. Hold static stretches long enough

Hold each static stretch for at least fifteen to twenty seconds, and thirty seconds to a minute works better. Stretch until you feel the stretch but not pain, and breathe slowly, because relaxation helps you stretch effectively.

Do dedicated flexibility work after a short aerobic warm-up, or as part of the cool-down after hard training or match play.

*Badminton World Federation, Badminton Coach Education Coaches Manual Level 2, Module 8: Performance Factor 4, Physical (Flexibility) (2013), pp 138 (PDF page 163). teaching material. Licence: all rights reserved. https://development.bwfbadminton.com/wp-content/uploads/2016/08/BWF_Coach_Manual_Level_2_English.pdf*

`bwf-2013-level2-static-stretch-hold`

### 293. Cool down after hard play

After hard play, finish with five to fifteen minutes of steady aerobic movement that gradually eases off in intensity. Then hold each static stretch for fifteen to thirty seconds.

Static stretching helps muscles return to their normal resting length. The manual says that muscles left short over time can impair technique and raise the chance of injury, so keep stretching as a routine part of the cool-down.

*Badminton World Federation, Badminton Coach Education Coaches Manual Level 1, Module 9: Performance Factor 4, Physical (Cool-down) (2017), pp 194-195 (PDF pages 225-226). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-cooldown-aerobic-then-stretch`

### 294. Knock-up for the event

Design your knock-up around the event you play. For singles, hit across the whole court so you practise every area you may reach in a match. For doubles, include more hitting off the body and serve and return practice.

Before training, include elements of the main session in the knock-up, so the coach can see how each player performs the skill. Match-play knock-ups should practise the strokes and movements needed to succeed in that event.

*Badminton World Federation, Badminton Coach Education Coaches Manual Level 1, Module 9: Performance Factor 4, Physical (Knock-up) (2017), pp 193 (PDF page 224). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-knockup-match-strokes`

### 295. Mobility before hitting

Before overhead practice, do trunk twists with the racket held out in front in both hands and a wide stance. Keep your hips facing forwards and rotate your upper body to the left, then to the right. Focus on control first, and only increase speed and range once the movement feels controlled. Add lunges with one foot well in front and side leg swings, so the legs warm up as well.

*Badminton World Federation, Badminton Coach Education Coaches Manual Level 1, Module 9: Performance Factor 4, Physical (Mobility exercises) (2017), pp 187-188 (PDF pages 218-219). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-mobility-trunk-twists-before-hitting`

### 296. Start with pulse raising

Start every session with three to ten minutes of pulse raising, such as running forwards and backwards on the court while facing the net. The aim is to take you from rest to the state you need for the main work. Keep each movement rhythmical and focus on skimming across the ground.

A warm hall needs less pulse raising, so this stage can be shorter there.

*Badminton World Federation, Badminton Coach Education Coaches Manual Level 1, Module 9: Performance Factor 4, Physical (Warm-up) (2017), pp 185-186 (PDF pages 216-217). teaching material. Licence: all rights reserved. https://badminton.lv/faili/bwf_coach_education_coaches_manual_l1-2nd-edition-midres.pdf*

`bwf-2017-warmup-pulse-raise-first`

### 297. Phone distance and frame rate

Place the phone about three metres from the player, with the whole body in the frame. The study that tested single-phone pose tracking did this and recorded at 30 frames per second.

The authors say 30 frames per second may not capture very fast movements such as impact, so use a higher frame rate for smashes if your phone offers one. The study covered treadmill walking, sit-to-stand and trunk bending rather than badminton, and its largest typical error, in knee bend, was 10.98 degrees.

*Pratapneni Aniket, Halvorson Ryan, Silvestros Pavlos, Harris Nicholas, Bailey Jeanie F, Validating Single-Camera Pose Estimation Against Multi-Camera Motion Capture for Accessible Biomechanical Assessment (2026), section Methods and Discussion. measured study. Licence: CC BY 4.0. https://doi.org/10.1109/access.2026.3687207*

`pratapneni-2026-phone-distance-frame-rate`

## Group C: suggested to leave out

Accurate as far as checked, but weak, about another sport, or with nothing for a player to do.

### 298. Arm not straightened when smashing

When you smash, straighten the hitting arm as the racket meets the shuttle. In one Indonesian school group, some players hit with the arm not straight, and shuttles often went into the net or out of court. The authors say a coach's correction during smash drills can fix this. It was a general observation before the study began, not a measurement.

**Why leave it out:** a passing observation of one school group, not a measurement, and it pushes better passages out of the smash tips.

*M. Alawi Sani, R. Hariyo Padmoyo, Bayu Purwo Adhi, Pengaruh Latihan Drilling Smash terhadap Ketepatan Smash Badminton pada Siswa MTs NW Lenek 1 (2026), pp. 368-369. measured study. Licence: CC BY-SA 4.0 (as printed in the article). https://ejurnal.ung.ac.id/index.php/tominisports/article/view/42603*

`sani-2026-smash-arm-not-straight`

### 299. Previous sports experience and clear faults

In a study of 64 Japanese university students, three experienced raters scored each overhead clear with a movement-score table. Players with tennis or volleyball experience scored higher, which suggests that similar whole-body throwing and striking movements carry over to the clear. Among women with no sports background, the most common fault was too little elbow lag, so the elbow did not come forward after the shoulder. The result is an association from one study, not proof that a particular training method works better.

**Why leave it out:** about previous sports, no fix given.

*Yuko Ochi, Keisuke Arimura, Masahiro Hidaka, Yukihiro Goto, スポーツ経験の違いがバドミントンの打動作に及ぼす影響―オーバーヘッドストローク練習のための基礎的資料として― (2021), pp. 379-380. measured study. Licence: not stated. https://shitennojiuniversity.repo.nii.ac.jp/record/368/files/Daigaku69-20.pdf*

`ochi-2021-clear-experience-faults`

### 300. Forearm and trunk muscles together at impact

In the badminton smash, the advanced players in one comparison showed an extra muscle pattern at impact. Seven advanced players who had played for more than 7 years were compared with six novices who had played for less than 3 years. In the advanced group, the internal oblique and transversus abdominis muscles of the trunk worked together with the forearm muscles around contact.

The authors read this as a firm grip on the racket before impact, which matches coaching advice to tighten the grip at contact. The study was preliminary, the sample was small, and the shuttle flight was not controlled. So the pattern does not show that copying it would improve a smash.

**Why leave it out:** muscle signals, no action for the player.

*Naoto Matsunaga, Koji Kaneoka, Comparison of Modular Control during Smash Shot between Advanced and Beginner Badminton Players (2018), sections Materials and Methods, Results and Discussion. measured study. Licence: CC BY 4.0. https://doi.org/10.1155/2018/6592357*

`matsunaga-2018-smash-impact-coactivation`

### 301. Outside-focus cue for overhead throwing

When you throw overhead, give your attention to an effect outside your body rather than to the movement of your arm. In a study of twenty-four novice javelin throwers (twelve men and twelve women, undergraduate students), throws went farther with an external focus than with an internal focus: 16.51 m against 15.62 m, averaged across vision conditions. The internal focus gave the shortest throws of the three instructions tested.

Holistic focus, on the overall feel and flow of the movement, also gave longer throws than internal focus. The study tested novices throwing a javelin, so it has not been shown for badminton or for experienced players. The result is a starting point to test with your own players, not a proven training method.

**Why leave it out:** about javelin throwing.

*Ayoub Asadi; Somayeh Bahrami; Mostafa Bahrami; Esmaeel Saemi, Acute Effects of External, Internal, and Holistic Attentional Focus on Javelin-Throwing Performance in Novices: The Role of Visual Information (2026), section 2.1 (Participants), section 3.1 (Javelin-throwing performance) and section 4 (Discussion). measured study. Licence: CC BY (version not stated). https://doi.org/10.3390/jfmk11030329*

`asadi-2026-javelin-external-focus`

### 302. Non-throwing arm in overarm throws

In overarm throwing, watch the non-throwing arm during the throw, not only the throwing hand. In a study of 13-year-old pupils, skilled throwers had double the number of coordinated movement sequences in the non-throwing arm than less skilled throwers. The analysis split the cohort into four quartiles of 36 students each by ball release speed. Overarm throwing is not a racket stroke, so this has not been shown for badminton.

Only one movement sequence was significant and critical, and it involved the non-throwing arm. Almost half of the sequences in the throwing arm ran in a distal to proximal order, so the textbook order from the trunk outwards did not hold for every segment. The sample was one school group of about 13-year-olds, so the result describes that age group and does not test any training.

**Why leave it out:** about throwing a baseball, 13-year-olds.

*Allan Chak Lun Fu; Stephen Paul Cobley; Ross Howard Sanders, Segmental sequencing of the upper body segments in unconstrained maximum overarm throws: An implication for coaching (2022), section 3 (Results) and section 4 (Discussion). measured study. Licence: CC BY-NC-ND 4.0. https://doi.org/10.1111/sms.14233*

`fu-2022-overarm-throw-non-throwing-arm`

### 303. Throwing speed under fatigue in handball

Tiredness may slow a throw, but the evidence from handball is mixed. A systematic review and meta-analysis found a small-to-moderate drop in throwing speed under fatigue, but it was not statistically significant and it varied markedly between studies. The review included 10 studies of handball players, with sample sizes from 8 players in a simulated match-play crossover study to 30 elite female players. Handball has not been shown to transfer to badminton, so use this as a pattern for handball players.

The fatigue methods also differed, from whole-body protocols to handball-specific or localised upper-limb fatigue. Only the two studies that tired the throwing arm or shoulder itself gave a significant drop; the eight whole-body or match-like studies did not. The results depend on how the players were fatigued, so a coach should not read one fatigue protocol as the answer for every throw.

**Why leave it out:** about handball, overall result not significant.

*Hadjisavvas et al., The Effect of Fatigue on Throwing Performance in Handball Players: Systematic Review with Meta-Analysis (2026), section 3.2 (Characteristics of included studies) and section 3 (Results). review. Licence: CC BY (version not stated). https://doi.org/10.3390/jfmk11020191*

`hadjisavvas-2026-handball-fatigue-throwing`

### 304. Serve speed late in a long tennis match

In tennis, the serve was slower late in a long match than at the start, so check your serve speed late in a long session as well as early. Eight right-handed male tennis players rated 3 to 4 on the International Tennis Number scale were measured before and after a match of about three hours. Their ball speed fell from 45.6 to 43.8 metres per second, a significant reduction. Tennis has not been shown to match badminton here, so use this as a pattern to watch for, not a rule.

Maximal back-knee bend was already smaller at the 90-minute mark than at the start, and over the match shoulder internal rotation speed fell by 7.5 percent. Elbow and wrist speeds also dropped, so fatigue changed several joints at once. The sample was eight players in one three-hour match, so the result describes these players and does not show what a club player's serve will do after practice.

**Why leave it out:** about tennis, 8 players.

*Caroline Martin; Benoit Bideau; Paul Delamarche; Richard Kulpa, Influence of a Prolonged Tennis Match Play on Serve Biomechanics (2016), section 2 (Materials and Methods) and section 3 (Results). measured study. Licence: CC BY (version not stated). https://doi.org/10.1371/journal.pone.0159979*

`martin-2016-tennis-serve-long-match`

### 305. Pelvis slowing and trunk speed in baseball pitching

In baseball pitching, faster pitchers slowed the pelvis more sharply before release, and their trunk sped up more relative to it. In a study of thirty-five healthy high school pitchers, the faster group had greater pelvis deceleration and greater trunk-on-pelvis acceleration from foot contact to ball release than the slower group. Pitching has not been shown for badminton, so treat this as a pattern from a different throw.

Across the group, trunk-on-pelvis acceleration was moderately correlated with ball velocity. Trunk and pelvis separation did not differ between the faster and slower groups. The pitchers were measured as part of routine preseason fitness evaluations, so these are associations from one testing point, not proof that training a sharper pelvis stop adds speed.

**Why leave it out:** about baseball pitching.

*Karl F. Orishimo; Zachary Amster; Ian J. Kremenic; Nicholas Serio; Malachy P. McHugh, Releasing the Spring: The Association Between Trunk-on-Pelvis Acceleration and Ball Velocity in Baseball Pitching (2026), section 3 (Results) and section 2 (Methods). measured study. Licence: CC BY (version not stated). https://doi.org/10.3390/sports14100424*

`orishimo-2026-baseball-pelvis-trunk-acceleration`

### 306. Segment order in an overhead throw with shoulder symptoms

In an overhead throw, watch the order in which the body segments reach their top speed, not only how fast the ball goes. In 36 male throwers from baseball, cricket and handball, the order of peak speeds was the same in throwers with and without a past shoulder injury. Overhead throwing has not been shown for badminton, so treat this as a throwing result.

In throwers without shoulder symptoms, elbow extension and shoulder flexion peaked at the same moment. In throwers with shoulder symptoms, these two peaks came one after the other. The authors suggest that these throwers raised their shoulder internal rotation speed to make up for lower speed in the segments closer to the trunk. The comparison covers two groups, so it does not show that the injury caused the change.

**Why leave it out:** about throwing sports.

*Liam P Owens; Ginny Coyles; Omid Khaiyat, Alterations to the Kinetic Chain Sequence After a Shoulder Injury in Throwing Athletes (2024), section Methods, section Results and section Discussion. measured study. Licence: CC BY 4.0. https://doi.org/10.1177/23259671241288889*

`owens-2024-throwing-sequence-shoulder-symptoms`

### 307. Elbow speed in the overhead power stroke comes with the body turn

For power in an overhead hit, turn the hips, trunk and shoulder rather than pushing with the arm alone. In a small Japanese study from 1985, the authors judged that fast elbow straightening came mainly from that body turn, not from deliberately tensing the arm.

Five male college players hit the stroke normally, without a step, and with parts of the body held still. Within each player, the versions with faster elbow straightening also sent the shuttle faster (average correlation 0.980). The test conditions were artificial and the group was tiny, so this shows a link, and it does not say how straight the elbow should be at contact.

**Why leave it out:** five players, 1985.

*Hiroh Yamamoto, Shuhji Katsuda, Tetsu Nakamura, Tetsuji Nakatani, Biomechanical Analysis of Overhead Power Stroke in Badminton (バドミントンにおけるオーバーヘッドストロークの基礎的研究) (1985), p 303 (abstract); p 307 (discussion). measured study. Licence: not stated. http://hdl.handle.net/2297/23470*

`yamamoto-1985-elbow-speed-from-body-turn`

### 308. Build shoulder strength for smash power

For a more powerful overhead hit, the authors of a small 1985 study advise working on shoulder strength and flexibility more than on step movement. They reached this from five university players, whose forearm and hand supplied the largest share of shuttle speed, at 43.5%, while the shoulder supplied 20.2%. The shares were estimated by holding parts of the body still, in only five players, so they are a direction for coaches to test, not a training target.

**Why leave it out:** five players, 1985.

*Hiroh Yamamoto, Shuhji Katsuda, Tetsu Nakamura, Tetsuji Nakatani, Biomechanical Analysis of Overhead Power Stroke in Badminton (バドミントンにおけるオーバーヘッドストロークの基礎的研究) (1985), p 303 (abstract). measured study. Licence: not stated. http://hdl.handle.net/2297/23470*

`yamamoto-1985-smash-shoulder-strength-over-steps`

### 309. Imagine the long serve from inside

In practice, picture the long serve from inside your own body, feeling the shoulder and arm move, rather than watching yourself from the outside. Mix imagined serves with real ones, for example 10 imagined and 20 real serves in each session. In a study of 42 novice women, the groups that imagined the serve from the inside did better on retention and transfer tests than the groups that imagined it from a third-person view. Retention was tested 48 hours after the last practice session. The best group also heard a sound made from a skilled player's shoulder movement while imagining, although the authors recorded only the serve scores and not the movement itself. Treat it as an early result for novices on one shot, not a proven method.

**Why leave it out:** novices on one serve, early result.

*Parimi F, Abdoli B, Ramezanzade H, Aghdaei M, The Effect of Internal and external imagery on learning badminton long serve skill: The role of visual and audiovisual imagery (2024), section 2 (Research method), section 4 and section 5 (Research findings), section 6 (Discussion). measured study. Licence: CC BY 4.0. https://doi.org/10.1371/journal.pone.0309473*

`parimi-2024-long-serve-imagery`

### 310. Practise reading deception on blurred clips

To sharpen your reading of deceptive shots, practise on blurred clips, then judge the landing spot from normal video. Blurring removes the fine detail that a player can use to hide the direction of a shot, so you learn to rely on the basic body movement instead. In a study of 36 novice players, the group that trained on low-detail clips scored better overall than the group that trained on normal clips, and kept its gain at a one-week retention test. The group effect was significant, but the group-by-time interaction was only borderline. The players had about 1.3 years of experience and trained only on non-deceptive shots, so the method still needs testing with your own players before you rely on it.

**Why leave it out:** borderline result, hard to act on.

*Ryu D, Abernethy B, Park SH, Mann DL, The Perception of Deceptive Information Can Be Enhanced by Training That Removes Superficial Visual Information (2018), section 2 (Methods) and section 4 (Discussion). measured study. Licence: CC BY 4.0. https://doi.org/10.3389/fpsyg.2018.01132*

`ryu-2018-blurred-clip-deception`

### 311. Leg movement in the backcourt forehand clear: novice and experienced players

In backcourt forehand clears, novice players moved their hips, thighs and calves through larger ranges of motion than experienced players. Novices had under two years of play, and experienced players had over five years of competitive experience. Each of the 45 players hit five clears while sensors on the foot, calf, thigh, hip, shoulder, upper arm and forearm recorded acceleration. The sensors measured linear acceleration only, so the study does not account for rotation. Treat the result as a pattern in one lab group, not as a training target.

**Why leave it out:** describes a difference, gives no action.

*Huang Hui, Guo Zhenxiang, Zhao Minchen, Liu Meng, Dai Jin, Differences in backcourt forehand clear stroke between novice players and experienced badminton players: based on body segment acceleration data (2025), section Results and section Discussion (abstract and body). measured study. Licence: CC BY-NC-ND 4.0. https://doi.org/10.1186/s13102-025-01163-w*

`huang-2025-clear-novice-legs`

### 312. Knee bend in the backcourt forehand clear: what a lab study shows

A laboratory study of backcourt forehand clears does not give you a knee angle to copy. Ten professional players and ten amateur players bent their knees in a similar pattern during the stance phase of the clear. The amateurs showed a lower peak knee abduction angle, which means their knee moved less outward. Motion capture compared two groups, so the result shows differences between them, not a cause. A knee angle that differs between groups does not prove that a certain knee bend improves your clear.

**Why leave it out:** says there is no knee angle to copy.

*Zhao Xiaoxue, Li Shudong, A Biomechanical Analysis of Lower Limb Movement on the Backcourt Forehand Clear Stroke among Badminton Players of Different Levels (2019), section 3 Results and section 4 Discussion. measured study. Licence: CC BY (version not stated). https://doi.org/10.1155/2019/7048345*

`zhao-2019-clear-knee-flexion`

### 313. Fatigue changes where novices look in a game

Physical fatigue changed where novice players looked during a real badminton game, but it did not change how well they played. Nineteen novice players wore eye-tracking glasses while playing two sets, once before and once after a tiring task. After fatigue, they made more fixations on the shuttlecock and on the empty area after the opponent's stroke.

Points won or lost and successful strokes were not affected by fatigue. Successful strokes were related to long fixations and many fixations on the shuttlecock, the racket and the opponent's upper body. Because every player was a beginner, the gaze pattern may differ in experienced players.

**Why leave it out:** weak evidence, no action for the player.

*Loiseau-Taupin M, Ruffault A, Slawinski J, Delabarre L, Bayle D, Effects of Acute Physical Fatigue on Gaze Behavior and Performance During a Badminton Game (2021), section Abstract and Results. measured study. Licence: CC BY 4.0. https://doi.org/10.3389/fspor.2021.725625*

`loiseau-taupin-2021-fatigue-gaze`

### 314. Shoulder external rotation strength and shoulder joint space

In seven national elite badminton players without shoulder symptoms, shoulder external rotation strength was closely linked to a measure of shoulder space called acromio-humeral distance, taken by ultrasound, on the dominant side. The authors attribute this to supraspinatus tendon and muscle enlargement (hypertrophy) from sport-specific adaptation, and they call the study preliminary.

The authors suggest that strengthening the shoulder external rotators could reduce the risk of shoulder injury, but a study of seven players cannot show that this prevents injury. General advice, not from the study: if your shoulder hurts, stop overhead practice and see a health professional.

**Why leave it out:** seven players, about joint anatomy.

*Simon Vadstrup Schmidt, Engelhardt, Cools, Magnusson, Couppé, Chapman, Acromio-Humeral Distance Is Associated with Shoulder External Strength in National Elite Badminton Players-A Preliminary Study (2021), section Abstract. measured study. Licence: CC BY (version not stated). https://doi.org/10.3390/sports9040048*

`schmidt-2021-shoulder-external-rotation`

### 315. Out-of-plane error in 2D angles

In a side-on two-dimensional video, a limb turned well away from the camera plane looks shorter than it really is. A joint angle measured across that limb can look more extended than it really is.

The correction method in this technical note uses trigonometry and was written for locomotor studies of arboreal primates, not for badminton. Check whether it applies to a swing before using it on a player's clip.

**Why leave it out:** camera-angle error measured in primates, no player advice.

*Stevens NJ, Schmitt DO, Cole TM III, Chan LK, Technical Note: Out-of-Plane Angular Correction Based on a Trigonometric Function for Use in Two-Dimensional Kinematic Studies (2006), section Abstract. expert opinion. Licence: not stated. https://doi.org/10.1002/ajpa.20359*

`stevens-2006-out-of-plane-angles`

### 316. String tension and shuttle speed on a machine

Changing string tension changed shuttle speed in a shooting-machine test. Suwannachote and colleagues report a change of up to an average of 10% in shuttle speed across the tension levels they tested.

The authors conclude that raising the tension could also make the string less elastic, by up to an average of 15%. The elasticity figures come from a racquet frame hit by a machine at set points, not from players, so they show the direction and size of the effect in that test only.

**Why leave it out:** machine test, no player advice.

*Suwannachote N, Imjai T, Wattanapanich C, Kefyalew F, Garcia R, Aosai P, Experimental and Computer Simulation Studies on Badminton Racquet Strings (2023), section Conclusions. measured study. Licence: CC BY 4.0. https://doi.org/10.3390/s23135957*

`suwannachote-2023-racquet-strings`

### 317. Single-camera pose estimation error

A single camera behind the court gives pose-estimation joint angles that are too rough for precise measurement. In a recent study of six male players, filmed by a camera on a 4-metre tripod at the back of the court at 50 frames per second, the mean absolute error of joint angles was 17.00 to 36.28 degrees.

Tan and colleagues attribute these errors to the single-camera setup and to pose models that label body landmarks inconsistently. The camera view was a broadcast-style view from the back, not a side-on view, so these errors should not be taken as the accuracy of a side-on phone clip.

**Why leave it out:** about pose software, no player advice.

*Tan JQJ, Jadhav CD, Saravanan S, Guignard B, Komar J, Markerless pose estimation in badminton: Limited kinematic accuracy but opportunities for consistent pattern detection for in situ performance analysis (2026), section Abstract and Methods. measured study. Licence: CC BY 4.0. https://doi.org/10.1371/journal.pone.0362967*

`tan-2026-markerless-single-camera`

### 318. String tension and shuttle speed

Lower string tension gave faster shuttles in one test. Five rackets were strung at tension levels from 22 to 30, and each was hit ten times, with shuttle speed recorded by two high speed cameras.

The shots came from a machine that generates the same power each time, not from players, so the result does not show how a person would respond to a tension change. Vanasant and colleagues also note that the results do not account for players adjusting to a racket over time.

**Why leave it out:** machine test, no player advice.

*Vanasant T, Mingkhumlert S, Limroongreungrat W, The effect of string tension on shuttlecock velocity (not stated), section Method, Results and Conclusion. measured study. Licence: not stated. https://ojs.ub.uni-konstanz.de/cpa/article/view/5682/5173*

`vanasant-string-tension-machine`

### 319. Shoulder programme, pilot evidence

If you want stronger shoulder rotators for overhead play, add a shoulder programme with rotator cuff strengthening to your regular training. In a pilot study of amateur college players aged 18 to 30, eight weeks of rotator cuff resistance work raised the strength of the inward and outward shoulder rotators.

The study was a pilot, so its result is a first signal rather than proof. Its outcomes were strength, power, coordination and reaction time, so the link to injury prevention is the authors' suggestion.

**Why leave it out:** small pilot.

*Goyal Khushi, Ranji Keerthika, Deshpande Sagar, Kale Sachin, Effectiveness of 8 weeks Federation of International Football Association 11+ S Program on Upper Limb Strength, Power, Co-ordination and Reaction Time in Amateur Level Badminton Players: A Pilot Study (2026), section Methods and Results. measured study. Licence: CC BY-NC 4.0. https://doi.org/10.13107/jocr.2026.v16.i05.7350*

`goyal-2026-fifa-shoulder-rotators-pilot`

### 320. Pain in young players

If a young player feels pain during badminton, stop that drill and see a health professional. Pain is common at this age: sixty-nine percent of 366 children aged 7 to 12 reported at least one badminton-related pain in one survey.

The authors call body pain a possible early sign of a high-risk bone stress injury. The survey counted a pain rate of 3.06 per 1000 training hours, and as a cross-sectional study it cannot show what caused the pain.

**Why leave it out:** survey, no action for the player.

*Zhou Xiao et al., The Characteristics of Badminton-Related Pain in Pre-Adolescent and Adolescent Badminton Players (2023), section Results. measured study. Licence: CC BY 4.0. https://doi.org/10.3390/children10091501*

`zhou-2023-badminton-pain-children`
