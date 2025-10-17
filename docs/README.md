# Intelligent Form Agent (IFA)

An Intelligent Form Agent that loads forms (text, PDF, DOCX), extracts key fields, answers questions per-form and across multiple forms, and generates concise summaries and aggregates.

## Features
- Loaders for `.txt`, `.md`, `.pdf`, `.docx`
- Regex-based field extraction (name, email, phone, dates, invoice fields, IDs)
- Retrieval-based QA for a single form using TF‑IDF sentence search
- Cross-form QA and aggregate summarization
- CLI for extraction, QA, summarization, and demo

## Quickstart

### 1) Environment
Create a virtual environment (Python 3.10+ recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Sample Data
The `data/` folder contains sample forms, e.g. `invoice_001.txt`, `intake_form.txt`.

### 3) CLI Usage

- Extract fields from files or directories:

```bash
python -m ifa.cli extract data
```

- Ask a question about each form:

```bash
python -m ifa.cli qa "What is the invoice number?" data
```

- Ask a question across all forms:

```bash
python -m ifa.cli qa-all "What is the total amount due?" data
```

- Summarize each form:

```bash
python -m ifa.cli summarize data
```

- Summarize across all forms:

```bash
python -m ifa.cli summarize-all data
```

- Run demo to generate artifacts in `docs/demo_outputs/`:

```bash
python -m ifa.cli demo --data-dir data --out-dir docs/demo_outputs
```

## Tests

```bash
pytest -q
```

## Design Notes
- A lightweight, deterministic baseline using TF‑IDF for QA ensures portability.
- Extraction is pattern-based with overridable custom patterns.
- Summaries combine extracted fields and salient TF‑IDF sentences.
- The system is modular for future upgrades (LLMs, layout-aware parsing, UI).
