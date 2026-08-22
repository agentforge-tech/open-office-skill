# Changelog

All notable changes to `open-office-skill` are recorded here.

From `0.1.2`, detailed iteration evidence and engineering decisions are stored under `docs/iterations/<version>/`. Iteration records are repository-level artifacts and are never stored inside `skills/`.

## 0.1.3 - 2026-08-22

### Added

- Added `document-creation-from-materials.md` for creating Word deliverables from source material without fixed report templates.
- Added `multi-source-material-integration.md` for combining heterogeneous Office/PDF/image sources by semantics rather than file order.
- Added `office-quality-and-local-repair.md` as a reusable companion SOP for structure/data/render checks and precise repair.
- Added `docs/design/scenario-sop-routing.md`.
- Added `docs/iterations/0.1.3/retrospective.md` and `docs/iterations/0.1.3/0.1.3.md`.

### Changed

- Reworked README around real office scenarios before file-format capability lists.
- Updated `SKILL.md` to route real tasks through `1 primary SOP + 0~2 companion SOPs + complete atomic capabilities`.
- Generalized the presentation-creation SOP from analysis-only input to analysis/reports/notes/PDF/materials.
- Updated existing spreadsheet/document/presentation/conversion SOPs with applicability, dynamic decisions, composition boundaries and quality-loop routing.
- Updated Skill Feedback SOP to optimize existing SOPs first and add new SOPs only for genuinely new work methods discovered through repeated real cases.
- Updated project and Skill versions to 0.1.3.
- Updated `bin/start_iteration.py` templates to explicitly capture existing-SOP mapping and capability-integrity review in future iterations.

### Capability preservation

- No existing DOCX/XLSX/PPTX/PDF atomic, analysis, conversion, runtime or quality capability was removed. SOP consolidation changes routing only, not capability coverage.

Detailed iteration: [`docs/iterations/0.1.3/0.1.3.md`](docs/iterations/0.1.3/0.1.3.md).

## 0.1.2 - 2026-08-22

### Added

- Extended `scripts/pptx/create.py` with composable `textbox / rect / image / table / chart` primitives while preserving legacy `title + bullets` specs.
- Added `scripts/xlsx/analyze.py` for generic column profiling and quality signals without hard-coded business KPIs.
- Added `scripts/quality/render_audit.py` for render-aware page content-boundary checks.
- Added `scripts/quality/verify.py` for generic DOCX/PPTX/PDF delivery validation; PPTX also enters structural audit.
- Added `scripts/common/layout.py` as a heuristic layout planning helper.
- Added `references/sop/analysis-to-presentation.md` for the real-world “analysis → presentation” workflow without fixed slide templates.
- Added `bin/start_iteration.py` to scaffold the next repository-level iteration folder using the project rollover rule (`0.1.9 → 0.2.0`).
- Added `docs/iterations/0.1.2/retrospective.md` and `docs/iterations/0.1.2/0.1.2.md`.
- Added `test/test_v012.py` for PPTX primitive creation, XLSX profiling, PPTX bounds audit and layout estimation.

### Changed

- `scripts/pptx/audit.py` now exposes structural bounds, optional safety-margin checks, text-density checks and heavy-overlap checks as reusable logic.
- `scripts/convert/office_convert.py` is collision-safe by default via `--on-conflict suffix-source`; explicit `error` and `overwrite` modes are available.
- Updated root README, Skill README, SKILL.md, SOP routing and project capability docs for 0.1.2.
- Updated the Excel analysis SOP to use generic XLSX profiling and the new verification loop.

### Deliberately not added

- No built-in `corporate/light` fixed theme library.
- No hard-coded `kpi_card` or `badge` business component templates.
- No fixed case-specific “Excel → DOCX → PPTX” generation workflow.

These were intentionally rejected or generalized to preserve the project philosophy: composable atomic capabilities + real-world SOPs instead of fixed templates.

Detailed iteration: [`docs/iterations/0.1.2/0.1.2.md`](docs/iterations/0.1.2/0.1.2.md).

## 0.1.1 - 2026-08-22

### Added

- Added `scripts/docx/edit.py` for fine-grained DOCX paragraph, run, table, margin and picture operations.
- Added `scripts/xlsx/edit.py` for cells, formulas, ranges, rows/columns, styles, dimensions, filters, charts and sheet operations.
- Added `scripts/pptx/edit.py` for text, typography, shape geometry, text boxes, images and slide-level edits.
- Added real-world Office scenario SOPs.
- Added a human-triggered `skill-feedback-and-improvement.md` meta SOP.
- Added project-level version history under `docs/versions/`.

### Changed

- Unified project + Skill version line to `0.1.x`.
- Repositioned the project around fine-grained Office operations + real-world SOPs + quality loop.

Detailed report: [`docs/versions/0.1.1.md`](docs/versions/0.1.1.md).

## 0.1.0 - 2026-08-22

Initial open-source baseline with DOCX/PPTX/XLSX/PDF creation and inspection, formatting, conversion/rendering, offline-first initialization, runtime probing, smoke tests, PDF machine assertions and ready-cache optimization.

Baseline record: [`docs/versions/0.1.0.md`](docs/versions/0.1.0.md).
