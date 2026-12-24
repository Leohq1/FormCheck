"""Ask the coach: a typed question -> a direct answer with its sources, or "I don't know".

Each question takes one of these routes:

1. Pain or injury words: only NHS passages for the named joint, plus when to get help.
   Swing advice never appears here, and joints without an NHS passage get the help text alone.
2. Another sport, or shopping: declined, because word matching cannot tell "tennis serve"
   from "serve".
3. Everything else, with an AI key: the best passages are found by words (BM25) and by meaning
   (vectors), and Gemini writes an answer to the exact question from them. The closest prepared
   answers (``answers.json`` beside the manifest) go along as notes. The question, passages and
   notes go to Google.
4. Without a key, or if the AI fails: the closest prepared answer, then the passages themselves,
   then "no good source".

Questions are never logged. AI answers are kept in memory until the service stops, under a hash
of the question, so repeats are instant and do not use up the provider's rate limit.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter, OrderedDict
from dataclasses import dataclass
from datetime import date
from itertools import zip_longest
from pathlib import Path

import numpy as np

from formcheck_rag.manifest import SourceManifest, load_manifest

from formcheck_compare.answers import AnswerWriter, PreparedAnswer, PreparedAnswers
from formcheck_compare.meaning import MeaningModel
from formcheck_compare.schemas import AskPassage, AskResponse

MAX_QUESTION_CHARS = 300
MAX_PASSAGES = 3
MIN_COVERAGE = 0.5  # share of the question's weighted words the best passage must contain
MIN_RELATIVE_SCORE = 0.55  # drop passages far weaker than the best one
QUESTION_MATCH_WEIGHT = 1.0
TITLE_REPEAT = 3
SAME_SHOT, OTHER_SHOT = 1.4, 0.6  # score factors when the question names a shot
HEALTH_PUBLISHER = "NHS"
PREPARED_MATCH = 0.7  # clearly the same question
SURE_PREPARED_MATCH = 0.85  # shown even when the AI finds nothing in the passages
LOOSE_PREPARED_MATCH = 0.45  # fits well enough when no AI answer is available
OFF_COURT_MATCH = 0.68  # needed when a question has unknown words and nothing about badminton
RELATED_MATCH = 0.45
CLEAR_MATCH = 0.6  # below this the answer is shown as the closest one, not as an exact fit
MAX_RELATED = 3
MAX_REMEMBERED = 500
WRITER_PASSAGES = 12
COACH_NOTES = 2  # prepared answers the AI sees next to the passages

# ---- messages -------------------------------------------------------------------

INJURY_MESSAGE = (
    "This page can't assess pain or an injury, so it won't give swing advice here. "
    "Don't play through it, and see a doctor or physiotherapist if it is bad, "
    "getting worse or not settling."
)
URGENT_MESSAGE = (
    "Get urgent medical help if the pain is severe or came on suddenly, you can't move the "
    "joint or put weight on it, it has changed shape, it is numb, or you feel faint or unwell. "
    "For chest pain, trouble breathing or a serious head injury, call emergency services."
)
PREVENTION_HINT = "How should I warm up before playing?"
NO_SOURCE_MESSAGE = (
    "I don't have a good source for that. Try naming the shot or body part, "
    "such as “clear”, “grip” or “footwork”."
)
CLOSEST_MESSAGE = "I'm not sure this is what you meant, but it's the closest answer I have."
AI_BUSY_MESSAGE = (
    "The AI is busy, so this is my closest ready-made answer. Ask again in a minute for one "
    "about your exact question."
)
AI_BUSY_NO_ANSWER_MESSAGE = "The AI is busy right now. Please ask again in a minute."
PASSAGES_ONLY_MESSAGE = (
    "I don't have a written answer for that one, but these passages come closest."
)
OFF_TOPIC_MESSAGE = (
    "I only cover badminton technique and practice, so I don't have a good source for that."
)

# ---- routing --------------------------------------------------------------------

_JOINT = (
    r"(?:ankle|knee|elbow|wrist|shoulder|hip|neck|hand|finger|thumb|arm|forearm|leg|foot|feet|"
    r"toe|heel|calf|calves|shin|thigh|hamstring|groin|quad|muscle|ligament|bone|rib|"
    r"(?:my|lower|upper) back)s?"
)
# Always about health, whatever else the question says.
_INJURY = re.compile(
    r"\b(?:pain\w*|pian|hurt\w*|hurst|injur\w*|sore|soreness|ach(?:e|es|ed|ing|y)|sprain\w*|tend[io]n\w*|bruis\w*|"
    r"swollen|swell\w*|numb|numbness|tingl\w*|pins and needles|concuss\w*|dislocat\w*|fractur\w*|"
    r"cramps?|cramping|discomfort|inflam\w*|(?:tennis|golfers?) elbow|rotator cuff|"
    r"impinge\w*|shin splints?|acl|meniscus|achilles|plantar|arthrit\w*|blister\w*|bleed\w*|"
    r"dizz\w*|light ?headed|faint\w*|surgery|physio\w*|rehab\w*|ibuprofen|painkillers?|asthma|pregnan\w*|"
    r"operation|killing me|unwell|fever|flu|covid|nausea|vomit\w*|"
    r"heart (?:condition|problem|disease|attack)|tight chest|chest (?:is |feels )?tight\w*|breathless\w*|cant breathe|"
    r"doctor|hospital)\b"
)
# Only about health when a body part is named: "broken string" is not an injury.
_INJURY_WITH_JOINT = re.compile(
    r"\b(?:broke|broken|strain\w*|tear|tearing|tore|torn|(?:twisted|rolled|pulled) (?:my|an?|the|something)|popp(?:ed|ing)|pops|"
    r"snapped|(?:felt|heard) (?:a |something )?(?:pop|snap|crack)|crack(?:ed|s|ing)|click\w*|burn(?:s|ing)|tweaked|uncomfortable|(?:gives|giving|gave) (?:way|out)|buckl\w*|something wrong|not right with|lock(?:s|ed|ing) up|bother(?:s|ing|ed)|"
    r"twing\w*|jarred|jammed|puffy|seiz\w*|on fire|playing up|killing|shooting|jolt\w*|rolled|"
    r"trouble|barely|white|niggl\w*|spasm\w*|throb\w*|pinch\w*|landed (?:\w+ )?on my|fell|"
    r"(?:cant|cannot|unable to) (?:move|bend|lift|raise|use) my|braces?|bandage\w*|(?:tape|taping) my|"
    r"feels? (?:\w+ )?(?:weird|funny|wrong|off|bad)|"
    r"(?:is|are|feels?|felt|gets?|got|getting|goes|so|very|really) (?:\w+ )?(?:stiff|tender))\b"
)
_BAD_JOINT = re.compile(
    rf"\b(?:bad|dodgy|weak) {_JOINT}\b|"
    rf"\bmy {_JOINT} (?:is|are|feels?|gets?|has been) (?:\w+ )?(?:bad|weak|tight)\b|"
    # "wrong with my elbow position" is a technique question.
    rf"\bwrong with (?:my|the) {_JOINT}\b(?! (?:position|angle|action|movement|swing|height|turn))"
)
_ACUTE = re.compile(
    r"\b(?:broke|broken|fractur\w*|dislocat\w*|tore|torn|snapped|popped|concuss\w*|chest|"
    r"faint\w*|cant breathe|heart|bleed\w*)\b"
)
_PREVENTION = re.compile(
    r"\b(?:avoid|prevent\w*|warm ?up|stop getting|(?:dont|do not|not|without) (?:get|getting) )"
)
_HEAD_OR_EYE = re.compile(
    r"\b(?:hit|hurt|banged|bumped|knock|knocked|blow) (?:(?:in|on|to) )?(?:my|the) (?:head|eyes?|face)\b"
)
# Safety net for wording the lists miss: a first-person statement about a body part, with no
# question about technique in it ("my elbow has been odd since Sunday"), counts as health.
_FIRST_PERSON = re.compile(r"\b(?:my|i|ive|im)\b")
_TECHNIQUE = re.compile(
    r"\b(?:how|where|which|what do|what does|what drill|why does|why do|why is|do my|does the|should the|should i hit|"
    r"when should|racket|should my|should i (?!stop|rest|play|ice)|"
    r"swing\w*|positions?|angle|bend|bent|straight\w*|drops?|dropping|lead\w*|turn\w*|rotat\w*|"
    r"tired|tires|use|using|slide|slides|sliding|slipping|allowed|can i move my feet|contact|late|early|slow|fast\w*|technique|grip|snap|relax\w*|too (?:low|high|far|close|loose))\b"
)
# Joints with an NHS passage. Anything else gets the help text alone.
_HEALTH_JOINTS = {
    "wrist": re.compile(r"\bwrists?\b"),
    "shoulder": re.compile(r"\bshoulders?\b"),
    "elbow": re.compile(r"\belbows?\b"),
}
_OTHER_SPORT = re.compile(
    r"\b(?:tennis|squash|pickle ?ball|ping pong|volley ?ball|golf\w*|baseball|cricket|football|"
    r"soccer|basketball|rugby|hockey|padel|racquetball|chess|swim\w*|boxing)\b"
)
_BADMINTON = re.compile(r"\b(?:badminton|shuttle\w*|(?:play|playing) in \w+ shoes)\b")
# Not "serve", "drive" or "clear", which other questions use too: "how do I drive a car".
_COURT_WORDS = re.compile(
    r"\b(?:badminton|shuttle\w*|birdies?|rac(?:ket|quet)\w*|smash\w*|backhands?|forehands?|"
    r"overheads?|lunge\w*|footwork|singles|doubles|rall(?:y|ies)|opponents?|my \w*(?:serves?|clears?|"
    r"drops?|lifts?|drives?|shots?|swing|grip))\b"
)
# Results, prices, brands and bookings: never answered.
_NOT_COVERED = re.compile(
    r"\b(?:who (?:won|invented)|who (?:is|are|was|were) the (?:best|greatest|top|number|world)|"
    r"book(?:ing)? (?:a|my) \w+|rankings?|olympics?|price\w*|costs?|cheap\w*|brands?|"
    r"yonex|li ?ning|victor|poems?|jokes?|songs?)\b"
)
# Topics that need their own passages. Without any, the closest passage would mislead.
_NEEDS_TOPIC = (
    ("rules", re.compile(r"\b(?:rules?|scoring|umpires?|referees?)\b")),
    (
        "equipment",
        re.compile(
            r"\b(?:buy|buying|purchase|shoes?|(?:which|what|best|good) (?:badminton )?"
            r"rac(?:ket|quet)s?(?! (?:face|head|angle|position|speed)))\b"
        ),
    ),
)

# Rules and kit passages share words with technique ones ("stiff", "frame", "fault"), so a
# passage search returns them only for questions like these.
_ABOUT = {
    "rules": re.compile(
        r"\b(?:rules?|laws?|scor(?:e|es|ing)|points?|legal\w*|allowed|umpires?|lets?|lines?|"
        r"court size|dimensions?|net height|service order|who serves|intervals?|ends)\b"
    ),
    "equipment": re.compile(
        r"\b(?:strings?|stringing|restring\w*|tension|lbs?|pounds|gauge|shoes?|sneakers|trainers|"
        r"wear|clothes|equipment|kit|buy|feathers?|plastic|nylon|shuttle speed|shaft|flexible|"
        r"weigh\w*|heav\w*|light\w*|head heavy|balanced?|handle|[345]u|g[456]|"
        r"(?:new|old|which|what|best) racket)\b"
    ),
    # Step-by-step drills would crowd out technique advice in other answers.
    "session_drill": re.compile(
        r"\b(?:drills?|practi[cs]\w*|exercises?|train\w*|routines?|warm ?up|games?|walls?|alone|"
        r"solo|on my own|by myself|partner|get better|improve|work on)\b"
    ),
}

# Shots a question can name, and the corpus tags that cover them.
_SHOT_TAGS = {
    "smash": {"overhead_smash"},
    "clear": {"overhead_clear"},
    "drop": {"overhead_drop"},
    "drive": {"drive"},
    "lift": {"lift"},
    "serve": {"serve", "high_serve"},
    "netshot": {"net_shot"},
}
_SHOT_TAG_SET = set().union(*_SHOT_TAGS.values())

# ---- words ----------------------------------------------------------------------

_PHRASES = [
    (re.compile(pattern), replacement)
    for pattern, replacement in (
        (r"\bracquet", "racket"),
        (r"\bwarm(?:ing|ed|s)? ?up\b", "warmup"),
        (r"\bfollow(?:ing|ed|s)? ?through\b", "followthrough"),
        (r"\bfinish (?:my|the|your) (?:swing|stroke)\b", "followthrough"),
        (r"\bbreak(?:ing)? (?:(?:an?|my|the|old|bad) )*habits?\b", "change habit"),
        (r"\bhead (?:heavy|light)\b", "swingweight"),
        (r"\b(?:off line|out of bounds)\b", "wide"),
        (r"\b(?:float|pop)(?:s|ing|ped)? up\b", "high"),
        (r"\bout (?:the|of the) side\b", "wide"),
        (r"\b(?:frame|frames per second|fps) rate\b|\bframes? (?:rate|per second)\b", "framerate"),
        (r"\bmis ?hit(?:s|ting)?\b|\bsweet ?spot\b", "mishit"),
        (r"\bhalf smash\b", "stick smash"),
        (r"\bcross ?court\b", "crosscourt"),
        (r"\bnet (?:shot|play|drop)s?\b", "net netshot"),
        (r"\bservic(?:e|es)\b", "serve"),
        (r"\bsplit ?steps?\b", "splitstep"),
        # Being sent the wrong way is not a stroke fault.
        (r"\bwrong (?:way|foot(?:ed)?|direction)\b", "wrongfoot"),
        (r"\bround ?the ?head\b", "roundhead"),
        (r"\b(?:non (?:racket|dominant|hitting|playing)|free|other|left) (?:arm|hand)\b", "freearm"),
        (r"\b(?:by myself|on my own|without (?:a )?partner|(?:nobody|no one)(?: to)?)\b", "alone"),
        (r"\b(?:back|rear) ?(?:line|court|boundary)\b|\bbaseline\b", "rearcourt"),
        (r"\b(?:middle|cent(?:re|er)) of (?:the )?court\b|\bto (?:the )?(?:middle|cent(?:re|er))\b", "base"),
        (r"\b(?:hold|holding) (?:my|the|a) racket\b", "grip racket"),
        (r"\bget(?:ting)? back to\b", "recover"),
    )
]
# Only for matching prepared answers: in passage search "out" can be a fault of any kind.
_GOES_OUT = re.compile(
    r"\b(?:go|goes|going|went|fly|flies|flying|land|lands|sail|sails|hit|hitting) "
    r"(?:(?:it|the shuttle|always|too|just) )*out\b(?! (?:the|of the) side)"
)
_STOP = frozenset(
    """a about after all always am an and any are as at be been but by can cant could did do does
    doesnt doing done dont for from get gets getting give go goes going got had has have having he
    her here his how i id if im in into is isnt it its ive just keep keeps let like make makes
    making many me more most much my need of off on one ones or our out over please really s she
    should so some someone something than that the their them then there these they thing things
    this those to too up use using very want was way we well were what whats when where which while
    who why will always completely totally never every best better good bad old common tip tips help
    normal ok okay technique with without would you your youre tell explain know learn badminton""".split()
)
# Words players use for the same idea share one stem.
_GROUPS = {
    "disguise": "hide hiding hidden fake faking fool fooling trick deceive deceiving deception "
    "deceptive disguised telegraph telegraphing mask",
    "power": "powerful hard harder strong stronger force forceful",
    "strength": "strengthen strengthening resistance gym",
    "fast": "faster fastest speed quick quicker quickly",
    "alone": "solo",
    "shuttle": "shuttlecock shuttles birdie bird",
    "tired": "tire tires tiring tiredness fatigue fatigued exhausted",
    "film": "filming record recording camera phone smartphone",
    "beginner": "beginners novice novices newbie",
    "child": "children kid kids junior juniors young youth",
    "turn": "turns turning rotate rotates rotating rotation twist",
    "fault": "faults mistake mistakes error errors wrong",
    "defend": "defence defense defending defensive",
    "accurate": "accuracy accurately aim aiming precise precision",
    "drill": "drills exercise exercises",
    "practise": "practice practices practising practicing practised",
    "base": "midcourt",
    "deep": "deeper length",
    "recover": "recovery recovering",
    "straight": "straighten straightened straightens extend extended extending extension",
    "mishit": "frame framing frames rim edge shank",
    "bend": "bent bending bends",
}
_CANONICAL = {word: stem for stem, words in _GROUPS.items() for word in (stem, *words.split())}


def _plain(text: str) -> str:
    text = re.sub(r"['’`]", "", text.lower())
    return " ".join(re.findall(r"[a-z0-9]+", text))


def _stem(word: str) -> str:
    if word in _CANONICAL:
        return _CANONICAL[word]
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3 and not word.endswith("ss"):
            word = word[: -len(suffix)]
            if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "ls":
                word = word[:-1]
            break
    # "care" would otherwise become "car".
    return word[:-1] if word.endswith("e") and len(word) > 3 and word != "care" else word


def tokens(text: str) -> list[str]:
    plain = _plain(text)
    for pattern, replacement in _PHRASES:
        plain = pattern.sub(replacement, plain)
    return [_stem(word) for word in plain.split() if word not in _STOP]


def _related(ranked: list[tuple[float, PreparedAnswer]]) -> list[str]:
    return [entry.questions[0] for fit, entry in ranked[:MAX_RELATED] if fit >= RELATED_MATCH]


def _question_tokens(text: str) -> list[str]:
    return tokens(_GOES_OUT.sub("long", _plain(text)))


# ---- search ---------------------------------------------------------------------


@dataclass(frozen=True)
class _Entry:
    source: SourceManifest
    text: str
    counts: Counter[str]
    questions: tuple[frozenset[str], ...]
    shots: frozenset[str]
    backhand: bool


@dataclass(frozen=True)
class Disagreement:
    """Sources that teach different things, so an answer shows more than one side."""

    note: str
    words: frozenset[str]
    unless: frozenset[str]  # the question is about another part of the swing
    sides: tuple[tuple[str, ...], ...]


def _body(text: str) -> str:
    """Passage text without its heading and attribution paragraph."""
    kept = []
    for paragraph in re.split(r"\n\s*\n", text):
        flat = " ".join(paragraph.split())
        if flat and not flat.startswith("#") and not ("http" in flat and "Licensed" in flat):
            kept.append(flat)
    return "\n\n".join(kept)


class CoachSearch:
    def __init__(
        self,
        manifest_path: Path,
        private_manifest: Path | None = None,
        writer: AnswerWriter | None = None,
        meaning: MeaningModel | None = None,
    ) -> None:
        self._meaning = meaning
        self._ids: list[str] = []
        self._vectors: np.ndarray | None = None
        self._writer = writer
        self._remembered: OrderedDict[str, AskResponse] = OrderedDict()
        self._prepared = PreparedAnswers(
            _question_tokens, frozenset(_stem(shot) for shot in _SHOT_TAGS) | {"backhand"}, meaning
        )
        self._entries: dict[str, _Entry] = {}
        self._health: dict[str, _Entry] = {}
        self._disagreements: list[Disagreement] = []
        for path in filter(None, (manifest_path, private_manifest)):
            self._load(path)
        self._document_frequency = Counter(
            word for entry in self._entries.values() for word in entry.counts
        )
        sizes = [sum(entry.counts.values()) for entry in self._entries.values()]
        if meaning and self._entries and writer:
            self._ids = list(self._entries)
            self._vectors = meaning.embed(
                [f"{e.source.title}. {e.text}" for e in self._entries.values()]
            )
        self._topics = {tag for e in self._entries.values() for tag in e.source.fault_tags}
        self._average_size = sum(sizes) / len(sizes) if sizes else 1.0

    def _load(self, manifest_path: Path) -> None:
        for source in load_manifest(manifest_path):
            if source.review_status != "approved" or not source.text_file:
                continue
            text = _body((manifest_path.parent / source.text_file).read_text(encoding="utf-8"))
            questions = [tokens(question) for question in source.questions]
            counts = Counter(tokens(source.title) * TITLE_REPEAT + tokens(text))
            for question in questions:
                counts.update(question)
            entry = _Entry(
                source,
                text,
                counts,
                questions=tuple(frozenset(q) for q in questions),
                shots=frozenset(source.stroke_tags) & _SHOT_TAG_SET,
                backhand="backhand" in _plain(source.title)
                or "backhand_overhead" in source.stroke_tags,
            )
            if HEALTH_PUBLISHER in source.publisher:
                # Kept out of normal search, so "wrist snap" cannot return wrist pain.
                for joint, pattern in _HEALTH_JOINTS.items():
                    if pattern.search(_plain(source.title)):
                        self._health[joint] = entry
                continue
            self._entries[source.source_id] = entry
        prepared = manifest_path.parent / "answers.json"
        if prepared.exists():
            self._prepared.load(prepared)
        extra = manifest_path.parent / "disagreements.json"
        if extra.exists():
            for item in json.loads(extra.read_text(encoding="utf-8")):
                self._disagreements.append(
                    Disagreement(
                        note=item["note"],
                        words=frozenset(w for word in item["words"] for w in tokens(word)),
                        unless=frozenset(w for word in item.get("unless", ()) for w in tokens(word)),
                        sides=tuple(tuple(side) for side in item["sides"]),
                    )
                )

    def declined(self, text: str) -> AskResponse | None:
        """The reply to an injury or another sport, whatever else the text says."""
        plain = _plain(text)
        if _is_injury(plain):
            return self._injury(plain)
        if _OTHER_SPORT.search(plain) and not _BADMINTON.search(plain):
            return AskResponse(kind="no_answer", message=OFF_TOPIC_MESSAGE)
        return None

    def topics(self, source_id: str) -> frozenset[str]:
        entry = self._entries.get(source_id)
        return frozenset(entry.source.fault_tags) if entry else frozenset()

    def ask(self, question: str) -> AskResponse:
        plain = _plain(question)
        declined = self.declined(question)
        if declined:
            return declined
        ranked = self._prepared.rank(question)
        fit = ranked[0][0] if ranked else 0.0
        if fit < PREPARED_MATCH and (
            _NOT_COVERED.search(plain)
            or any(p.search(plain) and topic not in self._topics for topic, p in _NEEDS_TOPIC)
        ):
            return AskResponse(kind="no_answer", message=OFF_TOPIC_MESSAGE)
        wanted = set(tokens(question))
        on_court = self._on_court(plain, wanted)
        needed = LOOSE_PREPARED_MATCH if on_court else OFF_COURT_MATCH
        close = fit >= needed
        if self._writer:
            # The date is part of the key because some rules change on a set day.
            key = hashlib.sha256(f"{date.today()} {' '.join(plain.split())}".encode()).hexdigest()
            written = self._remembered.get(key) or self._write(question, wanted, ranked)
            if written:
                self._remembered[key] = written
                self._remembered.move_to_end(key)
                if len(self._remembered) > MAX_REMEMBERED:
                    self._remembered.popitem(last=False)
            if written and (written.kind != "no_answer" or fit < PREPARED_MATCH or not on_court):
                return written
            if written is None and fit < SURE_PREPARED_MATCH and not on_court:
                return AskResponse(kind="no_answer", message=AI_BUSY_NO_ANSWER_MESSAGE)
        # No AI, or it failed: the closest prepared answer, then the closest passages.
        if close:
            answer = self._from_prepared(ranked)
            if self._writer and fit < SURE_PREPARED_MATCH:
                answer.message = CLOSEST_MESSAGE if written else AI_BUSY_MESSAGE
            return answer
        found = self.search(question)
        if not found:
            return AskResponse(kind="no_answer", message=NO_SOURCE_MESSAGE)
        found, note = self._both_sides(wanted, found)
        return AskResponse(
            kind="answer",
            message=PASSAGES_ONLY_MESSAGE,
            passages=[_passage(self._entries[item]) for item in found],
            note=note,
        )

    def _on_court(self, plain: str, wanted: set[str]) -> bool:
        """False for questions such as "how do I train my dog"."""
        if _COURT_WORDS.search(plain):
            return True
        return all(self._prepared.knows(w) or w in self._document_frequency for w in wanted)

    def _from_prepared(self, ranked: list[tuple[float, PreparedAnswer]]) -> AskResponse:
        prepared = ranked[0][1]
        return AskResponse(
            kind="answer",
            answer=prepared.answer,
            steps=list(prepared.steps),
            written_by="prepared",
            message=None if ranked[0][0] >= CLEAR_MATCH else CLOSEST_MESSAGE,
            passages=[
                _passage(self._entries[item]) for item in prepared.sources if item in self._entries
            ],
            related=_related(ranked[1:]),
        )

    def _write(
        self, question: str, wanted: set[str], ranked: list[tuple[float, PreparedAnswer]]
    ) -> AskResponse | None:
        """None when there is nothing to work from or the writer failed."""
        by_words = [item for _, item in self._rank(wanted)]
        by_meaning = self._closest(question)
        if not _ABOUT["session_drill"].search(_plain(question)):
            by_words, by_meaning = (
                [item for item in found if not self._is_session_drill(item)]
                for found in (by_words, by_meaning)
            )
        by_words, by_meaning = by_words[:WRITER_PASSAGES], by_meaning[:WRITER_PASSAGES]
        if not by_words and not by_meaning:
            return None
        sides, note = self._both_sides(wanted, by_words[:MAX_PASSAGES])
        similar = [pair for pair in ranked[:COACH_NOTES] if pair[0] >= LOOSE_PREPARED_MATCH]
        near = [item for _, entry in similar for item in entry.sources[:3] if item in self._entries]
        mixed = [item for pair in zip_longest(by_words, by_meaning) for item in pair if item]
        # Both sides of a disagreement always reach the writer.
        first = sides if note else []
        chosen = list(dict.fromkeys([*first, *near, *mixed]))[:WRITER_PASSAGES]
        written = self._writer.write(
            question,
            [(item, self._entries[item].text) for item in chosen],
            note,
            [
                ("SAME QUESTION. " if fit >= SURE_PREPARED_MATCH else "")
                + " ".join((entry.answer, *entry.steps))
                for fit, entry in similar
            ],
        )
        if written is None:
            return None
        if written.status == "injury":
            return self._injury(_plain(question))
        if written.status == "not_covered":
            return AskResponse(kind="no_answer", message=NO_SOURCE_MESSAGE)
        return AskResponse(
            kind="answer",
            answer=written.answer,
            steps=list(written.steps),
            written_by="ai",
            passages=[_passage(self._entries[item]) for item in written.sources],
            related=_related(ranked),
        )

    def _closest(self, question: str) -> list[str]:
        """Every source id, closest in meaning first."""
        if self._meaning is None or self._vectors is None:
            return []
        scores = self._vectors @ self._meaning.embed([question])[0]
        return [self._ids[index] for index in np.argsort(-scores)]

    def _is_session_drill(self, item: str) -> bool:
        return "session_drill" in self._entries[item].source.fault_tags

    def search(self, question: str) -> list[str]:
        """Source ids, best first. Empty when nothing covers enough of the question."""
        wanted = set(tokens(question))
        plain = _plain(question)
        skipped = {topic for topic, pattern in _ABOUT.items() if not pattern.search(plain)}
        ranked = [
            (score, item)
            for score, item in self._rank(wanted)
            if not skipped & set(self._entries[item].source.fault_tags)
        ]
        if not ranked:
            return []
        total = sum(self._weight(word) for word in wanted)
        good = [
            (score, item)
            for score, item in ranked[: MAX_PASSAGES * 3]
            if score >= ranked[0][0] * MIN_RELATIVE_SCORE
            and self._covered(wanted, item) >= MIN_COVERAGE * total
        ]
        return [item for _, item in good[:MAX_PASSAGES]]

    def _covered(self, wanted: set[str], item: str) -> float:
        counts = self._entries[item].counts
        return sum(self._weight(word) for word in wanted if word in counts)

    def _weight(self, word: str) -> float:
        seen = self._document_frequency[word]
        return math.log(1 + (len(self._entries) - seen + 0.5) / (seen + 0.5))

    def _rank(self, wanted: set[str]) -> list[tuple[float, str]]:
        ranked = []
        named = set().union(*(tags for shot, tags in _SHOT_TAGS.items() if _stem(shot) in wanted))
        for item, entry in self._entries.items():
            size = sum(entry.counts.values()) / self._average_size
            score = sum(
                self._weight(word)
                * entry.counts[word]
                * 2.2
                / (entry.counts[word] + 1.2 * (0.25 + 0.75 * size))
                for word in wanted
                if word in entry.counts
            )
            if score:
                score *= 1 + QUESTION_MATCH_WEIGHT * self._question_match(wanted, entry)
                if named and entry.shots:
                    score *= SAME_SHOT if named & entry.shots else OTHER_SHOT
                if entry.backhand != ("backhand" in wanted):
                    score *= OTHER_SHOT
                ranked.append((score, item))
        return sorted(ranked, key=lambda pair: (-pair[0], pair[1]))

    def _question_match(self, wanted: set[str], entry: _Entry) -> float:
        """Closest sample question, 0 to 1, by weighted word overlap."""
        best = 0.0
        for question in entry.questions:
            union = sum(self._weight(word) for word in wanted | question)
            if union:
                best = max(best, sum(self._weight(w) for w in wanted & question) / union)
        return best

    def _both_sides(self, wanted: set[str], found: list[str]) -> tuple[list[str], str | None]:
        for topic in self._disagreements:
            if not topic.words & wanted or topic.unless & wanted:
                continue
            match = next(((i, s) for i in found for s in topic.sides if i in s), None)
            if match is None:
                continue
            first, home = match
            order = [item for _, item in self._rank(wanted)]
            others = []
            for side in topic.sides:
                if side is home:
                    continue
                known = [item for item in order if item in side]
                known += [item for item in side if item in self._entries and item not in known]
                others += known[:1]
            if others:
                chosen = dict.fromkeys([found[0], first, *others, *found])
                return list(chosen)[:MAX_PASSAGES], topic.note
        return found, None

    def _injury(self, plain: str) -> AskResponse:
        passages = []
        # NHS home-care text is not for a likely fracture, tear or emergency.
        if not _ACUTE.search(plain):
            passages = [
                _passage(self._health[joint])
                for joint, pattern in _HEALTH_JOINTS.items()
                if joint in self._health and pattern.search(plain)
            ]
        return AskResponse(
            kind="injury",
            message=INJURY_MESSAGE,
            urgent=URGENT_MESSAGE,
            passages=passages,
            suggestion=PREVENTION_HINT if _PREVENTION.search(plain) else None,
        )


def _is_injury(plain: str) -> bool:
    if _INJURY.search(plain) or _BAD_JOINT.search(plain):
        return True
    if _HEAD_OR_EYE.search(plain):
        return True
    if not re.search(rf"\b{_JOINT}\b", plain):
        return False
    if _INJURY_WITH_JOINT.search(plain):
        return True
    return bool(_FIRST_PERSON.search(plain)) and not _TECHNIQUE.search(plain)


def _passage(entry: _Entry) -> AskPassage:
    source = entry.source
    return AskPassage(
        source_id=source.source_id,
        title=source.title,
        text=entry.text,
        source=f"{source.author}, {source.publication_date}, {source.page_locator}",
        evidence_type=source.evidence_type,
        license=source.license,
        url=source.url,
    )
