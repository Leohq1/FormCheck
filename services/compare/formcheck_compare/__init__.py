"""Badminton Movement Assistant: pose comparison against a reference swing.

Implements the design doc pipeline:

    upload -> pose detection (both videos) -> DTW alignment -> pose differences
    -> semantic translation -> RAG retrieval -> tip generation
"""

__version__ = "0.1.0"
