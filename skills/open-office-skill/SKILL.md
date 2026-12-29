---
name: open-office-skill
description: "面向 AI Agent 的精细 Office 操作能力：DOCX / XLSX / PPTX / PDF 四件套的创建、检查、精细编辑、格式化、格式转换与质量验证。Use when: (1) 生成 Word/Excel/PPT/PDF 文件，(2) 读取或检查已有 Office 文件的结构与内容，(3) 对已有文件做局部精细修改而非整份重建，(4) Office 与 PDF 之间转换、合并、拆分、加水印，(5) 交付前做内容/结构/视觉质量验证与局部返修。"
license: MIT
---

# Office 精细操作专家

用于 Word、Excel、PowerPoint、PDF 以及跨格式的办公任务。本页是**入口与命令速查**；字段级语义、判断原则与场景工作方法放在 `references/`。

## 调用与输出

所有能力共用一个入口，`--tool` 选工具，`--params` 传 JSON 对象（或 `--params-file` 传文件），`--pretty` 可选：

```bash
office-python scripts/cli/office_cli.py --tool <工具名> --params '<JSON对象>' [--pretty]
```

输出固定为 `{"ok": true, "tool": "...", "data": {...}, "error": null}`。**仅在 `ok=true` 时读 `data`**；`ok=false` 时看 `error`。

### 启动器（`office-python`）不在 PATH 时先做这一件事

初始化后，`office-python` 位于用户级启动器目录（POSIX `~/.local/bin`，Windows `%LOCALAPPDATA%\open-office-skill\bin`），
`auto/init.py` 会把它写入用户级 PATH，**但当前已打开的终端不一定立即生效**。

如果 `office-python` 报「不是内部或外部命令 / command not found」，按顺序做：

1. 直接做一次引导（会自动安装依赖并写入 PATH，缺 Python 也会自动下载便携 3.12）：
   ```bat
   :: Windows（PowerShell 或 cmd）
   auto\bootstrap.cmd
   ```
   ```bash
   sh auto/bootstrap.sh          # macOS / Linux
   ```
2. 还不行就在当前会话补一次 PATH（不需要重装）：
   ```bat
   set "PATH=%LOCALAPPDATA%\open-office-skill\bin;%PATH%"                 :: Windows cmd
   $env:PATH="$env:LOCALAPPDATA\open-office-skill\bin;$env:PATH"          :: PowerShell
   ```
   ```bash
   export PATH="$HOME/.local/bin:$PATH"                                    # POSIX
   ```
3. **不要**在「命令不存在」时逐个探测目录、`py -0p`、wheels 列表来判断环境——
   直接跑 `auto\bootstrap.cmd` 或 `python auto/init.py`，它会一次性完成解释器选择与依赖安装。

### 一次把所有环境信息查清（替代逐个探测）

需要一次性得到「解释器 / 启动器 / 依赖 / 系统工具」全貌时，用内置探针：

```bash
python scripts/common/runtime_probe.py
```

## 首次使用：先看环境

**一条命令判断能不能直接干活**：

```bash
office-python scripts/cli/office_cli.py --tool quickstart --params '{}' --pretty
```

| `data.state` | 含义 | 下一步 |
| --- | --- | --- |
| `READY` | 全部就绪 | 直接调用工具 |
| `CORE_READY` | 四件套读写可用，仅转换/渲染降级 | 直接调用工具；需要转换时再装系统工具 |
| `DEGRADED_PURE_PYTHON` | Python < 3.10：只有纯 Python 能力集 | 可用 `xlsx_*` / `pdf_*`；`docx_*` / `pptx_*` 不可用 |
| `NEED_PYTHON_DEPS` | Python 依赖缺失 | 按 `minimal_steps` 跑一次 `auto/init.py` |

`CORE_READY` **不影响任何创建、检查、编辑、格式化操作**，只影响 Office↔PDF 转换与 PDF 渲染。

### Python 版本

| 版本 | 支持情况 |
| --- | --- |
| **3.12（推荐）** | 内置离线包按此版本打包，**完全可离线安装** |
| 3.10 / 3.11 / 3.13+ | 可用，但走在线安装（约 7 秒，需联网） |
| 3.8 / 3.9 | **降级可用**：只装纯 Python 能力集（openpyxl / XlsxWriter / pypdf），`xlsx_*` 与 `pdf_*` 可用，`docx_*` / `pptx_*` 不可用 |

初始化器会自动处理版本问题：若当前 Python 没匹配的内置包，会先尝试切换到本机已安装的 3.12；切换不到就直接联网安装；低版本（3.8/3.9）进入降级能力集，不会直接拒绝。

**低版本（3.8/3.9）怎么做 Excel 任务**：直接使用 `xlsx_create` / `xlsx_inspect` / `xlsx_format` / `xlsx_analyze`
（它们只依赖 openpyxl），不需要自己写 openpyxl 脚本，也不要因为 `docx_*` 不可用就放弃整个 Skill。
如果任务只需要 Excel，走 `xlsx_*`；如果要 Word/PPT，先升级 Python 到 3.10+。

```bash
python3 auto/init.py                    # 离线优先；自动选解释器
office-python scripts/common/smoke.py   # 四格式冒烟，验证读写链路
```

**机器上没有 Python / 装了但缺依赖**：用一键引导（缺 Python 会自动下载便携 3.12，失败回退 GitHub 镜像）：

```bash
sh auto/bootstrap.sh                                        # macOS / Linux
```
```bat
auto\bootstrap.cmd                                          :: Windows（或双击）
:: 等价于 powershell -ExecutionPolicy Bypass -File auto\bootstrap.ps1
```

### Windows 注意（cmd 参数引号）

cmd / PowerShell 不剥离单引号，`--params '{}'` 会被原样传入导致 JSON 解析失败。Windows 下统一用双引号：

```bat
office-python scripts\cli\office_cli.py --tool quickstart --params "{}"
```

参数里带引号、路径含空格或 `$` 时，**优先用 `--params-file`**（把 JSON 写到文件再传路径），
避免 PowerShell 二次解析引号导致参数被吃（如 `python -c "..."` 被拆散）：

```bat
office-python scripts\cli\office_cli.py --tool xlsx_create --params-file params.json
```

CLI 已做兼容：即使传成 `'{}'` 也会自动剥离成对的外层引号，不必担心复制报错。

### 中文输出乱码（Windows 控制台）

Windows 控制台默认 cp936，直接运行 Python 打印中文会乱码。用启动器 `office-python` 时已内置
`PYTHONUTF8=1` / `PYTHONIOENCODING=utf-8`；如果是直接 `python scripts/...`，请先设置：

```bat
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
```
```powershell
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'; [Console]::OutputEncoding=[Text.Encoding]::UTF8
```

### 环境体检

需要详细诊断时：

```bash
office-python scripts/cli/office_cli.py --tool doctor --params '{}' --pretty
```

关注三个字段：`status`（整体状态）、`offline_install_ready`（当前解释器能否离线安装）、`suggested_fixes`（可直接执行的修复命令）。

## 核心执行原则

1. **先读后写**：存在输入文件时先 `*_inspect`，再编辑。
2. **最小改动**：优先 `*_edit` 局部修改，不因局部需求整份重建。
3. **证据优先**：分析类任务保持「数据 → 事实 → 计算 → 结论」可追溯。
4. **Transform ≠ Convert**：Convert 保真；Transform 是理解后重新表达。
5. **保存成功 ≠ 任务成功**：交付前按 Content / Data / Structure / Visual 验证。

## CLI 速查

### 环境

```bash
office-python scripts/cli/office_cli.py --tool list_tools --params '{}'
office-python scripts/cli/office_cli.py --tool doctor     --params '{}'
```

### DOCX

```bash
# 创建：spec 可直接传对象，也可传 spec 文件路径
office-python scripts/cli/office_cli.py --tool docx_create  --params '{"spec":{"content":[{"type":"heading","level":1,"text":"标题"},{"type":"paragraph","text":"正文"}]},"output":"a.docx"}'
# 深度检查（含 run 级格式、分节、页眉页脚、表格合并/嵌套）
office-python scripts/cli/office_cli.py --tool docx_inspect  --params '{"input":"a.docx","deep":true}'
# 精细编辑
office-python scripts/cli/office_cli.py --tool docx_edit     --params '{"input":"a.docx","operations":[{"op":"append_paragraph","text":"新增段落"}],"output":"b.docx"}'
# 文本替换
office-python scripts/cli/office_cli.py --tool docx_replace  --params '{"input":"a.docx","output":"b.docx","old":"旧","new":"新"}'
# 全局版式规范化（不承担复杂结构修复）
office-python scripts/cli/office_cli.py --tool docx_format   --params '{"input":"a.docx","output":"b.docx","body_size":11,"margin_cm":2.5}'
# 段落角色/Style 重映射（dry_run 先预览）
office-python scripts/cli/office_cli.py --tool docx_retype   --params '{"input":"a.docx","rules":[{"match":{"contains":"展望"},"set":{"style":"Heading 2"}}],"dry_run":true}'
# 插入批注
office-python scripts/cli/office_cli.py --tool docx_comment  --params '{"input":"a.docx","spec":{"author":"Reviewer","comments":[{"paragraph_match":{"contains":"关键句"},"text":"请补充口径"}]},"output":"b.docx"}'
```

### XLSX

```bash
# 创建：input 为 CSV 或 JSON 文件路径
office-python scripts/cli/office_cli.py --tool xlsx_create  --params '{"input":"data.json","output":"a.xlsx","sheet":"数据"}'
# 结构检查
office-python scripts/cli/office_cli.py --tool xlsx_inspect --params '{"input":"a.xlsx"}'
# 通用数据画像（类型/空值/唯一性/分布/数值统计/质量信号）
office-python scripts/cli/office_cli.py --tool xlsx_analyze --params '{"input":"a.xlsx","max_categories":10}'
# 精细编辑：公式必须用 set_formula，不是 set_cell
office-python scripts/cli/office_cli.py --tool xlsx_edit    --params '{"input":"a.xlsx","operations":[{"op":"set_formula","cell":"C2","formula":"=A2+B2"},{"op":"freeze_panes","cell":"A2"}],"output":"b.xlsx"}'
# 报表化格式化
office-python scripts/cli/office_cli.py --tool xlsx_format  --params '{"input":"b.xlsx","output":"c.xlsx","header_row":1,"freeze":"A2"}'
```

### PPTX

```bash
# 创建：title+bullets 或 textbox/rect/image/table/chart 原子结构
office-python scripts/cli/office_cli.py --tool pptx_create  --params '{"spec":{"slides":[{"title":"标题","bullets":["要点一","要点二"]}]},"output":"a.pptx"}'
# 结构检查
office-python scripts/cli/office_cli.py --tool pptx_inspect --params '{"input":"a.pptx"}'
# 结构审计：越界 / 安全边距 / 文本密度 / 重叠
office-python scripts/cli/office_cli.py --tool pptx_audit   --params '{"input":"a.pptx","safe_margin_ratio":0.02}'
# 精细编辑：slide/shape 索引从 0 开始
office-python scripts/cli/office_cli.py --tool pptx_edit    --params '{"input":"a.pptx","operations":[{"op":"set_text","slide":0,"shape":0,"text":"新标题"}],"output":"b.pptx"}'
# 字体规范化
office-python scripts/cli/office_cli.py --tool pptx_format  --params '{"input":"b.pptx","output":"c.pptx","title_size":30,"body_size":18}'
```

### PDF

```bash
office-python scripts/cli/office_cli.py --tool pdf_create  --params '{"spec":{"pages":[{"title":"标题","lines":["第一行","第二行"]}]},"output":"a.pdf"}'
office-python scripts/cli/office_cli.py --tool pdf_inspect --params '{"input":"a.pdf"}'
office-python scripts/cli/office_cli.py --tool pdf_stamp   --params '{"input":"a.pdf","output":"b.pdf","page_numbers":true,"watermark":"内部资料"}'
office-python scripts/cli/office_cli.py --tool pdf_merge   --params '{"output":"m.pdf","inputs":["a.pdf","b.pdf"]}'
office-python scripts/cli/office_cli.py --tool pdf_split   --params '{"input":"m.pdf","outdir":"pages/"}'
```

### 转换与渲染

```bash
# Office → 其他格式（LibreOffice）；默认 suffix-source 防同名静默覆盖
office-python scripts/cli/office_cli.py --tool convert_office --params '{"input":"a.docx","to":"pdf","outdir":"out/"}'
# Pandoc 语义转换
office-python scripts/cli/office_cli.py --tool convert_pandoc --params '{"input":"a.docx","output":"a.md"}'
# PDF → PNG
office-python scripts/cli/office_cli.py --tool render_pdf     --params '{"input":"a.pdf","outdir":"png/","dpi":144}'
```

### 质量验证

```bash
# PDF 断言：页数 / 关键文本 / 无空白页 / 文本边距
office-python scripts/cli/office_cli.py --tool check_pdf          --params '{"input":"a.pdf","expect_pages":2,"no_blank":true,"min_chars":5}'
# 交付验证：转换 + 渲染 + 边界审计（需要 soffice + pdftoppm）
office-python scripts/cli/office_cli.py --tool verify             --params '{"input":"a.docx","expect_text":"关键结论","no_blank":true}'
# 内容保真比较（用于 Edit / Convert，不约束 Transform）
office-python scripts/cli/office_cli.py --tool compare_docs       --params '{"source":"a.docx","target":"b.docx","min_similarity":0.95}'
# DOCX 排版一致性
office-python scripts/cli/office_cli.py --tool layout_consistency --params '{"input":"a.docx"}'
# 渲染内容边界审计
office-python scripts/cli/office_cli.py --tool render_audit       --params '{"input":"a.pdf","max_bottom":0.95}'
# 渲染供人工复核（缓存复用）
office-python scripts/cli/office_cli.py --tool render_review      --params '{"input":"a.docx","outdir":"review/","dpi":144}'
```

## 必填与常用可选

| 工具 | 必填 | 常用可选 |
| --- | --- | --- |
| `docx_create` | `spec`、`output` | — |
| `docx_inspect` | `input` | `deep`（强烈建议用于判断「改还是重建」）、`include_empty` |
| `docx_edit` | `input`、`operations`、`output` | — |
| `docx_format` | `input`、`output` | `body_font`、`heading_font`、`body_size`、`margin_cm` |
| `docx_replace` | `input`、`output`、`old`、`new` | — |
| `docx_retype` | `input`、`rules` | `output`、`dry_run` |
| `docx_comment` | `input`、`spec` | `output`、`author`、`initials`、`list`、`dry_run` |
| `xlsx_create` | `input`（CSV/JSON 路径）、`output` | `sheet` |
| `xlsx_inspect` | `input` | `max_rows` |
| `xlsx_analyze` | `input` | `max_categories`、`sample_rows`、`output` |
| `xlsx_edit` | `input`、`operations`、`output` | — |
| `xlsx_format` | `input`、`output` | `header_row`、`freeze` |
| `pptx_create` | `spec`、`output` | — |
| `pptx_inspect` | `input` | — |
| `pptx_edit` | `input`、`operations`、`output` | — |
| `pptx_format` | `input`、`output` | `font`、`title_size`、`body_size` |
| `pptx_audit` | `input` | `overlap_ratio`、`safe_margin_ratio` |
| `pdf_create` | `spec`、`output` | — |
| `pdf_inspect` | `input` | `text_limit` |
| `pdf_merge` | `output`、`inputs` | — |
| `pdf_split` | `input`、`outdir` | — |
| `pdf_stamp` | `input`、`output` | `watermark`、`page_numbers` |
| `convert_office` | `input`、`to` | `outdir`、`on_conflict`（`suffix-source`\|`error`\|`overwrite`） |
| `convert_pandoc` | `input`、`output` | `from_format`、`to_format`、`standalone` |
| `render_pdf` | `input`、`outdir` | `dpi` |
| `check_pdf` | `input` | `expect_pages`、`max_pages`、`expect_text`、`no_blank`、`min_chars`、`bbox_margin` |
| `compare_docs` | `source`、`target` | `min_similarity`、`min_source_coverage`、`ignore_regex` |
| `layout_consistency` | `input` | `ignore_heading_keep`、`min_group_size` |
| `render_audit` | `input` | `max_bottom`、`max_right`、`min_top`、`min_left`、`tolerance`、`dpi`、`background` |
| `render_review` | `input`、`outdir` | `dpi`、`json` |
| `verify` | `input` | `expect_text`、`no_blank`、`min_chars`、边界阈值、`artifacts_dir` |

## 选型要点

| 想做的事 | 用哪个工具 |
| --- | --- |
| 从零做一份 Word / Excel / PPT / PDF | `*_create` |
| 先看已有文件到底长什么样 | `*_inspect`（DOCX 加 `deep`） |
| 只改第 3 段、某个单元格、某页标题 | `*_edit`，不要整份重建 |
| 想统一全文字体/字号/页边距 | `docx_format` / `pptx_format`，仅限全局规范化 |
| 已有文档段落角色/标题层级乱了 | `docx_retype`，先 `dry_run` |
| 想给 Word 加审阅意见 | `docx_comment` |
| 想看清数据分布和空值 | `xlsx_analyze` |
| PPT 文字溢出、越界、重叠 | `pptx_audit`（结构层）+ `verify`（渲染层） |
| Office 转 PDF、PDF 转图片 | `convert_office` / `render_pdf` |
| 交付前最后一道检查 | `verify` + `check_pdf` + `compare_docs` |
| 改完想确认内容没丢 | `compare_docs`（Edit/Convert 场景） |

## CLI 覆盖不到时：直接写 Python

CLI 的 33 个工具覆盖「创建 / 检查 / 编辑 / 格式化 / 转换 / 验证」的常规路径。**如果某个需求在 CLI 里没有对应的工具或参数（或需要批量、逐条定制），不要硬凑参数，也不要放弃，直接写 Python 脚本调用底层库完成**——这是推荐路径，不是越界。

### 什么时候该自己写脚本

| 场景 | 为什么 CLI 不合适 |
| --- | --- |
| 逐对象定制（每个单元格/段落不同样式、条件着色） | `*_edit` 的 operation 是声明式、粒度粗 |
| 复杂表格（合并单元格、跨页重复表头、嵌套表、列宽精确控制） | `*_create` 的 spec 只有基础能力 |
| 批量/循环生成（上百个文件、按部门拆分、逐行套模板） | 一次 CLI 调用只产出一个文件 |
| 深度读取/抽取（跨表统计、公式结果、页眉页脚域、批注、书签） | `*_inspect` 只给结构概览 |
| PDF 精细排版（分栏、表格分页、书签、表单域、加密解密、页面旋转） | `pdf_create` 只支持标题 + 行文本 |
| 性能敏感的大表（数千行以上） | 需要自己控制写法（见下方「性能陷阱」） |

### 先看这三条

1. **一律用 `office-python` 跑脚本**，不要用系统 `python3`。skill 的离线依赖装在独立 runtime 里，系统 `python3` 往往缺包，会直接报 `ModuleNotFoundError`。
   ```bash
   office-python /abs/path/my_task.py
   ```
   `office-python` 是启动器，会自动注入 runtime 的 `PYTHONPATH`，所以脚本可以放任意目录，不用先 `cd` 进 skill。
2. 脚本里**可以复用本 Skill 的公共模块**（中文字体、版式辅助等）：在 `import` 前把本 Skill 根目录下的 `scripts/` 加进 `sys.path`：
   ```python
   import sys
   from pathlib import Path
   # SKILL_DIR = 本 Skill 所在目录（含 SKILL.md 的那个目录）
   sys.path.insert(0, str(Path(SKILL_DIR) / "scripts"))
   from common.docx_utils import set_fonts   # 中英文字体一起设，避免 CJK 静默回退
   ```
3. **脚本产出文件后，仍要跑质量验证**（`*_inspect` / `verify` / `compare_docs`），和 CLI 产物同一个标准。

### 四件套该用哪个包（runtime 已内置，可直接 import）

| 格式 | 首选包 | 版本 | 适用 | 备选 |
| --- | --- | --- | --- | --- |
| Word `.docx` | **python-docx** | 1.2.0 | 段落/表格/样式/页眉页脚/图片 | 底层 XML 定制用 `lxml` |
| Excel `.xlsx` 读改写与样式 | **openpyxl** | 3.1.5 | 读写、样式、条件格式、合并、冻结 | 只写超大数据用 **XlsxWriter** 3.2.9（`write_only` 模式） |
| PowerPoint `.pptx` | **python-pptx** | 1.0.2 | 原生 slide / shape / table / chart | — |
| PDF 创建 | **reportlab** | 4.4.9 | 精确排版、表格、分页 | 纯文本可用 CLI `pdf_create` |
| PDF 页操作 | **pypdf** | 5.9.0 | 合并/拆分/旋转/书签/元数据/加解密 | — |
| 图像 | **Pillow** | 12.3.0 | 渲染后处理、插图预处理 | — |
| XML 底层定制 | **lxml** | 6.1.1 | 仅当高层 API 做不到时 | — |

**runtime 里没有这些包，不要 import**：`pandas`、`numpy`、`matplotlib`、`pdfplumber`、`PyMuPDF/fitz`、`docxtpl`。统计直接用 `openpyxl` 的 `iter_rows` + 标准库（`statistics` / `collections`）；图表用 `openpyxl.chart`（随 openpyxl 自带）或 `pptx` 原生图表。

### 最小可用写法

**Word（python-docx）—— 中文必须显式设 eastAsia 字体，否则会静默回退**

```python
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

doc = Document()
p = doc.add_paragraph()
run = p.add_run("员工数据报告")
run.font.name = "Noto Sans CJK SC"
run.font.size = Pt(14)
# 关键：只设 font.name 不作用于中文，必须补 eastAsia
run._element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Sans CJK SC")

# 表格：逐行取 row.cells，不要用 table.cell(r, c)（见下方性能陷阱）
rows = [["序号", "姓名"], ["1", "徐芳"]]
tbl = doc.add_table(rows=len(rows), cols=len(rows[0]))
tbl.style = "Table Grid"
for row_obj, data in zip(tbl.rows, rows):
    for cell, val in zip(row_obj.cells, data):
        cell.text = str(val)
doc.save("/abs/path/out.docx")
```

**Excel（openpyxl）—— 冻结、列宽、写公式**

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

wb = Workbook(); ws = wb.active; ws.title = "数据"
ws.append(["序号", "姓名", "薪资"])
for i in range(1, 1001):
    ws.append([i, f"员工{i}", 1000 + i])
ws.freeze_panes = "A2"
ws.auto_filter.ref = ws.dimensions
for cell in ws[1]:
    cell.font = Font(bold=True)
    cell.fill = PatternFill("solid", fgColor="EDEDED")
for col, width in (("A", 8), ("B", 14), ("C", 12)):
    ws.column_dimensions[col].width = width
ws["D1"] = "薪资合计"; ws["D2"] = "=SUM(C2:C1001)"   # 公式写成字符串
wb.save("/abs/path/out.xlsx")
```

**PPT（python-pptx）—— 每页 `add_slide`，坐标单位是英寸**

```python
from pptx import Presentation

prs = Presentation()
for title in ["总览", "明细"]:
    slide = prs.slides.add_slide(prs.slide_layouts[1])   # 1 = Title and Content
    slide.shapes.title.text = title
    slide.placeholders[1].text = "要点一\n要点二"
prs.save("/abs/path/out.pptx")
```

**PDF（reportlab）—— 中文用内置 CJK 字体 `STSong-Light`，不需要外部字体文件**

```python
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas

pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
c = canvas.Canvas("/abs/path/out.pdf", pagesize=A4)
c.setFont("STSong-Light", 14); c.drawString(50, A4[1] - 60, "员工数据报告")
c.setFont("STSong-Light", 10); c.drawString(50, A4[1] - 90, "第一行内容")
c.showPage(); c.save()
```

**PDF 页操作（pypdf）**

```python
from pypdf import PdfReader, PdfWriter
w = PdfWriter()
for page in PdfReader("/abs/path/a.pdf").pages:
    w.add_page(page)
w.write("/abs/path/b.pdf")
```

### 性能陷阱（踩过坑，务必遵守）

| 库 | 写法 | 问题 | 正确写法 |
| --- | --- | --- | --- |
| python-docx | 循环里 `table.cell(r, c).text = ...` | `Table.cell()` 每次重建整表单元格列表，**O(n²)**：1000 行 × 10 列要 20 分钟以上 | `for row_obj, row in zip(table.rows, rows): for cell, val in zip(row_obj.cells, row): ...`（1000 行 0.75 秒） |
| openpyxl | 逐格 `ws.cell(r, c).value = ...` 写超大表 | 内存与耗时都高 | 用 `ws.append(row)`；>10 万行换 `XlsxWriter` 的 `write_only` 模式 |
| reportlab | 逐行 `drawString` 不翻页 | 内容跑出页面被丢弃 | 记录 y 坐标，`y < 60` 时 `showPage()` 并重置 y |
| python-pptx | 循环里 `table.cell(r, c)` | 该库是 O(1) 索引，无此问题 | 正常使用即可 |

### 写完后照常验证

```bash
office-python scripts/cli/office_cli.py --tool docx_inspect --params '{"input":"/abs/path/out.docx"}' --pretty
office-python scripts/cli/office_cli.py --tool verify      --params '{"input":"/abs/path/out.docx","no_blank":true}'
```

脚本方式产出的文件与 CLI 产出地位相同：交付前同样要过 Content / Data / Structure / Visual 四道检查。

## 场景路由

| 真实意图 | 必读 SOP | 类型指南 |
| --- | --- | --- |
| 分析表格数据、产出结论/报告 | `references/sop/scenario/数据分析与报告.md` | `references/sop/xlsx/精细操作指南.md` |
| 清洗、规范、校验工作簿 | `references/sop/xlsx/表格清洗与规范化.md` | `references/sop/xlsx/精细操作指南.md` |
| 从材料创建 Word 报告 | `references/sop/scenario/从材料创作文档.md` | `references/sop/docx/精细操作指南.md` |
| 润色、改版式、批注已有 Word | `references/sop/docx/文档审阅与润色.md` | `references/sop/docx/精细操作指南.md` |
| 从分析/材料制作 PPT | `references/sop/scenario/从分析制作演示.md` | `references/sop/pptx/精细操作指南.md` |
| 重构叙事、局部美化已有 PPT | `references/sop/pptx/演示重构与美化.md` | `references/sop/pptx/精细操作指南.md` |
| 多源材料整合为一份交付物 | `references/sop/scenario/多源材料整合.md` | 按目标格式选类型指南 |
| Office↔PDF、合并拆分、最终交付 | `references/sop/pdf/格式转换与交付.md` | `references/sop/pdf/精细操作指南.md` |
| 任意正式交付的质量门 | `references/sop/_meta/质量检查与局部返修.md` | — |

跨格式任务的统一执行协议（Task Model、U-I-C-P-E-V-D、Validation Contract、Shared Facts）见 `references/sop/_meta/统一执行协议.md`。

## 工作模式

- **A. 已有文件精确修改**：`*_inspect` → `*_edit` → `*_inspect`/`*_audit` → 质量检查。不要整份重建。
- **B. 从材料创建新文件**：理解材料 → 规划内容 → `*_create` → `*_edit` 微调 → 质量检查。spec 是结构，不是模板。
- **C. 整体规范化**：先 inspect；确实缺乏统一样式才用 `*_format`，否则用 `*_edit` 选择性修改。

## 共同约束

- 保留原文件（除非用户要求覆盖）；输出路径与输入相同时先确认。
- 优先使用本 Skill 的原子工具；**CLI 覆盖不到的场景（定制、批量、复杂结构、深度读取）直接写 Python 调用 `scripts/` 下的库，不限长度**，见「CLI 覆盖不到时：直接写 Python」。
- 不执行宏；不自动套用固定企业模板、配色或章节结构。
- 涉及 SmartArt、复杂动画、修订记录等保真敏感项时，先备份并说明限制。
- 修改大范围或结构性问题前，先用 `docx_inspect --deep` 判断「局部编辑」还是「重建」，避免漏改 run 级格式污染。
- 质量验证按需组合：Content（`compare_docs`）/ Data（`xlsx_analyze`、公式检查）/ Structure（`*_inspect`、`*_audit`）/ Visual（`verify`、`render_audit`）。

## 自测

`docs/测试集/` 提供四件套标准用例（30 项，覆盖创建/检查/编辑/转换/质量）：

```bash
cd docs/测试集 && office-python run_suite.py
```
