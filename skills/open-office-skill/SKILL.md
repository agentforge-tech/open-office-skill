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

## Agent Quick Start（先读这里）

首次使用只需 3 步，**无需手动设置 PYTHONPATH、无需阅读源码**：

```bash
# 1. 初始化（检测系统命令 + 安装/校验 Python 依赖，离线优先）
python3 auto/init.py

# 2. 让便捷启动器可用（仅首次需要）
export PATH="$HOME/.local/bin:$PATH"

# 3. 一键验证四格式（DOCX/PPTX/XLSX/PDF）读写链路可用
office-run <skill根目录>/scripts/common/smoke.py
```

初始化报告（含各依赖版本、系统命令状态、快捷命令）写入：
`~/.sandbox-agent/reports/open-office-skill/init.md`（含 JSON 版 `init.json`）。

### 运行时路径探查（推荐，避免硬编码路径）

Skill 的 Python 依赖装在用户级 runtime 目录，**具体位置可能因环境而异**，不要写死。
脚本启动时都内置了「自身目录隔离 + runtime 自动注入」保护，直接运行即可；若需在自研
脚本中手动接入 runtime，优先用以下方式**探查**（而非假设固定路径）：

```bash
# 方式 A：skill 自带探查器（打印 runtime 路径与 PYTHONPATH 建议）
office-run <skill根目录>/scripts/common/runtime_probe.py

# 方式 B：快捷启动器（自动注入 runtime，最省事）
export PATH="$HOME/.local/bin:$PATH"
office-python your_script.py          # 等同带 PYTHONPATH 的 python3
office-run your_script.py             # 等同 office-python

# 方式 C：从初始化报告读取真实路径
grep -E "runtime_path|launcher_dir" ~/.sandbox-agent/reports/open-office-skill/init.json
```

> 若 `office-python`/`office-run` 不在 PATH（如全新 HOME），先执行
> `export PATH="$HOME/.local/bin:$PATH"`；找不到时回退方式 C 读取 `runtime_path`，
> 再 `export PYTHONPATH="<runtime_path>"`。

### 通用最短路径（高频场景）

| 需求 | 最短路径（3~5 步） |
|---|---|
| Excel 数据分析报告(DOCX) | `xlsx/inspect.py` 看结构 → 统计 → `docx/create.py` 生成 → `quality/render_review.py` 渲染复核 |
| 汇报 PPT | `pptx/create.py` → `pptx/audit.py` 越界审计 → 渲染检查每页 |
| Excel 报表美化 | `xlsx/format.py`（冻结表头 + 筛选 + 数字格式 + 网格线） |
| 多 PDF 合并/水印 | `pdf/merge.py` → `pdf/stamp.py`（水印/页码） |
| 文本格式互转 | `convert/pandoc_convert.py`（DOCX/Markdown/HTML/EPUB 等） |
| 保真转换/渲染 | `convert/office_convert.py`（LibreOffice）→ `convert/render_pdf.py`（PNG） |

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

**Ready cache (fast re-runs):** after a successful run, `init.py` writes a cache keyed by
`requirements.txt` hash + architecture. Subsequent runs skip the per-package subprocess checks
(~4s → ~0.2s). Use `--force-check` to bypass the cache and re-verify everything.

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
4. **Machine-check the PDF with `scripts/quality/check_pdf.py`** (page count, keyword presence,
   blank pages, min chars) — this is the fast, assertable gate that does not require eyeballing images:
   ```bash
   office-run <skill根目录>/scripts/quality/check_pdf.py out.pdf \
       --expect-pages 9 --expect-text "合计,结论,建议" --no-blank --min-chars 20
   ```
5. Inspect every rendered page/slide for clipping, overflow, awkward breaks, alignment, whitespace,
   image distortion, and unreadable tables.
6. Fix issues in the structured source file.
7. Re-render until acceptable.

## Safety and fidelity

- Do not execute embedded macros.
- Do not silently remove comments, formulas, relationships, or metadata unless required by the operation.
- Keep backups before low-level OOXML manipulation.
- Treat unsupported advanced Office features (macros, SmartArt, complex animations, tracked changes)
  as fidelity-sensitive and report limitations.
