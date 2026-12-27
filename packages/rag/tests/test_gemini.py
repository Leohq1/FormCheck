from formcheck_rag.gemini import parse_gemini_json


def test_parse_gemini_json_strips_a_markdown_fence() -> None:
    payload = parse_gemini_json('```json\n{"summary": "Reach up."}\n```')
    assert payload == {"summary": "Reach up."}
