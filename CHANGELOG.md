# Changelog

All notable changes to `open-office-skill` are recorded here. Detailed version effect reports are kept under `docs/versions/`.

## 0.1.1 - 2026-08-22

### Added

- Added `scripts/docx/edit.py` for fine-grained DOCX paragraph, run, table, margin and picture operations.
- Added `scripts/xlsx/edit.py` for cells, formulas, ranges, rows/columns, styles, dimensions, filters, charts and sheet operations.
- Added `scripts/pptx/edit.py` for text, typography, shape geometry, text boxes, images and slide-level edits.
- Added `references/sop/` with five real-world Office scenario SOPs.
- Added `test/test_atomic_edit.py` to verify DOCX/XLSX/PPTX atomic editing.
- Removed the hard-coded `/home/sandbox/...` test path from `test_init_adaptive.py`; tests now resolve the Skill root dynamically.
- Added project-level `docs/` with version-by-version capability/effect records.

### Changed

- Reset and unified project + Skill version line to `0.1.x`; current version is `0.1.1`.
- Repositioned the project from “Office document generation utilities” to “fine-grained Office operations + real-world SOPs + quality loop”.
- Updated root README, Skill README, SKILL.md, capability/reference docs and release guidance.
- SOPs explicitly avoid fixed metrics, fixed chapter structures, fixed colors and template-locked workflows.

### Compatibility

- Existing create / inspect / format / replace / PDF / conversion / runtime interfaces remain available.
- New edit scripts are additive and operate on copies by default through explicit input/output arguments.

Detailed report: [`docs/versions/0.1.1.md`](docs/versions/0.1.1.md).

## 0.1.0 - 2026-08-22

Initial open-source baseline. It already contained DOCX/PPTX/XLSX/PDF creation and inspection, formatting, conversion/rendering, offline-first initialization, runtime probing, smoke tests, PDF machine assertions and ready-cache optimization.

Baseline record: [`docs/versions/0.1.0.md`](docs/versions/0.1.0.md).
