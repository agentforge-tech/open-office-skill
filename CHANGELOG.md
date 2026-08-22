# Changelog

[中文](CHANGELOG.zh-CN.md) | [English](CHANGELOG.md)

All notable changes to `open-office-skill` are recorded here.

From `0.1.2`, detailed iteration evidence and engineering decisions are stored under `docs/iterations/<version>/`. Iteration records are repository-level artifacts and are never stored inside `skills/`.

## 0.1.6 - 2026-08-23

### Added

- `docx/retype.py` for explicit paragraph role/style/outline remapping with dry-run.
- Deep DOCX numbering diagnostics (`numId`, level, abstract numbering metadata and continuity signals).
- `quality/compare_docs.py` for DOCX/PPTX/XLSX/PDF content-fidelity comparison.
- `quality/layout_consistency.py` for same-style drift and heading keep-with-next safety signals.
- PDF render cache keyed by source hash + DPI.
- Forward-compatible JSON envelope helpers for new tools.
- `test/test_v016.py` with direct tests for every new/changed 0.1.6 tool.
- Repository-only 0.1.6 retrospective, iteration record and version summary.

### Changed

- `verify.py --artifacts-dir` persists reusable validation artifacts.
- `render_review.py` reuses existing PDF renders.
- `runtime_probe.py` reports system-tool capabilities and degraded modes.
- Document-repair and quality SOPs now include role repair, fidelity comparison, consistency audit and render reuse.

### Design decisions

- Retype remains a precise role-repair tool, not a business template or document-regeneration engine.
- Strict fidelity comparison is aimed at Edit/Convert, not Transform.
- JSON/CLI normalization is gradual; stable legacy tools are not rewritten only for consistency.
- Runtime probing reports missing OS tools but does not install or manage system packages.
- Existing init ready-cache behavior is retained and regression-tested rather than reimplemented.

### Validation

- 0.1.6 targeted tests: 7/7.
- Total automated regression suite: 52 passing tests.
- Four-format Smoke: `all_ok=true`.

See [`docs/iterations/0.1.6/0.1.6.md`](docs/iterations/0.1.6/0.1.6.md).

## 0.1.5 - 2026-08-22

### Added

- Added `docx/inspect.py --deep` for Run-level formatting, sections, headers/footers, merge/grid/nesting and anomaly signals.
- Added reusable DOCX primitives for fixed table layout, CJK font mapping, section control, header/footer text, live PAGE fields and character-unit first-line indentation.
- Added optional `--bbox-margin` text-boundary assertions to `quality/check_pdf.py`.
- Added `test/test_v015.py` with targeted regression tests for every Tool changed in this release.
- Added complete `docs/versions/0.1.2` through `0.1.5` summaries and the 0.1.5 iteration record.

### Changed

- `check_pdf.py` expected-text matching now normalizes extraction whitespace to reduce PAGE-field/CJK spacing false negatives.
- `docx/edit.py add_table` writes data before merge operations and can apply fixed widths after merging.
- Document repair SOP now distinguishes precise local editing from justified systemic rebuild.
- `SKILL.md` documents the boundary of `format.py` and provides deep-inspect / PDF quality command examples.
- Repository iteration policy now requires targeted passing tests for every changed Tool.
- Updated project and Skill versions to 0.1.5.

### Deliberately not added

- No fixed messy-document repair template.
- No dedicated TOC page-number backfill Tool yet; it remains an SOP observation item pending repeated evidence.

Detailed iteration: [`docs/iterations/0.1.5/0.1.5.md`](docs/iterations/0.1.5/0.1.5.md).

## 0.1.4 - 2026-08-22

### Added

- Added the unified Office execution protocol: `Understand → Inspect → Classify → Plan → Execute → Validate → Deliver`.
- Added six composable Task Models: `Generate / Edit / Analyze / Transform / Convert / Workflow` as routing labels, not fixed workflows.
- Added `references/sop/office-unified-execution-protocol.md` to the runtime Skill.
- Added a four-dimensional validation contract: Content / Data / Structure / Visual.
- Added Workflow Shared Facts guidance for cross-file metric, source, time-range and conclusion consistency.
- Added `docs/design/office-task-model-and-execution-protocol.md`.
- Archived the complete market research report under `docs/research/office-market-scenarios-and-sop-research-2026-08-22.md`.
- Added `docs/iterations/0.1.4/retrospective.md` and `docs/iterations/0.1.4/0.1.4.md`.
- Added bilingual root documentation: `README.md` (Chinese), `README.en.md` (English), `CHANGELOG.md` (English), `CHANGELOG.zh-CN.md` (Chinese).

### Changed

- Promoted Read Before Write, Minimal Change, Evidence First and Transform ≠ Convert to core execution principles.
- Added Task Model labels to scenario SOPs without replacing them with generic monolithic workflows.
- Updated the quality SOP around the Content/Data/Structure/Visual validation contract.
- Updated Workflow SOP guidance to maintain Shared Facts between XLSX/DOCX/PPTX/PDF deliverables.
- Updated Skill Feedback SOP to classify Task Model and Failure Stage before proposing improvements.
- Updated project and Skill versions to 0.1.4.

### Capability preservation

- No 0.1.3 Office Engine script was removed. This release changes the reasoning/routing/validation methodology while preserving the existing DOCX/XLSX/PPTX/PDF/conversion/runtime/quality engine.
- No heavy Office Orchestrator was introduced; `SKILL.md + Scenario SOP routing` remains the lightweight orchestration layer.

Detailed iteration: [`docs/iterations/0.1.4/0.1.4.md`](docs/iterations/0.1.4/0.1.4.md).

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
