# 能力矩阵

> 对应版本：`open-office-skill 0.1.6`

## DOCX

| 脚本 | 能力 |
| --- | --- |
| `create.py` | 从结构化 spec 创建文档 |
| `inspect.py` | 段落、Run、编号 numId/lvl/连续性、Section/Header/Footer、表格 grid/merge/nesting 深度检查 |
| `retype.py` | 段落角色/Style/Outline 显式重映射，支持 dry-run，默认保留文本 |
| `edit.py` | 段落/Run/表格/页边距/图片等精细编辑 |
| `format.py` | 全局版式规范化 |
| `replace.py` | 文本替换 |

## XLSX

| 脚本 | 能力 |
| --- | --- |
| `create.py` | CSV/JSON 创建工作簿 |
| `inspect.py` | Sheet、范围、公式检查 |
| `analyze.py` | 通用列级画像：类型、空值、唯一性、分布、数值/日期统计、重复行与质量信号；不固化业务 KPI |
| `edit.py` | 值/公式/范围/行列/样式/宽高/筛选/图表/Sheet 精细编辑 |
| `format.py` | 报表化全局整理 |

## PPTX

| 脚本 | 能力 |
| --- | --- |
| `create.py` | `textbox / rect / image / table / chart` 可组合原子创建；兼容旧 title+bullets |
| `inspect.py` | Slide/Shape 结构与几何检查 |
| `edit.py` | 文本、字体、位置尺寸、图片、文本框、形状精细编辑 |
| `format.py` | 全局字体规范化 |
| `audit.py` | 越界、安全边距、文本密度与重度重叠审计 |

> 0.1.2 不内置 `corporate/light` 等固定主题，也不内置固定 KPI 卡片模板。上层页面由基础原子结构和用户输入 style token 动态组合。

## PDF

create / inspect / merge / split / stamp。

## Conversion

- `office_convert.py`：LibreOffice 保真转换；默认 `suffix-source` 防止同名结果静默覆盖；支持 `error/overwrite` 显式策略。
- `pandoc_convert.py`：文本语义型格式转换。
- `render_pdf.py`：PDF → PNG。

## Runtime & Quality

- offline-first bundled wheels
- amd64 / arm64
- PyPI fallback
- `office-python` / `office-run`
- runtime probe + system capability/degraded-mode probe
- smoke test
- ready cache
- `check_pdf.py`：文本、页数、空白页等 PDF 断言
- `render_audit.py`：真实渲染内容边界审计
- `verify.py`：对现有 DOCX/PPTX/PDF 的通用交付验证；支持持久 `--artifacts-dir` 与渲染复用，不负责内容生成
- `compare_docs.py`：DOCX/PPTX/XLSX/PDF 内容保真比较，优先用于 Edit/Convert
- `layout_consistency.py`：DOCX 同 Style 格式漂移与 Heading keep-with-next 安全信号
- `render_review.py`：PDF 渲染结果按 source hash + DPI 复用
- `common/layout.py`：启发式布局估算，最终以真实渲染为准

## Scenario SOPs

Skill 内 `references/sop/` 提供真实办公场景 SOP，固定工作阶段和判断原则，不固定最终模板。0.1.2 新增泛化“数据分析结果 → 演示材料”SOP。

## 0.1.3 场景 SOP 覆盖

能力层保持 0.1.2 全量能力，并在其上补齐真实工作方法路由：数据分析、表格清洗、从材料创作文档、文档润色、从材料制作演示、演示重构、多源材料整合、格式转换，以及可复用的质量检查/局部返修辅助 SOP。复杂任务通过 SOP 组合使用完整原子能力，不新增固定文件链路 Workflow。


## 0.1.4 方法论能力

- Task Model routing: Generate / Edit / Analyze / Transform / Convert / Workflow；
- Agent protocol: Understand / Inspect / Classify / Plan / Execute / Validate / Deliver；
- Edit contract: Read Before Write + Minimal Change；
- Analyze contract: Evidence First；
- Transform contract: Transform ≠ Convert；
- Validation contract: Content / Data / Structure / Visual；
- Workflow consistency: Shared Facts。

这些属于方法论/路由能力，不替代也不减少上面的 DOCX/XLSX/PPTX/PDF Engine。


## 0.1.5 DOCX 深度检查与修复能力

- `docx/inspect.py --deep`：Run 字体/字号/颜色/粗斜体、负缩进信号、Section 方向/页边距/页眉页脚、表格 tblGrid/gridSpan/vMerge/嵌套表。
- `docx/edit.py`：`set_table_layout`、`set_fonts`、`set_section`、`set_header_text`、`set_footer_text`、`add_page_field`、`first_line_chars`；`add_table` 支持先写数据再 merge，减少合并索引错误。
- `check_pdf.py`：expected text 空白归一化，降低 Word PAGE 字段/CJK 提取产生空格导致的误报；`--bbox-margin` 可选检查文本边界。
- `format.py` 明确只用于合理的全局归一化，不承担复杂结构修复。


## 0.1.6 已有文档智能与保真

- `docx/retype.py`：用显式 selector 修复段落角色/Style/Outline，支持 dry-run，不引入固定模板；
- `docx/inspect.py --deep`：编号诊断加入 numId/lvl/abstractNum/format/levelText/continuity 与层级跳变信号；
- `quality/compare_docs.py`：跨 DOCX/PPTX/XLSX/PDF 内容保真比较；
- `quality/layout_consistency.py`：同 Style 格式漂移与 Heading 安全信号；
- `quality/verify.py` / `render_review.py`：渲染产物缓存复用；
- `runtime_probe.py`：系统工具 capability/degraded 报告；
- 新 Tool 使用渐进式 JSON envelope；已有稳定 Tool 不为统一协议一次性重写；
- init ready cache 已存在且继续由历史测试覆盖，本版不重复实现。
