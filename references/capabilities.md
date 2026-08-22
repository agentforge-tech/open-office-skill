# 能力矩阵

> 对应核心 Skill：`open-office-skill 2.1.0`

## 1. 总览

当前核心 Skill 覆盖 DOCX、PPTX、XLSX、PDF，以及运行时准备、动态探查、冒烟验证、格式转换和质量闭环。

| 能力域 | 创建 | 检查 | 编辑/格式化 | 转换/渲染 | 自动断言 | 典型用途 |
| --- | --- | --- | --- | --- | --- | --- |
| DOCX | ✅ | ✅ | ✅ | ✅ | 通过转 PDF 后检查 | 报告、方案、说明书 |
| PPTX | ✅ | ✅ | ✅ | ✅ | 布局审计 + 转 PDF 检查 | 汇报、演示稿 |
| XLSX | ✅ | ✅ | ✅ | ✅ | 结构检查 + 转 PDF 检查 | 数据分析、运营报表 |
| PDF | ✅ | ✅ | 水印/页码 | ✅ PNG 渲染 | ✅ 页数/文本/空白页/字符数 | 交付件、归档 |
| Runtime | — | ✅ | — | — | ✅ smoke | Agent 初始化与环境判断 |

## 2. DOCX

目录：`skills/open-office-skill/scripts/docx/`

- `create.py`：依据 JSON spec 生成 Word 文档；
- `inspect.py`：读取段落、样式和表格结构；
- `format.py`：规范字体、行距、页边距、标题层级和表格可读性；
- `replace.py`：文本替换。

## 3. PPTX

目录：`skills/open-office-skill/scripts/pptx/`

- `create.py`：依据 JSON spec 生成演示文稿；
- `inspect.py`：检查幻灯片和形状几何信息；
- `format.py`：规范标题、正文层级、边距、对齐和留白；
- `audit.py`：检查基本越界和重叠问题。

## 4. XLSX

目录：`skills/open-office-skill/scripts/xlsx/`

- `create.py`：由 CSV/JSON 生成工作簿；
- `inspect.py`：检查 Sheet、数据范围和公式；
- `format.py`：冻结表头、筛选、列宽、数字格式和网格线等报表化处理。

## 5. PDF

目录：`skills/open-office-skill/scripts/pdf/`

- `create.py`：生成简单 PDF；
- `inspect.py`：读取页数和文本；
- `merge.py`：合并 PDF；
- `split.py`：按页拆分；
- `stamp.py`：增加水印和页码。

## 6. Agent 工作就绪能力（2.1.0）

### 6.1 runtime_probe.py

目录：`scripts/common/runtime_probe.py`

用于动态探查：

- Skill 根目录；
- 当前可发现 runtime；
- `office-python` / `office-run` 位置；
- DOCX / PPTX / XLSX / PDF 对应 Python 库的 import 健康度；
- 推荐 `PYTHONPATH`。

重点是**运行时发现，而不是固定路径约定**。

### 6.2 smoke.py

目录：`scripts/common/smoke.py`

一条命令完成 DOCX / PPTX / XLSX / PDF 四格式“创建 → 读回”验证：

```bash
office-run scripts/common/smoke.py
```

输出 JSON，`all_ok=true` 且 exit code `0` 代表 Python Office 链路可用。

## 7. 转换与渲染

目录：`skills/open-office-skill/scripts/convert/`

- `pandoc_convert.py`：Markdown / HTML / DOCX / EPUB 等文本型格式转换；
- `office_convert.py`：通过 LibreOffice Headless 做 Office / PDF 格式转换；
- `render_pdf.py`：通过 Poppler 将 PDF 页面渲染为 PNG。

## 8. 自动质量断言（2.1.0）

`skills/open-office-skill/scripts/quality/check_pdf.py` 支持：

| 参数 | 作用 |
| --- | --- |
| `--expect-pages N` | 断言精确页数 |
| `--max-pages N` | 断言最大页数 |
| `--expect-text a,b,c` | 断言提取文本包含关键词 |
| `--no-blank` | 不允许整页空白 |
| `--min-chars N` | 每页至少 N 个字符 |

示例：

```bash
office-run scripts/quality/check_pdf.py out.pdf \
  --expect-text "结论,建议" \
  --no-blank \
  --min-chars 20
```

## 9. 质量闭环

推荐流程：

```text
创建/编辑
  ↓
结构检查
  ↓
转换为 PDF
  ↓
check_pdf.py 机器断言
  ↓
PDF 渲染 PNG
  ↓
视觉复核
  ↓
必要时修订并重跑
```

2.1.0 的关键变化是：**视觉检查之前先增加可自动执行的机器质量门禁**。
