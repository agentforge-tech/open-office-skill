# ags-open-office-skill 0.1.6 Overview

## Positioning

`ags-open-office-skill` is a fine-grained Office operation Skill for AI Agents. It combines atomic editing, inspection/quality tools, and real-world scenario SOPs.

## Capability layers

### Atomic operations
- DOCX: create / inspect / edit / format / replace
- XLSX: create / inspect / edit / format
- PPTX: create / inspect / edit / format / audit
- PDF: create / inspect / merge / split / stamp

### Runtime and quality
- offline-first bundled wheels
- amd64 / arm64 support
- `office-python` / `office-run`
- runtime probe
- four-format smoke test
- PDF machine assertions
- PDF → PNG rendering
- ready cache

### Scenario SOPs
See `references/sop/` for real office work procedures. SOPs describe how to observe, decide, operate, verify and revise. They do not lock the Agent to a fixed business template.

## 0.1.1 additions

- `scripts/docx/edit.py`
- `scripts/xlsx/edit.py`
- `scripts/pptx/edit.py`
- `references/sop/*`
- `test/test_atomic_edit.py`

## Recommended Agent workflow

```text
inspect existing asset
→ understand user goal and constraints
→ select a scenario SOP
→ compose minimal atomic operations
→ save a new copy
→ inspect/audit
→ machine quality gate
→ render and visually review
→ revise only the problematic area
```

## Version

Current version: `0.1.6`.

## 0.1.2 additions

- PPTX create supports composable textbox/rect/image/table/chart primitives.
- XLSX analyze provides generic profiling without fixed business KPIs.
- PPTX structural audit and render-aware boundary audit strengthen layout validation.
- `quality/verify.py` validates existing DOCX/PPTX/PDF artifacts without generating content.
- LibreOffice conversion prevents silent same-name overwrite by default.

## 0.1.3 scenario routing

0.1.3 keeps all 0.1.2 atomic capabilities and introduces a clearer real-work routing model: choose one primary scenario SOP, optionally add a small number of companion SOPs, compose precise operations, then verify and repair locally. New core work methods cover document creation from materials, multi-source integration, and reusable quality/local repair.


## 0.1.4 methodology

0.1.4 keeps every 0.1.3 engine capability and stabilizes the decision layer around six composable Task Models, the U-I-C-P-E-V-D execution protocol, Read Before Write, Minimal Change, Evidence First, Transform ≠ Convert, four-dimensional validation, and cross-file shared facts.


## 0.1.5 reliability

0.1.5 deepened DOCX inspection and OOXML-safe editing primitives.

## 0.1.6 existing-document intelligence

- paragraph role retyping with dry-run;
- numbering diagnostics in deep DOCX inspection;
- content fidelity comparison across DOCX/PPTX/XLSX/PDF;
- DOCX layout consistency signals;
- reusable PDF render cache in verification/review;
- system capability/degradation reporting.
