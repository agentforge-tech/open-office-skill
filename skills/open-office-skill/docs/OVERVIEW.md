# open-office-skill 0.1.1 Overview

## Positioning

`open-office-skill` is a fine-grained Office operation Skill for AI Agents. It combines atomic editing, inspection/quality tools, and real-world scenario SOPs.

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

Current version: `0.1.1`.
