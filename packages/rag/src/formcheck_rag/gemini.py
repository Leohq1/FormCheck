"""Client for the hosted language model."""

from __future__ import annotations

import json
import urllib.error
import urllib.request


class UrllibGeminiTransport:
    """POST generateContent. The API key stays in the request header."""

    def __init__(self, api_key: str, thinking_level: str | None = None) -> None:
        self._api_key = api_key
        # How long the model thinks first. None keeps the model's own default.
        self._thinking_level = thinking_level

    def complete(self, *, model: str, prompt: str, timeout_seconds: float) -> dict[str, object]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        body = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
        }
        if self._thinking_level:
            body["generationConfig"]["thinkingConfig"] = {"thinkingLevel": self._thinking_level}
        request = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json", "x-goog-api-key": self._api_key},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
                raw = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            if self._api_key:
                detail = detail.replace(self._api_key, "[redacted]")
            raise ValueError(f"Gemini request failed with HTTP {exc.code}: {detail}") from exc
        parsed = parse_gemini_json(_response_text(raw))
        parsed.setdefault("model", model)
        return parsed


def parse_gemini_json(text: str) -> dict[str, object]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    payload = json.loads(cleaned)
    if not isinstance(payload, dict):
        raise ValueError("Gemini response was not a JSON object.")
    return payload


def _response_text(payload: dict[str, object]) -> str:
    candidates = payload.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("Gemini response did not include a candidate.")
    content = candidates[0].get("content") if isinstance(candidates[0], dict) else None
    parts = content.get("parts") if isinstance(content, dict) else None
    if not isinstance(parts, list):
        raise ValueError("Gemini response did not include text.")
    texts = [
        part["text"]
        for part in parts
        if isinstance(part, dict) and isinstance(part.get("text"), str) and not part.get("thought")
    ]
    if not texts:
        raise ValueError("Gemini response did not include text.")
    return "\n".join(texts)
