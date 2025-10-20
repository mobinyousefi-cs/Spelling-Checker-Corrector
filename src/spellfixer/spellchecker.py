#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=================================================================== 
Project: Python Spelling Checker & Corrector 
File: spellchecker.py 
Author: Mobin Yousefi (GitHub: github.com/mobinyousefi) 
Created: 2025-10-20 
Updated: 2025-10-20 
License: MIT License (see LICENSE file for details)
=================================================================== 

Description: 
Core spell‑correction utilities built on TextBlob with a small ranking
layer that estimates confidence using edit distance and word frequency.

Usage: 
from spellfixer.spellchecker import SpellChecker
checker = SpellChecker()
print(checker.correct_text("Ths is a smaple."))

Notes: 
- The design keeps tokenization deterministic so punctuation and
  whitespace are preserved when reconstructing corrected text.
- You can replace TextBlob calls inside _correct_token if needed.

===================================================================
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional
import math
import re

from textblob import TextBlob
from wordfreq import zipf_frequency

_TOKEN_SPLIT_RE = re.compile(r"(\w+|\s+|[^\w\s]+)")


@dataclass(frozen=True)
class Suggestion:
    candidate: str
    confidence: float  # 0.0 – 1.0


@dataclass(frozen=True)
class TokenSuggestion:
    token: str
    is_word: bool
    is_misspelled: bool
    top_suggestion: Optional[str]
    confidence: float
    suggestions: List[Suggestion]


class SpellChecker:
    """High‑level API for single‑word and whole‑text correction."""

    def __init__(self, language: str = "en") -> None:
        self.language = language

    # ------------------------- public API ------------------------- #
    def correct_word(self, word: str) -> TokenSuggestion:
        """Correct a single word (alphanumeric token).

        Non‑word tokens are returned as passthrough with is_word=False.
        """
        return self._correct_token(word)

    def correct_text(self, text: str) -> str:
        """Return a fully corrected string while preserving spacing and punctuation."""
        corrected: List[str] = []
        for part in _TOKEN_SPLIT_RE.findall(text):
            sug = self._correct_token(part)
            corrected.append(sug.top_suggestion if (sug.is_word and sug.top_suggestion) else part)
        return "".join(corrected)

    def suggest_tokens(self, text: str) -> List[TokenSuggestion]:
        """Return suggestions for each token in text (words and non‑words)."""
        out: List[TokenSuggestion] = []
        for part in _TOKEN_SPLIT_RE.findall(text):
            out.append(self._correct_token(part))
        return out

    # ------------------------- internals ------------------------- #
    def _correct_token(self, token: str) -> TokenSuggestion:
        is_word = token.isalnum()
        if not is_word:
            return TokenSuggestion(token, False, False, None, 1.0, [])

        original = token
        blob = TextBlob(original)
        # TextBlob's .correct acts on full blob; for single tokens it's OK.
        corrected = str(blob.correct())
        is_misspelled = (corrected.lower() != original.lower())

        # Rank a single top candidate (TextBlob doesn't expose n-best easily).
        # We compute a confidence score using edit distance and frequency boost.
        conf = self._confidence(original, corrected)
        suggestions = [Suggestion(candidate=corrected, confidence=conf)]

        return TokenSuggestion(
            token=original,
            is_word=True,
            is_misspelled=is_misspelled,
            top_suggestion=corrected if is_misspelled else original,
            confidence=conf if is_misspelled else 1.0,
            suggestions=suggestions,
        )

    @staticmethod
    def _levenshtein(a: str, b: str) -> int:
        if a == b:
            return 0
        if not a:
            return len(b)
        if not b:
            return len(a)
        prev = list(range(len(b) + 1))
        for i, ca in enumerate(a, start=1):
            cur = [i]
            for j, cb in enumerate(b, start=1):
                ins = cur[j - 1] + 1
                dele = prev[j] + 1
                sub = prev[j - 1] + (ca != cb)
                cur.append(min(ins, dele, sub))
            prev = cur
        return prev[-1]

    def _confidence(self, original: str, corrected: str) -> float:
        # Edit distance component
        dist = self._levenshtein(original.lower(), corrected.lower())
        ed_score = 1.0 / (1.0 + dist)  # 1 for identical, 0.5 for distance 1, etc.

        # Frequency component using wordfreq Zipf scale (~1..8). Normalize to 0..1 via sigmoid.
        freq = zipf_frequency(corrected.lower(), self.language)
        # Convert Zipf to probability‑like weight: sigmoid centered around 4.5
        freq_score = 1 / (1 + math.exp(-(freq - 4.5)))

        # Combine with geometric mean (stable and conservative)
        return max(0.0, min(1.0, math.sqrt(ed_score * freq_score)))


__all__ = ["SpellChecker", "TokenSuggestion", "Suggestion"]
