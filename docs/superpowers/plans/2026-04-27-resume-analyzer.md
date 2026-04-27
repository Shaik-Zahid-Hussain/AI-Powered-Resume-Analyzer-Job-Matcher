# Resume Analyzer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a runnable Flask resume analyzer from the README-only project.

**Architecture:** Split the project into focused modules: `analyzer.py` for scoring, `document_utils.py` for text extraction, and `app.py` for the web route. The frontend is a single form and results panel rendered by Jinja.

**Tech Stack:** Python, Flask, PyMuPDF, python-docx, pytest, HTML, CSS.

---

### Task 1: Analysis Core

**Files:**
- Create: `analyzer.py`
- Test: `tests/test_analyzer.py`

- [x] Create pure-Python helpers for text normalization, keywords, scoring, and suggestions.
- [x] Add unit tests that verify matching behavior without requiring Flask.
- [x] Run analyzer tests.

### Task 2: Document Extraction

**Files:**
- Create: `document_utils.py`

- [x] Add extraction support for `.pdf`, `.docx`, and `.txt`.
- [x] Return clear validation errors for unsupported or unreadable files.

### Task 3: Flask Web App

**Files:**
- Create: `app.py`
- Create: `templates/index.html`
- Create: `static/style.css`
- Create: `requirements.txt`

- [x] Add a single `/` route with GET and POST handling.
- [x] Wire resume upload plus pasted or uploaded job description.
- [x] Render score, missing skills, matched skills, and suggestions.
- [x] Add dependencies needed to install and run the project.

### Task 4: Verification

**Files:**
- Read: `README.md`

- [ ] Run Python compile checks for created modules.
- [ ] Run unit tests if pytest is available.
- [ ] Start the Flask app or provide the exact run command if dependencies are missing.
