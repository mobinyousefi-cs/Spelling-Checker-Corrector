#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=================================================================== 
Project: Python Spelling Checker & Corrector 
File: main.py 
Author: Mobin Yousefi (GitHub: github.com/mobinyousefi) 
Created: 2025-10-20 
Updated: 2025-10-20 
License: MIT License (see LICENSE file for details)
=================================================================== 

Description: 
CLI entry point for correcting text using SpellChecker. Supports stdin,
files, and per‑token suggestion listing.

Usage: 
python -m spellfixer "Ths is a smaple."
python -m spellfixer --infile input.txt --outfile out.txt

echo "anothr exmple" | python -m spellfixer --list

Notes: 
- Designed to be used both as console_script and as module.

===================================================================
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

from .spellchecker import SpellChecker


def _read_all_from_stdin() -> Optional[str]:
    if sys.stdin and not sys.stdin.isatty():
        return sys.stdin.read()
    return None


def cli(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="spellfixer",
        description="Python Spelling Checker & Corrector (GUI + CLI)",
    )
    parser.add_argument("text", nargs="?", help="Text to correct (optional if using --infile or stdin)")
    parser.add_argument("--infile", type=Path, help="Input file path", default=None)
    parser.add_argument("--outfile", type=Path, help="Output file path (defaults to stdout)", default=None)
    parser.add_argument("--list", action="store_true", help="List per‑token suggestions")
    parser.add_argument("--lang", default="en", help="Language code for frequency model (default: en)")

    args = parser.parse_args(argv)

    checker = SpellChecker(language=args.lang)

    src_text: Optional[str] = None

    if args.infile is not None:
        src_text = args.infile.read_text(encoding="utf-8")
    if src_text is None:
        piped = _read_all_from_stdin()
        if piped:
            src_text = piped
    if src_text is None and args.text is not None:
        src_text = args.text

    if src_text is None:
        parser.error("No input provided. Pass text, --infile, or pipe via stdin.")

    if args.list:
        rows = checker.suggest_tokens(src_text)
        for r in rows:
            if not r.is_word:
                continue
            label = "MISSPELLED" if r.is_misspelled else "ok"
            top = r.top_suggestion or r.token
            print(f"{r.token}\t->\t{top}\t({label}, confidence={r.confidence:.2f})")
        return 0

    corrected = checker.correct_text(src_text)

    if args.outfile is None:
        sys.stdout.write(corrected)
    else:
        args.outfile.write_text(corrected, encoding="utf-8")
        print(f"Written corrected output to: {args.outfile}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(cli())
