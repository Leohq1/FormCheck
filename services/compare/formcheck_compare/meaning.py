"""Sentence meaning as a vector, from a small language model that runs on this computer.

The model is all-MiniLM-L6-v2 (Apache 2.0). ``.local/README.md`` says where to get its two
files. Without them Ask the coach falls back to matching words.
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import numpy as np

MODEL_FILE, VOCAB_FILE = "model_quantized.onnx", "vocab.txt"
MAX_TOKENS = 128
BATCH = 32
_PIECES = re.compile(r"[a-z0-9]+|[^\sa-z0-9]")


class MeaningModel:
    def __init__(self, folder: Path) -> None:
        import onnxruntime

        options = onnxruntime.SessionOptions()
        options.log_severity_level = 3
        self._session = onnxruntime.InferenceSession(
            str(folder / MODEL_FILE), options, providers=["CPUExecutionProvider"]
        )
        self._inputs = {item.name for item in self._session.get_inputs()}
        lines = (folder / VOCAB_FILE).read_text(encoding="utf-8").splitlines()
        self._vocab = {token: index for index, token in enumerate(lines)}

    def embed(self, texts: list[str]) -> np.ndarray:
        """One unit-length row per text, so a dot product is their similarity."""
        # Similar lengths together, so short questions are not padded to long passages.
        order = sorted(range(len(texts)), key=lambda index: len(texts[index]))
        rows: dict[int, np.ndarray] = {}
        for start in range(0, len(order), BATCH):
            batch = order[start : start + BATCH]
            for index, row in zip(batch, self._run([texts[i] for i in batch]), strict=True):
                rows[index] = row
        return np.stack([rows[index] for index in range(len(texts))])

    def _run(self, texts: list[str]) -> np.ndarray:
        encoded = [self._encode(text) for text in texts]
        width = max(map(len, encoded))
        ids = np.zeros((len(encoded), width), dtype=np.int64)
        mask = np.zeros_like(ids)
        for row, item in enumerate(encoded):
            ids[row, : len(item)], mask[row, : len(item)] = item, 1
        feed = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
        hidden = self._session.run(
            None, {name: value for name, value in feed.items() if name in self._inputs}
        )[0]
        pooled = (hidden * mask[..., None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
        return pooled / np.linalg.norm(pooled, axis=1, keepdims=True)

    def _encode(self, text: str) -> list[int]:
        plain = unicodedata.normalize("NFD", text.lower().replace("’", "'"))
        plain = "".join(char for char in plain if unicodedata.category(char) != "Mn")
        ids = [self._vocab["[CLS]"]]
        for word in _PIECES.findall(plain):
            ids += self._split(word)
        return [*ids[: MAX_TOKENS - 1], self._vocab["[SEP]"]]

    def _split(self, word: str) -> list[int]:
        """Longest known pieces first, as the model was trained."""
        pieces, start = [], 0
        while start < len(word):
            for end in range(len(word), start, -1):
                piece = ("##" if start else "") + word[start:end]
                if piece in self._vocab:
                    pieces.append(self._vocab[piece])
                    start = end
                    break
            else:
                return [self._vocab["[UNK]"]]
        return pieces


def meaning_model(folder: Path) -> MeaningModel | None:
    if not (folder / MODEL_FILE).is_file() or not (folder / VOCAB_FILE).is_file():
        return None
    try:
        return MeaningModel(folder)
    except ImportError:
        return None
