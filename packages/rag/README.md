# Coaching library search

Loads the approved coaching passages, splits them at headings, and finds the ones that match a stroke and fault. It also holds the client for the hosted language model. `services/compare` uses both.

- `manifest.py`: the source records. A source without a license is rejected.
- `chunking.py`: splits a document into passages.
- `corpus.py`: loads every approved passage listed in a manifest.
- `retrieval.py`, `embeddings.py`: the search.
- `gemini.py`: the language model client.

The text in `tests/fixtures/` is made up for the tests. Real passages are in `corpus/` and `data/private-corpus/`.
