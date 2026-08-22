# 能力矩阵

> 对应版本：`open-office-skill 0.1.1`

## DOCX

| 脚本 | 能力 |
| --- | --- |
| `create.py` | 从结构化 spec 创建文档 |
| `inspect.py` | 段落、样式、表格结构检查 |
| `edit.py` | 段落/Run/表格/页边距/图片等精细编辑 |
| `format.py` | 全局版式规范化 |
| `replace.py` | 文本替换 |

## XLSX

| 脚本 | 能力 |
| --- | --- |
| `create.py` | CSV/JSON 创建工作簿 |
| `inspect.py` | Sheet、范围、公式检查 |
| `edit.py` | 值/公式/范围/行列/样式/宽高/筛选/图表/Sheet 精细编辑 |
| `format.py` | 报表化全局整理 |

## PPTX

| 脚本 | 能力 |
| --- | --- |
| `create.py` | 创建基础演示稿 |
| `inspect.py` | Slide/Shape 结构与几何检查 |
| `edit.py` | 文本、字体、位置尺寸、图片、文本框、形状精细编辑 |
| `format.py` | 全局字体规范化 |
| `audit.py` | 越界与重叠审计 |

## PDF

create / inspect / merge / split / stamp。

## Runtime & Quality

- offline-first bundled wheels
- amd64 / arm64
- PyPI fallback
- `office-python` / `office-run`
- runtime probe
- smoke test
- ready cache
- `check_pdf.py`
- PDF → PNG render review

## Scenario SOPs

Skill 内 `references/sop/` 提供真实办公场景 SOP，固定工作阶段和判断原则，不固定最终模板。
