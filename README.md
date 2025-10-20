# Python Spelling Checker & Corrector

A clean, production‑ready Python project that provides:

* A reusable spell‑correction library (`spellfixer`) built around TextBlob
* A desktop GUI built with Tkinter
* A small CLI tool for quick corrections in the terminal
* Tests, CI‑friendly structure, and packaging via `pyproject.toml`

---

## Features

* Word‑level suggestions with confidence scores
* Whole‑text correction (keeps punctuation & whitespace)
* GUI with live suggestions and one‑click correction
* CLI: pipe text or pass a file and get corrected output
* Modular design for future swap‑in of SymSpell/wordfreq/etc.

---

## Project Structure

```
spellfixer/
├─ src/
│  └─ spellfixer/
│     ├─ __init__.py
│     ├─ main.py            # CLI entry point
│     ├─ gui.py             # Tkinter desktop app
│     └─ spellchecker.py    # Core correction logic
├─ tests/
│  └─ test_spellchecker.py
├─ .editorconfig
├─ .gitignore
├─ LICENSE
├─ pyproject.toml
├─ README.md
└─ requirements.txt
```

---

## Quickstart

### 1) Create & activate a virtual environment

```bash
python -m venv .venv
# Windows
. .venv/Scripts/activate
# macOS/Linux
source .venv/bin/activate
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
# Optional: download TextBlob corpora (for better accuracy)
python -m textblob.download_corpora
```

> **Note**
> TextBlob works out of the box for many cases, but downloading corpora improves results.

### 3) Run the GUI app

```bash
python -m spellfixer.gui
```

### 4) Use the CLI

```bash
# Correct a string
python -m spellfixer "This is a smaple txt with errrs."

# Pipe from stdin
echo "anothr exmple" | python -m spellfixer

# Correct a file
python -m spellfixer --infile samples/input.txt --outfile out.txt
```

---

## Library Usage

```python
from spellfixer.spellchecker import SpellChecker

checker = SpellChecker()
text = "Ths is a smaple txt."
corrected = checker.correct_text(text)
print(corrected)

# Per‑token suggestions
for item in checker.suggest_tokens(text):
    print(item.token, item.is_misspelled, item.top_suggestion, item.confidence)
```

---

## Testing

```bash
pip install -r requirements.txt
pytest -q
```

---

## Packaging & Installation (editable)

```bash
pip install -e .
```

This installs the package in editable mode so you can run `python -m spellfixer` anywhere.

---

## Design Notes

* **Separation of concerns**: GUI/CLI are thin layers over `SpellChecker`.
* **Deterministic tokenization**: whitespace/punctuation preserved when reconstructing corrected text.
* **Replaceable backend**: a single class encapsulates TextBlob calls so you can later plug in SymSpell or custom dictionaries.

---

## License

MIT — see `LICENSE` for details.
