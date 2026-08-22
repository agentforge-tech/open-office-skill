---
name: open-office-skill
description: Fine-grained Office operations for AI Agents, combining complete composable DOCX/PPTX/XLSX/PDF capabilities with a small set of real-world scenario SOPs, conversion, rendering, and quality verification.
license: MIT
---

# Open Office Expert

Use this Skill for Word, Excel, PowerPoint, PDF, and cross-format office work.

## Core positioning

This Skill is **not a fixed template generator**. Treat it as an Office expert with three layers:

1. **Atomic capabilities** — complete, precise operations that can be composed dynamically.
2. **Inspection & quality** — inspect, audit, machine assertions, render review and local repair.
3. **Scenario SOPs** — a small set of real-world work methods that cover most Office tasks and tell the Agent how to observe, decide, operate, verify, and revise.

The routing principle is:

```text
real task → choose 1 primary SOP → optionally add 0~2 companion SOPs → compose atomic capabilities → verify → local repair
```

Do not create a new workflow merely because file formats are combined differently. `XLSX → DOCX → PPTX` is normally a composition of existing SOPs, not a dedicated fixed workflow. A scenario SOP must not force fixed business metrics, chapter counts, colors, layouts, page counts, or business templates unless the user explicitly requests them.

## Operating principles

1. Preserve the original file unless the user explicitly asks to overwrite it.
2. **Inspect before editing.** Understand structure, styles, tables, formulas, shapes, images, and constraints first.
3. Prefer a **local precise edit** over recreating an entire document.
4. Prefer Skill atomic scripts over generating large ad-hoc `python-docx` / `openpyxl` / `python-pptx` programs.
5. Use `create.py` when building from scratch; use `edit.py` when changing an existing asset; use `format.py` only for justified global normalization.
6. Preserve formulas, relationships, metadata, and intentional branding unless the task requires changing them.
7. For layout-sensitive work, use the quality loop: structured edit → inspect/audit → PDF machine check → PNG render review → local revision.
8. Never claim pixel-perfect fidelity without rendering and inspecting the output.
9. Do not execute embedded macros.
10. Keep temporary files under `/workspace/.agenthub-office/tmp` where practical.

## Agent Quick Start

```bash
python3 auto/init.py
export PATH="$HOME/.local/bin:$PATH"
office-run <skill根目录>/scripts/common/smoke.py
```

The initializer is offline-first and multi-architecture aware. It writes launchers to `$HOME/.local/bin` and a runtime report under `~/.sandbox-agent/reports/open-office-skill/`.

Use runtime discovery instead of hardcoding paths:

```bash
office-run <skill根目录>/scripts/common/runtime_probe.py
```

## Choose the working mode

### A. Existing file needs a precise change

Use:

```text
inspect → edit.py operations → inspect/audit → quality check
```

Do **not** regenerate the whole file just because one paragraph, cell, table, formula, or shape must change.

### B. New file must be created from source material

Use:

```text
understand source → plan content → create.py → targeted edit.py refinements → quality check
```

Creation specs are structures, not business templates. Determine headings, tables, charts, and slides from the task.

### C. Existing file needs broad normalization

Inspect first. If the document genuinely lacks a coherent style, use `format.py`; otherwise use `edit.py` for selective changes to preserve intentional branding.

## Atomic capability routing

### DOCX

- Create: `scripts/docx/create.py`
- Inspect: `scripts/docx/inspect.py`
- **Fine-grained edit: `scripts/docx/edit.py`**
- Global formatting: `scripts/docx/format.py`
- Text replacement: `scripts/docx/replace.py`

`docx/edit.py` supports paragraph insertion/deletion/text, paragraph formatting, run typography, table cell edits/rows/merges, margins, pictures, headings, and page breaks.

Example:

```json
[
  {"op":"set_paragraph_text","paragraph":3,"text":"新的结论"},
  {"op":"set_run_format","paragraph":3,"run":0,"bold":true,"size_pt":12},
  {"op":"set_cell","table":0,"row":1,"col":2,"text":"已完成"}
]
```

```bash
office-run scripts/docx/edit.py input.docx ops.json output.docx
```

### XLSX

- Create: `scripts/xlsx/create.py`
- Inspect: `scripts/xlsx/inspect.py`
- **Generic analysis/profile: `scripts/xlsx/analyze.py`**
- **Fine-grained edit: `scripts/xlsx/edit.py`**
- Global report formatting: `scripts/xlsx/format.py`

`xlsx/analyze.py` provides generic column profiling (types, nulls, uniqueness, distributions, numeric/date stats and quality signals) without imposing business KPIs.

`xlsx/edit.py` supports cell values/formulas, range writes, row/column insert/delete, merge/unmerge, style, width/height, freeze panes, filters, gridlines, sheet management, and basic charts.

Example:

```json
[
  {"op":"set_formula","sheet":"汇总","cell":"F2","formula":"SUM(B2:E2)"},
  {"op":"set_style","sheet":"汇总","range":"A1:F1","font":{"bold":true},"fill":"EDEDED"},
  {"op":"set_column_width","sheet":"汇总","column":"F","width":18}
]
```

### PPTX

- Create: `scripts/pptx/create.py` — composable `textbox / rect / image / table / chart` primitives; legacy `title + bullets` remains supported
- Inspect: `scripts/pptx/inspect.py`
- **Fine-grained edit: `scripts/pptx/edit.py`**
- Global typography normalization: `scripts/pptx/format.py`
- Layout audit: `scripts/pptx/audit.py`

`pptx/create.py` accepts optional user-provided style tokens but does not impose built-in corporate themes or KPI templates. Compose higher-level layouts from primitives.

`pptx/edit.py` supports shape text, typography, move/resize, text boxes, images, shape deletion, and slide addition.

Example:

```json
[
  {"op":"set_shape_text","slide":2,"shape":1,"text":"核心结论"},
  {"op":"move_resize","slide":2,"shape":1,"left_in":0.8,"top_in":0.5,"width_in":5.2},
  {"op":"set_text_style","slide":2,"shape":1,"size_pt":26,"bold":true}
]
```

### PDF

- Inspect: `scripts/pdf/inspect.py`
- Create: `scripts/pdf/create.py`
- Merge: `scripts/pdf/merge.py`
- Split: `scripts/pdf/split.py`
- Watermark/page numbering: `scripts/pdf/stamp.py`

PDF is fixed-layout. For complex reflow, reconstruct in a structured source format and export a new PDF rather than pretending arbitrary PDF text can be safely reflowed in place.

### Conversion and rendering

- Pandoc conversion: `scripts/convert/pandoc_convert.py`
- LibreOffice conversion: `scripts/convert/office_convert.py` — collision-safe by default (`--on-conflict suffix-source`)
- PDF page rendering: `scripts/convert/render_pdf.py`
- Render boundary audit: `scripts/quality/render_audit.py`
- Generic delivery verification: `scripts/quality/verify.py`

Use Pandoc for text-centric semantic conversion and LibreOffice for fidelity-oriented Office conversion.

## Scenario SOP routing

Route by the **real work method**, not by file extension. Read only the primary SOP and the minimum companion SOPs required.

| Real user intent | Primary SOP | Typical companion SOPs |
|---|---|---|
| Analyze spreadsheet data, discover patterns, produce findings/report | `spreadsheet-analysis-to-report.md` | document creation / presentation creation / quality |
| Clean, standardize, validate, or organize a workbook | `spreadsheet-cleaning-and-standardization.md` | quality / conversion |
| Create a new Word report/plan/summary from source material | `document-creation-from-materials.md` | multi-source integration / quality |
| Revise, polish, or reformat an existing Word file | `document-polish-and-revision.md` | quality |
| Create a presentation from analysis, reports, notes, PDFs, or other material | `analysis-to-presentation.md` | multi-source integration / quality |
| Rework or polish an existing presentation | `presentation-rework-and-polish.md` | quality |
| Combine multiple heterogeneous Office/PDF/image sources into one deliverable | `multi-source-material-integration.md` | document creation or presentation creation / quality |
| Convert formats, merge/split/stamp PDFs, prepare final delivery formats | `office-format-conversion-and-delivery.md` | quality |

### Companion SOP

Use [`references/sop/office-quality-and-local-repair.md`](references/sop/office-quality-and-local-repair.md) whenever the task is layout-sensitive, data-sensitive, or a formal deliverable. It validates existing output and drives precise local repair; it does not decide business content.

### Composition examples

```text
"分析 Excel，给我 Word 报告，再做 PPT"
  primary: spreadsheet-analysis-to-report
  companion: document-creation-from-materials + analysis-to-presentation
  final gate: office-quality-and-local-repair

"把多个 Excel/Word/PDF 整理成一份汇报"
  primary: multi-source-material-integration
  companion: analysis-to-presentation + office-quality-and-local-repair

"优化现有 PPT 第 6 页和整体一致性"
  primary: presentation-rework-and-polish
  companion: office-quality-and-local-repair
```

Do not invent a dedicated SOP for each industry, report name, metric set, or file-format sequence. Add a new core SOP only when repeated real cases reveal a genuinely different work method that cannot be covered cleanly by composition.

Full index: [`references/sop/README.md`](references/sop/README.md).

- [`references/sop/spreadsheet-analysis-to-report.md`](references/sop/spreadsheet-analysis-to-report.md)
- [`references/sop/spreadsheet-cleaning-and-standardization.md`](references/sop/spreadsheet-cleaning-and-standardization.md)
- [`references/sop/document-creation-from-materials.md`](references/sop/document-creation-from-materials.md)
- [`references/sop/document-polish-and-revision.md`](references/sop/document-polish-and-revision.md)
- [`references/sop/analysis-to-presentation.md`](references/sop/analysis-to-presentation.md)
- [`references/sop/presentation-rework-and-polish.md`](references/sop/presentation-rework-and-polish.md)
- [`references/sop/multi-source-material-integration.md`](references/sop/multi-source-material-integration.md)
- [`references/sop/office-format-conversion-and-delivery.md`](references/sop/office-format-conversion-and-delivery.md)
- Companion quality SOP: [`references/sop/office-quality-and-local-repair.md`](references/sop/office-quality-and-local-repair.md)
- **Human-triggered improvement review:** only when a Skill author explicitly asks to review/feedback/extract Skill improvements from the current Agent context, read [`references/sop/skill-feedback-and-improvement.md`](references/sop/skill-feedback-and-improvement.md); never auto-trigger it during normal Office tasks.

SOP rule: **stable work methods, dynamic task decisions, complete atomic capabilities.**

## Quality workflow

For layout-sensitive DOCX/PPTX/XLSX work:

1. Save an edited copy.
2. Re-inspect important structure and values.
3. Convert to PDF with collision-safe `office_convert.py`, or use `quality/verify.py` for an existing DOCX/PPTX/PDF.
4. For PPTX, use `pptx/audit.py` for structural bounds/overlap checks.
5. Use `quality/render_audit.py` for rendered content-boundary checks.
6. When layout is visually sensitive, render PNG and inspect clipping, awkward page breaks, whitespace, distorted images, and unreadable tables.
7. Fix only the problematic source area where possible.
8. Re-render until acceptable.

## Runtime cache

A successful `auto/init.py` writes a ready cache keyed by `requirements.txt` hash and architecture. Use `--force-check` when a complete dependency re-verification is required.

## Fidelity boundaries

Treat macros, SmartArt, complex animations, tracked changes, comments, advanced Excel features, and unsupported OOXML relationships as fidelity-sensitive. Keep backups before low-level modifications and report any known limitation.
