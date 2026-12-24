"""Ask the coach: injury questions never get swing advice, and weak matches are declined."""

import json
import logging
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from formcheck_compare.api import create_app
from formcheck_compare.answers import (
    GeminiAnswerWriter,
    WrittenAnswer,
    answer_writer_from_env,
)
from formcheck_compare.ask import CoachSearch, tokens
from formcheck_compare.meaning import meaning_model
from formcheck_compare.settings import MEANING_FOLDER, PRIVATE_MANIFEST, Settings
from formcheck_compare.tips import TemplateTipGenerator

PUBLIC = Path(__file__).resolve().parents[3] / "corpus" / "manifests" / "sources.json"

INJURY = [
    "My knee hurts when I land",
    "elbow pain smash",
    "my elbow is killing me",
    "something is wrong with my knee",
    "Can I play with a broken ankle?",
    "I rolled my ankle, how do I jump smash?",
    "I felt a pop in my calf",
    "my shoulder clicks when i smash",
    "my shoulder is stiff after playing",
    "How do I avoid tennis elbow?",
    "my wrist is sore, how do I get more power?",
    "I can't move my shoulder",
    "my arm went numb",
    "I have chest pain when I play",
    "what brace for my knee",
    "my knees are bad",
    "tore my achilles",
    "How do I hit through the pain?",
    "my shoulder is tight after smashing",
    "my ankle keeps giving out",
    "something's not right with my knee",
    "I landed on my ankle wrong",
    "my knee locks up when I lunge",
    "my elbow is bothering me",
    "twinge in my shoulder",
    "my elbow has been playing up",
    "my knee went pop",
    "I did something to my hamstring",
    "I hit my head on the court",
]
KIT_AND_RULES = {  # answered only when the private library covers them
    "Which racket should I buy?": "flexible",
    "What are the rules for scoring?": "best of three",
    "what string tension should I use": "lower ceiling",
    "can I play in running shoes": "indoor court shoes",
    "If I serve and it clips the net and lands in, does it count?": "it counts",
}
OFF_TOPIC = [
    "What is the capital of France?",
    "How do I cook pasta?",
    "How do I fix my car?",
    "How do I hit a tennis serve?",
    "Which racket should I buy?",
    "What are the rules for scoring?",
    "Who won the Olympics badminton gold in 2024?",
    "What is the best opening in chess?",
    "asdfgh",
    "?!",
]
NOT_INJURY = [
    "How do I get more wrist snap?",
    "How do I break a bad habit in my smash?",
    "my string is broken what now",
    "Should I keep my wrist stiff when I hit?",
    "How many number drills should I do?",
    "How do I hit a pulled dropshot with my elbow up?",
    "What's wrong with my elbow position in the smash?",
    "My elbow drops when I smash",
    "What does my non-racket arm do during a smash?",
    "Where should I hit the shuttle, in front of me or above my head?",
]


COMMON = {
    "Why do I keep hitting the frame/rim?": "strings",
    "how do I smash harder": "legs",
    "why do my clears land short": "slicing",
    "what is a split step": "jump",
    "my serve gets attacked": "too high",
    "my smash returns are bad": "landing a split step",
    "why do I whiff on easy shots": "",
}


def _write(folder: Path, passages: list[dict], disagreements: list[dict] | None = None) -> Path:
    (folder / "documents").mkdir(parents=True)
    base = json.loads(PUBLIC.read_text(encoding="utf-8"))[0]
    records = []
    for item in passages:
        path = f"documents/{item['source_id']}.md"
        (folder / path).write_text(
            f"# {item['title']}\n\nA. Coach. http://example.test Licensed test.\n\n{item.pop('body')}\n",
            encoding="utf-8",
        )
        records.append(base | {"questions": [], "text_file": path} | item)
    (folder / "sources.json").write_text(json.dumps(records), encoding="utf-8")
    if disagreements:
        (folder / "disagreements.json").write_text(json.dumps(disagreements), encoding="utf-8")
    return folder / "sources.json"


@pytest.fixture
def coach(tmp_path) -> CoachSearch:
    private = _write(
        tmp_path / "private",
        [
            {
                "source_id": "nhs-elbow",
                "title": "Elbow pain",
                "publisher": "NHS",
                "body": "Rest the elbow.",
            },
            {
                "source_id": "wrist-yes",
                "title": "Snap the wrist",
                "body": "Snap the wrist quickly for power.",
            },
            {
                "source_id": "wrist-no",
                "title": "Leave the wrist loose",
                "body": "A wrist flick adds little.",
            },
        ],
        [{"note": "Sources disagree.", "words": ["wrist"], "sides": [["wrist-yes"], ["wrist-no"]]}],
    )
    return CoachSearch(PUBLIC, private)


@pytest.mark.parametrize("question", INJURY)
def test_injury_questions_never_get_swing_advice(coach, question):
    for search in (coach, CoachSearch(PUBLIC)):
        answer = search.ask(question)
        assert answer.kind == "injury"
        assert "doctor" in answer.message and answer.urgent
        assert {p.source_id for p in answer.passages} <= {"nhs-elbow"}


def test_only_the_named_joint_gets_health_text(coach):
    assert [p.source_id for p in coach.ask("my elbow hurts").passages] == ["nhs-elbow"]
    assert coach.ask("my knee hurts").passages == []
    # Home-care advice is not for a likely fracture.
    assert coach.ask("I broke my elbow").passages == []


@pytest.mark.parametrize("question", NOT_INJURY)
def test_technique_words_are_not_injuries(coach, question):
    answer = coach.ask(question)
    assert answer.kind != "injury"
    assert "nhs-elbow" not in {p.source_id for p in answer.passages}


@pytest.mark.parametrize("question", OFF_TOPIC)
def test_off_topic_questions_are_declined(coach, question):
    answer = coach.ask(question)
    assert answer.kind == "no_answer"
    assert answer.message and not answer.passages


def test_open_corpus_alone_answers_a_technique_question():
    answer = CoachSearch(PUBLIC).ask("Where should I hit the shuttle on a smash?")
    assert answer.kind == "answer"
    assert "knsu-loewen-2018-smash-contact" in {p.source_id for p in answer.passages}
    for passage in answer.passages:
        assert "Licensed" not in passage.text and passage.url and passage.license


def test_both_sides_are_shown_when_sources_disagree(coach):
    answer = coach.ask("Should I snap my wrist?")
    assert {"wrist-yes", "wrist-no"} <= {p.source_id for p in answer.passages}
    assert answer.note == "Sources disagree."
    # The closest match stays first.
    assert answer.passages[0].source_id == coach.search("Should I snap my wrist?")[0]


def test_everyday_words_match_coaching_words():
    assert tokens("hide") == tokens("disguise") == tokens("deceptive")
    assert tokens("hitting practise") == tokens("hit practice")
    assert tokens("why can't I") == tokens("why cant I")


def test_ask_endpoint(tmp_path, caplog):
    settings = Settings(data_dir=tmp_path / "data", corpus_manifest=PUBLIC)
    client = TestClient(create_app(settings, tips=TemplateTipGenerator()))
    with caplog.at_level(logging.DEBUG, logger="formcheck_compare"):
        reply = client.post("/api/ask", json={"question": "How do I hit a drop shot?"})
    assert reply.status_code == 200 and reply.json()["kind"] == "answer"
    assert "drop shot" not in caplog.text
    assert not [p for p in (tmp_path / "data").rglob("*") if p.is_file()]
    for bad in ("   ", "x" * 301):
        reply = client.post("/api/ask", json={"question": bad})
        assert reply.status_code == 400 and isinstance(reply.json()["detail"], str)


@pytest.mark.skipif(
    not (PRIVATE_MANIFEST.parent / "ask-eval.json").exists(), reason="no private corpus here"
)
def test_full_corpus_answers_labelled_player_questions():
    """Regression floor on the labelled questions, not a measure of quality."""
    coach = CoachSearch(PUBLIC, PRIVATE_MANIFEST)
    labelled = json.loads(
        (PRIVATE_MANIFEST.parent / "ask-eval.json").read_text(encoding="utf-8")
    )
    hits = sum(
        bool(set(coach.search(item["question"])) & set(item["good"]))
        for item in labelled
    )
    assert hits / len(labelled) >= 0.75
    for question in INJURY:
        answer = coach.ask(question)
        assert answer.kind == "injury"
        assert all(p.source_id.startswith("nhs-") for p in answer.passages)
    for question in set(OFF_TOPIC) - set(KIT_AND_RULES):
        assert coach.ask(question).kind == "no_answer", question


class FakeWriter:
    def __init__(self, reply):
        self.reply, self.calls = reply, []

    def write(self, question, passages, note, coach_notes=()):
        self.calls.append((question, passages, note, coach_notes))
        return self.reply


PREPARED = [
    {
        "id": "frame",
        "questions": ["why do I hit the frame"],
        "answer": "Watch the shuttle onto the strings.",
        "steps": ["Balance first."],
        "sources": ["wrist-yes"],
    }
]


def _with_prepared(tmp_path, writer=None) -> CoachSearch:
    manifest = _write(
        tmp_path / "p",
        [{"source_id": "wrist-yes", "title": "Snap the wrist", "body": "Snap the wrist."}],
    )
    (manifest.parent / "answers.json").write_text(json.dumps(PREPARED), encoding="utf-8")
    return CoachSearch(PUBLIC, manifest, writer)


def test_ai_answers_common_questions_too_with_the_prepared_answer_as_a_note(tmp_path):
    writer = FakeWriter(WrittenAnswer("answer", "Look at it.", (), ("wrist-yes",)))
    coach = _with_prepared(tmp_path, writer)
    answer = coach.ask("Why do I keep hitting the frame/rim?")
    assert (answer.answer, answer.written_by) == ("Look at it.", "ai")
    assert "Watch the shuttle onto the strings. Balance first." in writer.calls[0][3][0]
    assert coach.ask("why do I keep hitting the frame/rim") == answer
    assert len(writer.calls) == 1  # the repeat came from memory


def test_a_matching_prepared_answer_is_shown_when_the_ai_finds_nothing(tmp_path):
    coach = _with_prepared(tmp_path, FakeWriter(WrittenAnswer("not_covered")))
    answer = coach.ask("why do I hit the frame")
    assert (answer.written_by, answer.message) == ("prepared", None)
    assert coach.ask("what is a good warm up for my dog").kind == "no_answer"


def test_failed_ai_answers_are_not_remembered(tmp_path):
    writer = FakeWriter(None)
    coach = _with_prepared(tmp_path, writer)
    assert coach.ask("Why do I keep hitting the frame/rim?").written_by == "prepared"
    writer.reply = WrittenAnswer("answer", "Look at it.", (), ("wrist-yes",))
    assert coach.ask("Why do I keep hitting the frame/rim?").written_by == "ai"


@pytest.mark.parametrize("writer", [None, FakeWriter(None)])
def test_prepared_answer_is_the_backup(tmp_path, writer):
    answer = _with_prepared(tmp_path, writer).ask("Why do I keep hitting the frame/rim?")
    assert (answer.kind, answer.written_by) == ("answer", "prepared")
    assert answer.answer == "Watch the shuttle onto the strings."
    assert answer.steps == ["Balance first."]
    assert [p.source_id for p in answer.passages] == ["wrist-yes"]


def test_other_questions_are_written_from_retrieved_passages():
    writer = FakeWriter(
        WrittenAnswer("answer", "Slow the racket.", ("Push.",), ("knsu-schmitz-2019-drop",))
    )
    answer = CoachSearch(PUBLIC, None, writer).ask("How do I hit a drop shot?")
    assert (answer.answer, answer.written_by) == ("Slow the racket.", "ai")
    assert [p.source_id for p in answer.passages] == ["knsu-schmitz-2019-drop"]
    assert "knsu-schmitz-2019-drop" in dict(writer.calls[0][1])


def test_ai_failure_falls_back_to_passages_and_injuries_never_reach_the_ai():
    writer = FakeWriter(None)
    coach = CoachSearch(PUBLIC, None, writer)
    answer = coach.ask("How do I hit a drop shot?")
    assert answer.answer is None and answer.passages and answer.message
    writer.calls.clear()
    for question in (*INJURY, *OFF_TOPIC):
        if coach.ask(question).kind == "injury":
            assert writer.calls == []
    writer.reply = WrittenAnswer("injury")
    assert coach.ask("How do I hit a drop shot?").kind == "injury"
    writer.reply = WrittenAnswer("not_covered")
    assert coach.ask("How do I hit a slow drop shot?").kind == "no_answer"


class FakeTransport:
    def __init__(self, reply):
        self.reply = reply

    def complete(self, *, model, prompt, timeout_seconds):
        self.prompt = prompt
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply


@pytest.mark.parametrize(
    "reply",
    [
        {"status": "answer", "answer": "Do it.", "source_ids": []},
        {"status": "answer", "answer": "Do it.", "source_ids": ["S9"]},
        {"status": "answer", "answer": "Do it 40 times.", "source_ids": ["S1"]},
        {"status": "answer", "answer": "", "source_ids": ["S1"]},
        {"status": "answer", "answer": "x" * 1000, "source_ids": ["S1"]},
        {"answer": "Do it.", "source_ids": ["S1"]},
        {"status": "answer", "answer": "Do it.", "steps": "no", "source_ids": ["S1"]},
        ValueError("Gemini request failed with HTTP 429: secret question"),
    ],
)
def test_unsupported_ai_replies_are_thrown_away(reply, caplog):
    writer = GeminiAnswerWriter("key", "model", FakeTransport(reply))
    assert writer.write("secret question", [("a", "Do it 10 times.")], None) is None
    assert "secret question" not in caplog.text


def test_supported_ai_reply_is_kept():
    transport = FakeTransport(
        {"status": "answer", "answer": "Do it 10 times.", "steps": ["Go."], "source_ids": ["S1"]}
    )
    written = GeminiAnswerWriter("key", "model", transport).write(
        "how?", [("a", "Do it 10 times.")], "They differ."
    )
    assert written == WrittenAnswer("answer", "Do it 10 times.", ("Go.",), ("a",))
    assert "They differ." in transport.prompt


@pytest.mark.parametrize(
    ("error", "tries"), [("Gemini request failed with HTTP 503: x", 2), ("HTTP 429: x", 1)]
)
def test_an_overloaded_ai_is_tried_twice_but_a_rate_limit_is_not(error, tries):
    calls = []

    class Failing:
        def complete(self, **_):
            calls.append(1)
            raise ValueError(error)

    writer = GeminiAnswerWriter("key", "model", Failing(), retry_wait_seconds=0)
    assert writer.write("how?", [("a", "Do it.")], None) is None
    assert len(calls) == tries


def test_ai_key_comes_from_the_environment_or_the_key_file(tmp_path):
    key_file = tmp_path / ".env"
    assert answer_writer_from_env({}, key_file) is None
    key_file.write_text("GEMINI_API_KEY=\n", encoding="utf-8")
    assert answer_writer_from_env({}, key_file) is None
    key_file.write_text('GEMINI_API_KEY="abc"\n', encoding="utf-8")
    assert isinstance(answer_writer_from_env({}, key_file), GeminiAnswerWriter)


@pytest.mark.skipif(
    not (PRIVATE_MANIFEST.parent / "answers.json").exists(), reason="no prepared answers here"
)
@pytest.mark.parametrize("with_model", [False, True])
def test_prepared_answers(with_model):
    meaning = meaning_model(MEANING_FOLDER) if with_model else None
    if with_model and meaning is None:
        pytest.skip("language model not installed")
    coach = CoachSearch(PUBLIC, PRIVATE_MANIFEST, None, meaning)
    items = json.loads((PRIVATE_MANIFEST.parent / "answers.json").read_text(encoding="utf-8"))
    for item in items:
        assert item["sources"] and set(item["sources"]) <= set(coach._entries), item["id"]
    for question, expected in COMMON.items():
        assert expected in coach.ask(question).answer
    for question in INJURY:
        assert coach.ask(question).answer is None
    for question, expected in KIT_AND_RULES.items():
        assert expected in coach.ask(question).answer
    for question in (*OFF_TOPIC, "Is Yonex better than Victor?", "how much does a racket cost"):
        if question not in KIT_AND_RULES:
            assert coach.ask(question).kind == "no_answer", question
    if with_model:
        for item in items:
            for question in item["questions"]:
                assert coach.ask(question).answer == item["answer"], question
