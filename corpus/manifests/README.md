# Corpus manifests

Owner: Person 4. Store source metadata and rights records here.

`sources.json` indexes the English technique passages in `corpus/documents/`. The KNSU guides are CC BY-SA 4.0, so the translations are stored with attribution and the same license. The two MDPI studies are CC BY 4.0 and are stored as short attributed summaries. Each record has source version `en-1`, audience, skill level, body-region tags, and the original PDF page locator. Clear contact, clear recovery, drop, smash, and the high serve are separate records so a clear arm-extension query cannot retrieve smash, drop, or serve text.

## Added 2026-12-22, awaiting human review

These records were drafted by Claude and have `reviewer` `claude-draft`. Their `review_status` is `approved` only because the loader ignores anything else. **Person 4 or a coach still needs to check the translations and summaries against the originals**, then replace the reviewer name. To hold one back, set its `review_status` to anything other than `approved`.

| Records | Source | License | Covers |
|---|---|---|---|
| `knsu-loewen-2018-smash-contact`, `-preparation`, `-recovery` | [Löwen and Zander 2018, KNSU](https://files.knsu.de/spielsportarten/badminton/grundschlaege/th_einfuehrung_in_den_vorkopf_-_smash_-_planungsidee/th_einfuehrung_in_den_vorkopf_-_smash_-_planungsidee.pdf) | CC BY-SA 4.0 | Smash contact height, stretched arm, body turn, elbow lead, follow-through |
| `li-2023-smash-trunk-rotation` | [Li et al. 2023, Applied Sciences](https://doi.org/10.3390/app132212488) | CC BY 4.0 | Trunk rotation in novice and skilled players |
| `king-2020-smash-trunk-separation` | [King et al. 2020, Applied Sciences](https://doi.org/10.3390/app10041248) | CC BY 4.0 | Hip and shoulder separation in the jump smash |

Openly licensed parts of the swing guide, added the same day after the project owner approved adding them:

| Record | Source | License | Covers |
|---|---|---|---|
| `cejudo-2022-shoulder-pain` | Antonio Cejudo 2022 | CC BY 4.0 | Shoulder pain and shoulder range in young players |
| `edriss-2025-2d-limits` | Edriss 2025 | CC BY 4.0 | 2D pose tools and movement out of the picture plane |
| `fukushima-2024-pose-error` | Fukushima 2024 | CC BY 4.0 | How accurate pose estimation is against motion capture |
| `king-2020-elbow-at-contact` | Mark King 2020 | CC BY 4.0 | Elbow angle at contact in the jump smash |
| `king-2020-forward-swing-timing` | Mark King 2020 | CC BY 4.0 | Forward swing time and smash speed |
| `king-2020-shoulder-internal-rotation` | Mark King 2020 | CC BY 4.0 | Inward shoulder rotation at contact |
| `king-2020-wrist-speed` | Mark King 2020 | CC BY 4.0 | Wrist speed and wrist bend in the jump smash |
| `nedergaard-2025-scissor-kick-landing` | Niels Jensby Nedergaard 2025 | CC BY 4.0 | Calf muscles absorb most of the scissor-kick landing load |
| `ramasamy-2025-within-player-speed` | Yuvaraj Ramasamy 2025 | CC BY 4.0 | Why one elite player's smashes vary in speed |
| `yeap-2026-jump-height-contact` | Ming Wei Yeap 2026 | CC BY 4.0 | Higher jumps for the smash give a higher, steeper contact |
| `yeap-2026-landing` | Ming Wei Yeap 2026 | CC BY 4.0 | Landing after a higher jump smash |

Each document file carries the full citation and license link.

No openly licensed source was found for knee bend while loading, for either the smash or the clear, so that fault stays ungrounded in this open corpus.

## Private passages

Passages from sources that are not openly licensed do not belong in this folder, because the repository is public. They live in the git-ignored `data/private-corpus/` (`sources.json` plus `documents/`), and the compare service reads them as well when that folder exists. `test_corpus.py` still allows only CC BY and CC BY-SA here.

`content_hash` is the SHA-256 of the file with CRLF line endings.

## Training material

`training_tags` marks passages that can go into a training session. A record can have several, and a record without the field is not training material.

| Tag | Meaning |
|---|---|
| `drill` | An exercise to do on court, against a wall or without a shuttle |
| `plan` | How to arrange a session, a week or a season |
| `warmup` | Warm-up, knock-up and cool-down |
| `fitness` | Stamina, strength and agility |
| `method` | How to practise well: order, rest, feedback and when to stop |

Tag new training passages when you add them, and write a card in `data/private-corpus/drills.json` for each new exercise, or practice sessions will not use it. A passage that is only the steps of a drill also gets the fault tag `session_drill`, so Ask the coach leaves it out unless the question is about practising. Their shot is in `stroke_tags`, as for every other passage.

`excluded.json` lists sources that were reviewed and not copied: Waddell and Gowitzke 2000, the Zhou, Imai, and Ren clear paper, the Badminton England hitting sheet, Badminton Bible, and the BWF Level 2 coach manual. The 2026-12-22 search added Zhang et al. 2016, Cui et al. 2022 (openly licensed but not specific enough), the University of Georgia course and Leipzig handout (license not verifiable), sportunterricht.de, and the BASPO smash lesson. Those records have no text file and `review_status` `rejected`.

Original PDFs stay in gitignored `data/corpus-src/`. Do not commit them.
