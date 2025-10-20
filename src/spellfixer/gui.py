#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=================================================================== 
Project: Python Spelling Checker & Corrector 
File: gui.py 
Author: Mobin Yousefi (GitHub: github.com/mobinyousefi) 
Created: 2025-10-20 
Updated: 2025-10-20 
License: MIT License (see LICENSE file for details)
=================================================================== 

Description: 
Tkinter desktop GUI for interactive spell checking and correction.
Provides live per‑token suggestions and a one‑click "Correct All".

Usage: 
python -m spellfixer.gui

Notes: 
- Keeps UI responsive by debouncing key events.
- Uses Text widget tags to highlight misspellings.

===================================================================
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
import time
from typing import Optional

from .spellchecker import SpellChecker


_DEBOUNCE_MS = 250


class SpellFixerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("SpellFixer — Python Spelling Checker & Corrector")
        self.geometry("900x600")

        self.checker = SpellChecker()
        self._after_id: Optional[str] = None

        # Layout
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)

        title = ttk.Label(self, text="SpellFixer", font=("Segoe UI", 16, "bold"))
        subtitle = ttk.Label(self, text="Type or paste text below. Live suggestions appear on the right.")
        title.grid(row=0, column=0, columnspan=2, sticky="w", padx=12, pady=(12, 0))
        subtitle.grid(row=0, column=0, columnspan=2, sticky="w", padx=12, pady=(0, 8))

        # Editor
        self.text = tk.Text(self, wrap="word", undo=True, font=("Consolas", 12))
        self.text.grid(row=1, column=0, sticky="nsew", padx=(12, 6), pady=12)
        self.text.bind("<KeyRelease>", self._on_change)

        # Suggestions panel
        right = ttk.Frame(self)
        right.grid(row=1, column=1, sticky="nsew", padx=(6, 12), pady=12)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)

        self.btn_correct = ttk.Button(right, text="Correct All", command=self._correct_all)
        self.btn_suggest = ttk.Button(right, text="Refresh Suggestions", command=self._refresh)
        self.btn_copy = ttk.Button(right, text="Copy Corrected", command=self._copy_corrected)
        self.btn_clear = ttk.Button(right, text="Clear", command=self._clear)

        self.btn_correct.grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 6))
        self.btn_suggest.grid(row=0, column=0, sticky="e", padx=4, pady=(0, 6))
        self.btn_copy.grid(row=0, column=0, sticky="w", padx=4, pady=(0, 6))
        self.btn_clear.grid(row=0, column=0, sticky="", padx=4, pady=(0, 6))

        self.tree = ttk.Treeview(right, columns=("token", "suggestion", "confidence"), show="headings")
        self.tree.heading("token", text="Token")
        self.tree.heading("suggestion", text="Suggestion")
        self.tree.heading("confidence", text="Conf")
        self.tree.column("token", width=140)
        self.tree.column("suggestion", width=160)
        self.tree.column("confidence", width=60, anchor="e")
        self.tree.grid(row=1, column=0, sticky="nsew")

        self.status = ttk.Label(self, text="Ready", anchor="w")
        self.status.grid(row=2, column=0, columnspan=2, sticky="ew", padx=12, pady=(0, 8))

        # Tag styles
        self.text.tag_configure("misspelled", underline=True, foreground="#b00020")

        # Seed sample text
        self.text.insert("1.0", "Ths is a smaple txt with errrs. Type here …")
        self._refresh()

    # --------------------- event handlers --------------------- #
    def _on_change(self, _event=None) -> None:
        if self._after_id:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
        self._after_id = self.after(_DEBOUNCE_MS, self._refresh)

    def _refresh(self) -> None:
        text = self.text.get("1.0", "end-1c")
        start_time = time.time()
        suggestions = self.checker.suggest_tokens(text)
        elapsed = (time.time() - start_time) * 1000

        # Update tree
        for r in self.tree.get_children():
            self.tree.delete(r)
        for s in suggestions:
            if not s.is_word:
                continue
            if s.is_misspelled:
                self.tree.insert("", "end", values=(s.token, s.top_suggestion, f"{s.confidence:.2f}"))

        # Update highlights
        self.text.tag_remove("misspelled", "1.0", "end")
        idx = "1.0"
        for s in suggestions:
            token = s.token
            end_idx = self.text.search(repr(token), idx)
            # We can't rely on search here; instead scan manually.
            # Simpler: step through text by token lengths.
            pass
        # Manual scanning by positions
        self.text.tag_remove("misspelled", "1.0", "end")
        cur = 0
        content = text
        for s in suggestions:
            span = (cur, cur + len(s.token))
            if s.is_misspelled and s.is_word:
                start = f"1.0+{span[0]}c"
                end = f"1.0+{span[1]}c"
                self.text.tag_add("misspelled", start, end)
            cur += len(s.token)

        self.status.config(text=f"Found {sum(1 for s in suggestions if s.is_misspelled)} issues • {elapsed:.1f} ms")

    def _correct_all(self) -> None:
        text = self.text.get("1.0", "end-1c")
        corrected = self.checker.correct_text(text)
        self.text.delete("1.0", "end")
        self.text.insert("1.0", corrected)
        self._refresh()

    def _copy_corrected(self) -> None:
        text = self.text.get("1.0", "end-1c")
        corrected = self.checker.correct_text(text)
        self.clipboard_clear()
        self.clipboard_append(corrected)
        messagebox.showinfo("Copied", "Corrected text copied to clipboard.")

    def _clear(self) -> None:
        self.text.delete("1.0", "end")
        self._refresh()


def main() -> None:
    app = SpellFixerApp()
    app.mainloop()


if __name__ == "__main__":  # pragma: no cover
    main()
