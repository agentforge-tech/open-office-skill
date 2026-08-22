---
name: open-office-skill
description: Fine-grained Office operations for AI Agents, combining complete composable DOCX/PPTX/XLSX/PDF capabilities with a small set of real-world scenario SOPs, conversion, rendering, and quality verification.
license: MIT
---

# Open Office Expert

Use this Skill for Word, Excel, PowerPoint, PDF, and cross-format office work.

## Core positioning

This Skill is **not a fixed Office template generator**. It is a three-layer Office capability system:

1. **Scenario SOP Layer** — a small set of real-world work methods distilled from repeated cases;
2. **Atomic Office Engine** — complete, precise, composable DOCX / XLSX / PPTX / PDF operations;
3. **Validation & Repair Layer** — content/data/structure/visual checks plus precise local repair.

The human-facing idea is simple:

```text
Understand → Structure → Operate → Validate → Deliver
```

The Agent-facing execution protocol is stricter:

```text
Understand → Inspect → Classify → Plan → Execute → Validate → Deliver
```

Read [`references/sop/office-unified-execution-protocol.md`](references/sop/office-unified-execution-protocol.md) when the task is complex or cross-format.

## Task models

Classify the task using one or more of:

- `Generate` — create a new deliverable;
- `Edit` — modify an existing file;
- `Analyze` — derive evidence-backed findings from data/material;
- `Transform` — understand and reorganize information into a new expression form;
- `Convert` — fidelity-oriented format conversion;
- `Workflow` — multi-file or multi-stage Office work.

Task models are **routing labels, not fixed workflows**. Do not build six monolithic scripts around them.

## Core execution principles

1. **Read Before Write.** When an input file exists, inspect the relevant structure before editing or rebuilding it.
2. **Minimal Change for Edit.** Default to `Inspect → Locate → Patch → Validate`; do not regenerate an entire file for a local request.
3. **Evidence First for Analyze.** Keep `Data → Fact → Calculation → Insight → Recommendation` traceable; unsupported causes remain hypotheses.
4. **Transform ≠ Convert.** Convert preserves; Transform understands, extracts, restructures and re-expresses.
5. Preserve the original file unless the user explicitly asks to overwrite it.
6. Prefer Skill atomic scripts over generating large ad-hoc `python-docx` / `openpyxl` / `python-pptx` programs.
7. Use `create.py` when building from scratch; use `edit.py` for targeted changes; use `format.py` only for justified global normalization. `format.py` is **not** a repair engine for mixed Run formatting, merged/nested table corruption, section-orientation conflicts, or header/footer inconsistencies.
8. Preserve formulas, relationships, metadata, and intentional branding unless the task requires changing them.
9. Never claim pixel-perfect fidelity without rendering and inspecting layout-sensitive output.
10. Do not execute embedded macros.

## Validation contract

A file being saved successfully does **not** mean the task succeeded. Validate the dimensions required by the task:

- **Content** — text, facts, names, dates, conclusions;
- **Data** — numbers, formulas, totals, units, chart sources, metric definitions;
- **Structure** — document/sheet/slide/page structure and relationships;
- **Visual** — rendered readability, overflow, overlap, clipping, page breaks, fonts and image distortion.

Use `Execute → Validate → Local Repair → Validate → Deliver` until the required dimensions pass.

## Workflow consistency

For multi-file workflows, maintain shared facts across deliverables: entity, metric, value, unit, time range, calculation definition, source and conclusion. Do not independently re-summarize the same numbers for Word, PPT and PDF if that can cause drift.

## Scenario routing rule

```text
real task
  → classify task model(s)
  → choose 1 primary scenario SOP
  → optionally add the minimum companion SOPs
  → compose atomic capabilities
  → validate
  → precise local repair
```

Do not create a new workflow merely because file formats are combined differently. `XLSX → DOCX → PPTX` is normally a composition of existing SOPs, not a dedicated fixed workflow. A scenario SOP must not force fixed business metrics, chapter counts, colors, layouts, page counts, or business templates unless the user explicitly requests them.

## Agent Quick Start

```bash
python3 auto/init.py
export PATH="$HOME/.local/bin:$PATH"
office-run <skill根目录>/scripts/common/smoke.py
```

The initializer is offline-first and multi-architecture aware. It writes launchers to `$HOME/.local/bin` and a runtime report under `~/.sandbox-agent/reports/open-office-skill/`.

Use runtime discovery instead of hardcoding paths. The probe also reports system-tool capabilities/degraded modes; it does not install OS packages:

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
- Inspect: `scripts/docx/inspect.py` (`--deep` for Run formatting, numbering diagnostics, section/header/footer, table merge/grid/nesting and anomaly signals)
- Role remapping: `scripts/docx/retype.py` (explicit selector-based paragraph Style/outline remapping with `--dry-run`)
- **Fine-grained edit: `scripts/docx/edit.py`**
- Global formatting: `scripts/docx/format.py`
- Text replacement: `scripts/docx/replace.py`

`docx/edit.py` supports paragraph insertion/deletion/text, paragraph formatting, Run typography/CJK fonts, table cell edits/rows/merges/fixed grid layout, section orientation/margins, header/footer text, live PAGE fields, first-line character indentation, pictures, headings, and page breaks.

Use `docx/retype.py` when the content is correct but paragraph roles/styles are structurally wrong. Prefer `--dry-run` first. Retyping is a role repair tool, not a document template or a reason to rewrite text.

For a layout-sensitive or intentionally messy DOCX, start with:

```bash
office-run scripts/docx/inspect.py input.docx --deep
```

Deep inspection also exposes numbering `numId / level / abstract definition / continuity` signals so list hierarchy can be diagnosed before editing.

Choose **local edit** when defects are isolated. Rebuild only when structural pollution is systemic (for example mixed Run pollution + broken merged/nested tables + conflicting sections + inconsistent headers/footers together). Minimal Change means avoiding unnecessary change, not forbidding a justified rebuild.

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
- Render review/cache: `scripts/quality/render_review.py`
- Content fidelity comparison: `scripts/quality/compare_docs.py`
- DOCX layout consistency audit: `scripts/quality/layout_consistency.py`
- Generic delivery verification: `scripts/quality/verify.py` (`--artifacts-dir` persists converted/rendered artifacts for reuse)

Use Pandoc for text-centric semantic conversion and LibreOffice for fidelity-oriented Office conversion.

For Edit/Convert fidelity, compare source and result when content should be preserved:

```bash
office-run scripts/quality/compare_docs.py before.docx after.docx
```

Do **not** use strict text equality as a Transform success criterion: Transform intentionally reorganizes expression.

For repeated verification/review, persist and reuse rendered artifacts:

```bash
office-run scripts/quality/verify.py output.docx --artifacts-dir .office-verify/output --no-blank
office-run scripts/quality/render_review.py .office-verify/output/output.pdf .office-verify/output/rendered --json
```

## Tool output compatibility

New tools should return the forward-compatible JSON envelope `ok / tool / result / warnings`. Stable legacy tools are not rewritten solely for interface uniformity; migrate them when real changes touch them.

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
2. Re-inspect important structure and values. For complex DOCX repair, use `docx/inspect.py --deep`.
3. Convert to PDF with collision-safe `office_convert.py`, or use `quality/verify.py` for an existing DOCX/PPTX/PDF.
4. Run machine assertions. `check_pdf.py` uses whitespace-normalized expected-text matching and can optionally assert text safe margins with Poppler bbox data:

```bash
office-run scripts/quality/check_pdf.py output.pdf --expect-text "结论,第1页" --no-blank --bbox-margin 18
```

5. For PPTX, use `pptx/audit.py` for structural bounds/overlap checks.
6. Use `quality/render_audit.py` for rendered content-boundary checks.
7. When layout is visually sensitive, render PNG for visual review:

```bash
office-run scripts/quality/render_review.py output.docx .agenthub-office/review --dpi 144
```

8. Fix only the problematic source area where possible.
9. Re-render and re-validate until acceptable.

`--bbox-margin` is an optional text-boundary assertion, not a substitute for visual review; non-text objects still require structure/render inspection.

## Runtime cache

A successful `auto/init.py` writes a ready cache keyed by `requirements.txt` hash and architecture. Use `--force-check` when a complete dependency re-verification is required.

## Fidelity boundaries

Treat macros, SmartArt, complex animations, tracked changes, comments, advanced Excel features, and unsupported OOXML relationships as fidelity-sensitive. Keep backups before low-level modifications and report any known limitation.
