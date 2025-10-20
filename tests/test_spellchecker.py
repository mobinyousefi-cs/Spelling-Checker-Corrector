#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=================================================================== 
Project: Python Spelling Checker & Corrector 
File: test_spellchecker.py 
Author: Mobin Yousefi (GitHub: github.com/mobinyousefi) 
Created: 2025-10-20 
Updated: 2025-10-20 
License: MIT License (see LICENSE file for details)
=================================================================== 

Description: 
Basic unit tests for SpellChecker.

Usage: 
pytest -q

Notes: 
- Tests assume English language default.

===================================================================
"""
from spellfixer.spellchecker import SpellChecker


def test_correct_word_simple():
    sc = SpellChecker()
    res = sc.correct_word("smaple")
    assert res.is_word is True
    assert res.is_misspelled is True
    assert isinstance(res.top_suggestion, str)
    assert 0.0 <= res.confidence <= 1.0


def test_correct_text_preserves_spacing():
    sc = SpellChecker()
    text = "Ths  is\twrong!"
    out = sc.correct_text(text)
    # Double space and tab preserved
    assert "  " in out
    assert "\t" in out


def test_suggest_tokens_mixed():
    sc = SpellChecker()
    tokens = sc.suggest_tokens("ok, smaple?")
    # Expect punctuation tokens too
    assert any(not t.is_word for t in tokens)
    # Expect misspelling detected
    assert any(t.is_word and t.is_misspelled for t in tokens)
