---
name: open-office-skill
description: Create, read, edit, format, convert, render, and quality-check DOCX, PPTX, XLSX, and PDF files in an AgentHub Sandbox.
license: MIT
---

# OpenOffice Expert

Use this Skill for office-document work involving Word, PowerPoint, Excel, PDF, or cross-format conversion.

## Operating principles

1. Preserve the original file unless the user explicitly asks to overwrite it.
2. Inspect before editing: understand page/slide/sheet structure, styles, tables, images, and constraints.
3. Prefer native structured editing (`python-docx`, `python-pptx`, `openpyxl`, `pypdf`) over lossy conversions.
4. Use Pandoc for text-centric format conversion and extraction when preservation of Office-specific layout is not required.
5. Use LibreOffice headless for fidelity-oriented Office conversion and rendering.
6. For visual-quality work, always use the loop: edit -> PDF -> PNG -> review -> revise.
7. Never claim pixel-perfect fidelity without rendering and inspecting the output.
8. Keep temporary files under `/workspace/.agenthub-office/tmp` where practical.

## Runtime check

Before the first task, execute:

```bash
python3 auto/init.py
```

The initializer is multi-architecture aware:

1. Detects the platform (`platform.machine()`: amd64 / arm64 / others).
2. Installs missing Python packages **offline-first** from the bundled
   `wheels/` directory (`wheels/any` + `wheels/<arch>`), so a network is not
   required.
3. Falls back to PyPI automatically when a local wheel is missing, the
   architecture is unknown, or the offline install fails.

A fully prepared image should make this a quick no-op/check plus Python
dependency verification.

## Task routing

### DOCX

- Create: `scripts/docx/create.py`
- Inspect structure/text/styles: `scripts/docx/inspect.py`
- Apply professional layout normalization: `scripts/docx/format.py`
- Text replacement: `scripts/docx/replace.py`

Professional layout defaults should favor readable heading hierarchy, consistent body font,
reasonable line spacing, controlled paragraph spacing, sane margins, table readability, and
page-break discipline. Do not blindly restyle intentionally branded documents.

### PPTX

- Create from JSON slide spec: `scripts/pptx/create.py`
- Inspect slide/shape geometry: `scripts/pptx/inspect.py`
- Normalize typography/positions: `scripts/pptx/format.py`
- Audit out-of-bounds and suspicious overlap: `scripts/pptx/audit.py`

For presentation beautification, establish title/body hierarchy, consistent margins, alignment,
whitespace, and restrained text density. Render all slides before final delivery.

### XLSX

- Create table/report workbook: `scripts/xlsx/create.py`
- Inspect sheets/ranges/formulas: `scripts/xlsx/inspect.py`
- Apply reporting layout: `scripts/xlsx/format.py`

Prefer frozen headers, filters, sensible widths, readable number formats, and minimal visual noise.
Do not replace formulas with values unless asked.

### PDF

- Inspect: `scripts/pdf/inspect.py`
- Merge: `scripts/pdf/merge.py`
- Split: `scripts/pdf/split.py`
- Watermark/page numbering: `scripts/pdf/stamp.py`
- Generate simple PDF: `scripts/pdf/create.py`

PDF is a fixed-layout format. For complex content reflow, reconstruct in DOCX/PPTX/HTML and export
a new PDF rather than pretending arbitrary PDF text is safely reflowable in place.

### Conversion and rendering

- Pandoc conversion: `scripts/convert/pandoc_convert.py`
- LibreOffice conversion: `scripts/convert/office_convert.py`
- PDF page rendering: `scripts/convert/render_pdf.py`

## Quality workflow

For layout-sensitive DOCX/PPTX/XLSX work:

1. Save an edited copy.
2. Convert to PDF with LibreOffice.
3. Render PDF pages to PNG with Poppler.
4. Inspect every rendered page/slide for clipping, overflow, awkward breaks, alignment, whitespace,
   image distortion, and unreadable tables.
5. Fix issues in the structured source file.
6. Re-render until acceptable.

## Safety and fidelity

- Do not execute embedded macros.
- Do not silently remove comments, formulas, relationships, or metadata unless required by the operation.
- Keep backups before low-level OOXML manipulation.
- Treat unsupported advanced Office features (macros, SmartArt, complex animations, tracked changes)
  as fidelity-sensitive and report limitations.
