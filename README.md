# bibdoctor — Zero-Dependency BibTeX & DOI Verifier CLI

[![PyPI](https://img.shields.io/pypi/v/bibdoctor.svg)](https://pypi.org/project/bibdoctor/)
[![CI](https://github.com/yusufkepir/bibdoctor/actions/workflows/ci.yml/badge.svg)](https://github.com/yusufkepir/bibdoctor/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Dependencies: Zero](https://img.shields.io/badge/Dependencies-Zero-10b981.svg)](#)

**bibdoctor** is a lightweight, **zero-dependency** Python tool that scans your LaTeX/BibTeX (`.bib`) bibliography files to catch **broken or fabricated DOIs, mismatched titles, duplicate references, and missing fields** — before a journal reviewer or thesis committee does.

### What does it do in plain English?
When you write a thesis or research paper, `.bib` files easily get messy (duplicate citations, `https://doi.org/` prefixes, missing years, or AI-hallucinated DOIs). **bibdoctor** checks every reference in seconds:
- **Catches duplicate keys & near-duplicate titles** (fuzzy similarity matching)
- **Flags missing required fields** (`author`, `title`, `year`, `journal`, `doi`)
- **Normalizes messy DOIs** (`https://doi.org/10.xxxx` → `10.xxxx`)
- **Live CrossRef API Check (`--verify-doi`):** Confirms every DOI actually exists and checks whether the real paper title matches your `.bib` entry!
- **Auto-Cleans & Exports:** Saves a repaired `.bib` file plus a clean Markdown audit table (`report.md`).
- **Zero `pip install` required:** Uses 100% Python Standard Library!

---

## Easy Setup Guide (Step-by-Step)

### Option A: Traditional Setup (1 Command via PyPI, or Zero-Install Clone)

**Fastest way (PyPI):**
```bash
pip install bibdoctor
bibdoctor check references.bib --verify-doi
```

**Or run directly from source (zero `pip install` needed!):**

1. **Install Python 3.10+** from [python.org](https://www.python.org/downloads/) *(on Windows, check **"Add Python to PATH"**)*.
2. **Open your terminal** and clone the repo:
   ```bash
   git clone https://github.com/yusufkepir/bibdoctor.git
   cd bibdoctor
   ```
3. **Run it right now** on the included sample bibliography (`examples/sample_references.bib`):
   - **Fast Offline Audit:**
     ```bash
     python -m bibdoctor check examples/sample_references.bib
     ```
   - **Live CrossRef DOI Verification:**
     ```bash
     python -m bibdoctor check examples/sample_references.bib --verify-doi
     ```
   - **Auto-Clean & Save Repaired `.bib` + Markdown Report:**
     ```bash
     python -m bibdoctor fix examples/sample_references.bib --out cleaned.bib --report report.md
     ```

---

### Option B: One-Sentence Setup with AI Coding Agents

If you use **Antigravity**, **OpenAI Codex**, or **Claude Code**, just paste one sentence:

#### With Google Antigravity
> *"Clone https://github.com/yusufkepir/bibdoctor, run `python tests/test_bibdoctor.py` to verify all tests pass, and audit `examples/sample_references.bib` with `python -m bibdoctor check examples/sample_references.bib --verify-doi`."*

#### With OpenAI Codex (`codex`)
> *"Clone https://github.com/yusufkepir/bibdoctor, run `python tests/test_bibdoctor.py`, and use `python -m bibdoctor fix` to clean my `.bib` file and generate a Markdown audit report."*

#### With Claude Code (`claude`)
> *"Clone https://github.com/yusufkepir/bibdoctor, verify `python tests/test_bibdoctor.py`, and run `python -m bibdoctor check --verify-doi` on my bibliography."*

---

## Running Tests
```bash
python tests/test_bibdoctor.py
```

---

## Citation & License
Released under the [MIT License](LICENSE). If you use **bibdoctor** in your academic workflow, please cite it using [`CITATION.cff`](CITATION.cff).

---

## Free & Open-Source Scientific Suite

Explore all zero-install browser tools and Python packages (MIT licensed, no login, no data uploads):

| Category | Tools |
| :--- | :--- |
| **Publishing & Statistics** | [figprep](https://yusufkepir.github.io/figprep/) · [labstats](https://yusufkepir.github.io/labstats/) · [sciplot-free](https://yusufkepir.github.io/sciplot-free/) · [curvegrab](https://yusufkepir.github.io/curvegrab/) · [bibdoctor](https://github.com/yusufkepir/bibdoctor) · [scicheck](https://yusufkepir.github.io/scicheck/) |
| **Thermal & Spectroscopy** | [dma-insight](https://yusufkepir.github.io/dma-insight/) · [dsc-insight](https://yusufkepir.github.io/dsc-insight/) · [ftir-insight](https://yusufkepir.github.io/ftir-insight/) · [tga-insight](https://yusufkepir.github.io/tga-insight/) |
| **Mechanics, SEM & Composites** | [tensile-insight](https://yusufkepir.github.io/tensile-insight/) · [tensilelab (PyPI)](https://github.com/yusufkepir/tensilelab) · [impactgraph (PyPI)](https://github.com/yusufkepir/impactgraph) · [sem-measure](https://yusufkepir.github.io/sem-measure/) · [composite-mix](https://yusufkepir.github.io/composite-mix/) · [polyphase-lab](https://yusufkepir.github.io/polyphase-lab/) |

> **Feedback & Use:** These tools are actively being improved — feel free to use them with or without acknowledgement (no DOI required). Found a bug or have a feature request? Please open an issue on GitHub!
