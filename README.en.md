# open-office-skill

> Open-source fine-grained Office Skill for AI Agents and Sandbox environments. Current version: **0.1.5**.

[中文](README.md) | [English](README.en.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.1.5-blue.svg)](VERSION)
[![Skill](https://img.shields.io/badge/Skill-open--office--skill-blue.svg)](skills/open-office-skill/)

## Background

AI Agents are moving from text generation to real office execution: understanding existing Word, Excel, PowerPoint and PDF assets, making precise edits, analyzing data, transforming information across formats, and validating formal deliverables.

`open-office-skill` is not a fixed Office template generator. Its goal is to let an Agent work more like an experienced office professional: **understand the job and source material, choose the right work method, compose precise Office operations, and take responsibility for delivery quality.**

## Core philosophy

> **Complete fine-grained Office atomic capabilities + a small set of scenario SOPs distilled from real cases + a verifiable quality loop.**

- Atomic capabilities must remain complete even when SOPs are consolidated.
- SOPs encode reusable work methods, not fixed industries, KPIs, chapters, colors or company templates.
- A small number of high-quality SOPs should cover most real work through composition.
- Local edits are preferred over whole-file regeneration.
- Validation is an independent stage; successful `save()` is not task success.
- Real execution evidence drives Skill evolution through a human-triggered feedback SOP.

## Unified methodology

Human-facing model:

```text
Understand → Structure → Operate → Validate → Deliver
```

Agent execution protocol:

```text
Understand → Inspect → Classify → Plan → Execute → Validate → Deliver
```

### Six Task Models

| Task Model | Essence | Typical work |
|---|---|---|
| Generate | create from scratch | reports, plans, workbooks, presentations |
| Edit | modify existing assets | formatting repair, formula fixes, slide redesign |
| Analyze | derive findings | sales analysis, quality analysis, document understanding |
| Transform | reorganize expression | Word→PPT, Excel→management presentation |
| Convert | preserve while changing format | Word→PDF, PDF→images |
| Workflow | multi-file / multi-stage work | Excel→analysis→PPT→PDF |

Task Models are routing labels, not six fixed workflows.

## Core execution rules

- **Read Before Write** — inspect existing assets before changing them.
- **Minimal Change** — Edit defaults to `Inspect → Locate → Patch → Validate`.
- **Evidence First** — Analyze follows `Data → Fact → Calculation → Insight → Recommendation`.
- **Transform ≠ Convert** — conversion preserves; transformation understands, extracts, restructures and re-expresses.

## Real-world scenario coverage

| Real work | Primary model | Typical SOP / capabilities |
|---|---|---|
| Excel business/statistical/data-quality analysis | Analyze | spreadsheet analysis SOP + XLSX inspect/analyze + optional report/presentation |
| Workbook cleanup, deduplication, formulas and report organization | Edit + Analyze | cleaning SOP + xlsx/edit/format + validation |
| Create reports/plans/summaries/minutes from material | Generate | document creation SOP + DOCX atomic operations |
| Revise and polish an existing Word document | Edit | revision SOP + docx/inspect/edit + Minimal Change |
| Create a presentation from Word/PDF/Excel/findings | Transform + Generate | presentation SOP + PPTX primitives + audit/render |
| Rework or redesign an existing presentation | Edit | presentation revision SOP + pptx/inspect/edit/audit |
| Integrate multiple Office/PDF/image sources | Workflow | multi-source SOP + Shared Facts + target deliverable SOP |
| Office/PDF conversion, merge/split/stamp | Convert | conversion SOP + PDF tools |
| Formal delivery review and local repair | Validation | Content/Data/Structure/Visual contract |

## Architecture

```text
Real Business Task
      ↓
Task Model classification
      ↓
1 primary Scenario SOP + minimal companions
      ↓
Atomic Office Engine
├── DOCX create / inspect / edit / format / replace
├── XLSX create / inspect / analyze / edit / format
├── PPTX primitives / inspect / edit / format / audit
├── PDF create / inspect / merge / split / stamp
└── Convert / render / layout / verify
      ↓
Content / Data / Structure / Visual validation
      ↓
Local Repair
      ↓
Deliver
```

SOP consolidation never removes engine capabilities.

## Workflow consistency

Cross-file work should maintain **Shared Facts**: entities, metrics, values, units, time ranges, calculation definitions, sources and conclusions. Word, PPT, PDF and Excel outputs should derive from the same fact layer to prevent drift.

`SKILL.md + SOP Router` currently acts as the lightweight orchestrator. The project deliberately avoids a monolithic `workflow.py` until repeated real cases prove it necessary.

## Validation contract

- **Content** — facts, text, names, dates and conclusions;
- **Data** — numbers, formulas, totals, units, chart sources and metric definitions;
- **Structure** — internal file/sheet/section/slide/page structure and relationships;
- **Visual** — rendered overflow, overlap, clipping, typography, page breaks, table readability and image distortion.

```text
Execute → Validate → Fail? → Local Repair → Validate → Deliver
```

## Capability matrix

| Domain | Current capabilities |
|---|---|
| DOCX | create / inspect / fine-grained edit / format / replace |
| XLSX | create / inspect / generic analyze / fine-grained edit / format |
| PPTX | primitive create / inspect / fine-grained edit / format / structural audit |
| PDF | create / inspect / merge / split / stamp |
| Conversion | Pandoc / LibreOffice Headless / collision-safe output |
| Rendering | PDF → PNG / render boundary audit |
| Quality | check_pdf / render_audit / verify / render review / local repair SOP |
| Runtime | offline-first init / runtime probe / smoke / ready cache |
| Method | Task Models + U-I-C-P-E-V-D + scenario SOP routing + human-triggered feedback |

See [`references/capabilities.md`](references/capabilities.md) for details.

## Quick start

```bash
cd skills/open-office-skill
python3 auto/init.py
export PATH="$HOME/.local/bin:$PATH"
office-run scripts/common/smoke.py
```

## What changed in 0.1.5

0.1.5 is a real-failure-driven DOCX reliability release:

- `docx/inspect.py --deep` exposes Run formatting, sections, headers/footers, table merge/grid/nesting and anomaly signals.
- DOCX atomic operations now cover fixed table grid layout, ascii/hAnsi/eastAsia font mapping, section orientation/margins, header/footer text, live PAGE fields and character-unit first-line indentation.
- `add_table` writes data before merge operations to avoid merged-cell index collapse.
- `check_pdf.py` uses whitespace-normalized expected-text matching and adds optional `--bbox-margin` text-boundary assertions.
- The document-repair SOP now distinguishes precise local Edit from justified systemic Rebuild.
- `format.py` is explicitly documented as a global normalization tool, not a complex repair engine.
- Any changed Tool must have targeted unit/regression tests and actually pass before release.

No fixed “messy document repair template” was added; TOC page-number backfill remains an observation-only SOP pattern until repeated cases justify a dedicated capability.
## Current design and future direction

Current design:

> **Market scenarios tell us what users repeatedly do; real cases reveal the best work steps; Task Models abstract commonality; Scenario SOPs guide the work; Atomic Capabilities perform precise operations; Validation makes deliverables trustworthy; Feedback drives the next version.**

Future direction:

1. audit and deepen Inspect / Document Model coverage based on real cases;
2. add atomic operations only when real work reveals reusable gaps;
3. make Content/Data/Structure/Visual validation increasingly machine-verifiable;
4. strengthen Shared Facts, provenance and metric consistency across formats;
5. build real-task benchmarks around task success, data/content correctness, structure, visual quality, instruction following and cross-file consistency;
6. evolve SOPs from evidence, improving existing SOPs before adding new ones;
7. keep orchestration lightweight until repeated execution evidence justifies a heavier layer.

## Repository governance

Repository-level research, retrospectives and version decisions live under `docs/` and are never packaged into the runtime Skill. The runtime Skill contains only what the Agent needs to perform Office work.

## License

MIT License. Bundled third-party dependencies retain their upstream licenses; see `THIRD_PARTY_NOTICES.md` inside the Skill.
