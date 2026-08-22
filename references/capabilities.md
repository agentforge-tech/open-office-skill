# 能力矩阵

## 1. 总览

当前核心 Skill 覆盖四类 Office/PDF 文件，以及转换和质量检查流程。

| 能力域 | 创建 | 检查 | 编辑/格式化 | 合并/拆分 | 转换/渲染 | 质量审计 |
| --- | --- | --- | --- | --- | --- | --- |
| DOCX | ✅ | ✅ | ✅ | — | ✅ | 通过 PDF 渲染复核 |
| PPTX | ✅ | ✅ | ✅ | — | ✅ | ✅ 布局审计 |
| XLSX | ✅ | ✅ | ✅ | — | ✅ | 通过结构/渲染复核 |
| PDF | ✅ | ✅ | 水印/页码 | ✅ | ✅ PNG 渲染 | ✅ 页面复核 |

## 2. DOCX

脚本目录：`skills/open-office-skill/scripts/docx/`

- `create.py`：依据 JSON spec 生成 Word 文档；
- `inspect.py`：读取段落、样式和表格结构；
- `format.py`：规范字体、行距、页边距、标题层级和表格可读性；
- `replace.py`：文本替换。

适合报告、说明书、技术方案、业务文档等标准文档自动化。

## 3. PPTX

脚本目录：`skills/open-office-skill/scripts/pptx/`

- `create.py`：依据 JSON spec 生成演示文稿；
- `inspect.py`：检查幻灯片和形状几何信息；
- `format.py`：规范标题、正文层级、边距、对齐和留白；
- `audit.py`：检查基本越界和重叠问题。

适合自动出稿、批量汇报材料和生成后基础版式检查。

## 4. XLSX

脚本目录：`skills/open-office-skill/scripts/xlsx/`

- `create.py`：由 CSV/JSON 生成工作簿；
- `inspect.py`：检查 Sheet、数据范围和公式；
- `format.py`：冻结表头、筛选、列宽、数字格式和网格线等报表化处理。

适合分析报表、测试集、运营数据和结构化结果交付。

## 5. PDF

脚本目录：`skills/open-office-skill/scripts/pdf/`

- `create.py`：生成简单 PDF；
- `inspect.py`：读取页数和文本；
- `merge.py`：合并 PDF；
- `split.py`：按页拆分；
- `stamp.py`：增加水印和页码。

## 6. 转换与渲染

脚本目录：`skills/open-office-skill/scripts/convert/`

- `pandoc_convert.py`：适合 Markdown / HTML / DOCX / EPUB 等文本型格式转换；
- `office_convert.py`：通过 LibreOffice Headless 做 Office/PDF 等格式转换；
- `render_pdf.py`：通过 Poppler 将 PDF 页面渲染为 PNG。

## 7. 质量闭环

`skills/open-office-skill/scripts/quality/render_review.py` 用于形成：

```text
编辑/生成 → 转 PDF → PDF 页面渲染 PNG → 检查 → 修订
```

这种质量环尤其适合 Agent 生成的文档：结构正确并不等于视觉交付正确，最终页面仍需要渲染层面的检查。
