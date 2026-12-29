# ags-open-office-skill

> Version: **0.1.6** · License: MIT

A fine-grained Office automation Skill for AI Agents and Sandbox environments.

## Positioning

This is **not** a fixed Office template generator. It combines:

1. **Complete atomic capabilities** — precise DOCX/PPTX/XLSX/PDF operations;
2. **A small set of real-world scenario SOPs** — covering most Office work through composition;
3. **Inspection & quality** — structural checks, PDF assertions, render audit and local repair.

Scenario SOPs guide the Agent's work method; they do not replace or reduce the atomic capability layer.

## Unified methodology

Human-facing model:

```text
Understand → Structure → Operate → Validate → Deliver
```

Agent execution protocol:

```text
Understand → Inspect → Classify → Plan → Execute → Validate → Deliver
```

Classify work with `Generate / Edit / Analyze / Transform / Convert / Workflow`, then route to the smallest useful set of scenario SOPs. Core rules: **Read Before Write**, **Minimal Change**, **Evidence First**, and **Transform ≠ Convert**.

Formal delivery uses a shared validation contract: **Content / Data / Structure / Visual**. Cross-file workflows should maintain shared facts so metrics and conclusions remain consistent between XLSX, DOCX, PPTX and PDF outputs.

## Quick Start

```bash
python3 auto/init.py
export PATH="$HOME/.local/bin:$PATH"
office-run scripts/common/smoke.py
```

## Real-work routing

```text
real task
  → choose 1 primary SOP
  → optionally add 0~2 companion SOPs
  → compose atomic scripts
  → inspect / audit / render
  → precise local repair
```

Do not create a fixed workflow for every file sequence. For example, “analyze Excel → Word report → PPT” is normally a composition of the data-analysis, document-creation, presentation-creation and quality SOPs.

See [`references/sop/README.md`](references/sop/README.md).

## Complete core scripts

### DOCX
- `scripts/docx/create.py`
- `scripts/docx/inspect.py` — use `--deep` for run/numbering/section/header-footer/table-layout diagnosis
- `scripts/docx/retype.py` — paragraph role/style/outline remapping with explicit selectors and dry-run
- `scripts/docx/edit.py` — includes fixed table grid layout, CJK font mapping, sections, header/footer and PAGE fields
- `scripts/docx/format.py`
- `scripts/docx/replace.py`

### XLSX
- `scripts/xlsx/create.py`
- `scripts/xlsx/inspect.py`
- `scripts/xlsx/analyze.py`
- `scripts/xlsx/edit.py`
- `scripts/xlsx/format.py`

### PPTX
- `scripts/pptx/create.py` — composable textbox/rect/image/table/chart primitives
- `scripts/pptx/inspect.py`
- `scripts/pptx/edit.py`
- `scripts/pptx/format.py`
- `scripts/pptx/audit.py`

### PDF / Conversion / Quality
- `scripts/pdf/*`
- `scripts/convert/*`
- `scripts/quality/check_pdf.py` — whitespace-normalized text checks + optional bbox margin assertions
- `scripts/quality/render_review.py`
- `scripts/quality/render_audit.py`
- `scripts/quality/verify.py` — cached rendering; optional persistent `--artifacts-dir`
- `scripts/quality/compare_docs.py` — content fidelity comparison across DOCX/PPTX/XLSX/PDF
- `scripts/quality/layout_consistency.py` — same-style drift and heading safety signals

## Core scenario coverage

- spreadsheet analysis and reporting;
- spreadsheet cleaning and report organization;
- document creation from source material;
- existing document revision and polish;
- presentation creation from analysis/reports/material;
- existing presentation rework and polish;
- multi-source material integration;
- format conversion and delivery;
- reusable quality inspection and local repair.

The Skill author feedback/improvement SOP is human-triggered only.

## Recommended behavior

```text
inspect → understand task → select SOP → compose precise operations → verify → render → local revision
```

Prefer local edits over whole-file regeneration. Creation specs are structures, not fixed business templates.

## Runtime

Python dependencies are installed offline-first from bundled wheels. `office-python` and `office-run` automatically inject the runtime path. Use `runtime_probe.py` when environment discovery is needed.

## License

Skill source is MIT. Bundled third-party wheels keep their upstream licenses; see `THIRD_PARTY_NOTICES.md`.

## 0.1.6 focus

0.1.6 strengthens existing-document intelligence: paragraph role retyping, numbering diagnostics, cross-format fidelity comparison, layout-consistency signals, reusable render artifacts, and runtime capability probing. It intentionally does not add business-specific document templates or duplicate the existing init ready-cache path.
