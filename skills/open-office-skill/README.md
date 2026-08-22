# open-office-skill

> Version: **0.1.1** · License: MIT

A fine-grained Office automation Skill for AI Agents and Sandbox environments.

## What this Skill is

This is **not** a fixed Office template generator. It provides three layers:

1. **Atomic capabilities** — precise DOCX/PPTX/XLSX/PDF operations.
2. **Inspection & quality** — structure inspection, audit, PDF assertions and rendering.
3. **Scenario SOPs** — real office work procedures that guide Agent decisions without fixing the output template.

## Quick Start

```bash
python3 auto/init.py
export PATH="$HOME/.local/bin:$PATH"
office-run scripts/common/smoke.py
```

## Core scripts

### DOCX
- `scripts/docx/create.py`
- `scripts/docx/inspect.py`
- `scripts/docx/edit.py` — fine-grained operations
- `scripts/docx/format.py`
- `scripts/docx/replace.py`

### XLSX
- `scripts/xlsx/create.py`
- `scripts/xlsx/inspect.py`
- `scripts/xlsx/edit.py` — fine-grained operations
- `scripts/xlsx/format.py`

### PPTX
- `scripts/pptx/create.py`
- `scripts/pptx/inspect.py`
- `scripts/pptx/edit.py` — fine-grained operations
- `scripts/pptx/format.py`
- `scripts/pptx/audit.py`

### PDF / Conversion / Quality
- `scripts/pdf/*`
- `scripts/convert/*`
- `scripts/quality/check_pdf.py`
- `scripts/quality/render_review.py`

## Scenario SOPs

See [`references/sop/README.md`](references/sop/README.md). SOPs describe real-world working stages and decisions, not fixed metrics, layouts, colors or chapter templates.

## Fine-grained editing

Each `edit.py` consumes a JSON list of operations, enabling the Agent to inspect a file, choose only the required changes, apply them, and verify the result.

Example:

```bash
office-run scripts/xlsx/edit.py input.xlsx operations.json output.xlsx
```

The recommended workflow is:

```text
inspect → decide → precise edit → verify → render → local revision
```

## Runtime

Python dependencies are installed offline-first from bundled wheels. `office-python` and `office-run` automatically inject the runtime path. Use `runtime_probe.py` when environment discovery is needed.

## License

Skill source is MIT. Bundled third-party wheels keep their upstream licenses; see `THIRD_PARTY_NOTICES.md`.
