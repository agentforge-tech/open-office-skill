# open-office-skill 执行复盘与下一版本沉淀建议

> 场景：Excel 综合测试数据集（5 表 / 6,800 行）→ 分析 → DOCX 报告 → PPTX 演示 + 双版本 PDF
> 时间：2026-08-22 ｜ 基于真实执行过程复盘

---

## 一、执行过程复盘

### 1.1 阶段与用时分布

| 阶段 | 主要动作 | 技能覆盖度 |
|---|---|---|
| 附件获取 | 127.0.0.1 不通 → host.docker.internal 取回 | 环境问题（非技能） |
| Excel 解析 | `xlsx/inspect.py` 概览 + 手写统计脚本 | 部分覆盖（结构 30% / 分析 0%） |
| 口径校验 | 金额公式一致性、状态×时间联动 手写 | 0%（全手写） |
| DOCX 生成 | gen_spec + `docx/create.py` + 手写排版增强 | 60%（排版增强全手写） |
| PPTX 生成 | `pptx/create.py` 能力不足 → 全手写 9 页 | 10%（仅 textbox） |
| 质量闭环 | 转 PDF → `check_pdf.py` → 渲染 PNG → 像素分析 | 50%（边界/溢出检测靠手写 PIL） |
| 布局修复 | 定位底部超界 → 压缩坐标/行高/字号 → 重渲染 | 0%（人工迭代） |
| 交付 | 多格式下载链接 | 100% |

### 1.2 关键决策记录

- **PPTX 放弃 create.py 改用全手写**：create.py 仅支持 title+bullets，无法表达 KPI 卡片、表格、色块、柱状图，9 页内容约 90% 为手写代码。
- **布局超界修复采用"像素定位法"**：渲染 PNG 后逐行扫描非白色像素，求内容最底部 y 占比，量化每页超界程度（如综合结论页 99.9%），再针对性压缩。
- **同名 PDF 冲突处理**：DOCX 与 PPTX 转 PDF 都输出 `分析报告.pdf` 互相覆盖，最后手动建临时目录分转再改名区分。

---

## 二、可改进点（结合证据）

### 2.1 PPTX 生成能力断层（本次最痛）
- `pptx/create.py` 只支持 `title + bullets`，无表格、无形状、无配色、无主题。
- 实际演示材料需求：KPI 数字卡片、分区徽章（badge）、分布表格、柱状图、封面、统一配色——全部手写 python-pptx 约 300 行。
- **建议**：create spec 扩展内容类型：`table` / `kpi_card` / `badge` / `chart`（柱、饼）/ `rect` 色块 / `theme` 配色字体；让 80% 的演示场景免手写。

### 2.2 布局溢出无预防、无自动化检测
- 首版渲染出现底部贴底（综合结论 99.9%、订单金额 97.2%），只能渲染后人工看。
- `check_pdf.py` 仅断言：关键词存在、无空白页、最少字符数——**不检测内容是否超出安全边距、不检测元素重叠**。
- **建议**：
  1. 创建期边界校验：shape 坐标+尺寸超出 slide 或重叠时告警；
  2. 渲染期审计：新增 `render_audit`，输出每页内容边界（top/right/bottom/left 像素占比）+ 溢出/重叠标志的结构化 JSON，支持阈值断言（如 bottom < 95%）。

### 2.3 行高/尺寸估算与实际渲染脱节
- 表格 `row_height=0.28in` 与 LibreOffice 实际渲染高度不一致，压缩行高需反复试错（0.35→0.28→0.26→0.24）。
- **建议**：提供 `layout.estimate_row_height(texts, font_size, col_width)` 估算函数，内置"字体行高系数 + 自动换行行数"模型；并给出默认安全边距（底部 ≥8%）。

### 2.4 转换输出同名覆盖
- `office_convert.py` 对 DOCX/PPTX 同名转 PDF 静默覆盖（`分析报告.pdf` 被覆盖 3 次）。
- **建议**：输出已存在且来源不同时自动加后缀（`-docx` / `-pptx`）或拒绝并提示。

### 2.5 Excel 分析层缺失
- `xlsx/inspect.py` 只给结构预览；分布统计、空值率、唯一性、数值概要、月度趋势、口径校验（公式一致性、状态×时间联动）全部手写。
- **建议**：新增 `xlsx/analyze.py`：列级概要（类型/空值/唯一/分布/数值统计）+ 数据质量评分 + 常用口径校验模板，输出结构化 JSON 直接对接报告生成。

### 2.6 模板与主题资产未沉淀
- KPI 卡片、badge、深蓝配色 `#1F4E79`、封面版式在 DOCX/PPTX 两轮中反复手写。
- **建议**：内置 2~3 套主题资产（配色、字体、组件样式），spec 中以 `theme: "corporate"` 引用；沉淀"数据报告"组件库（kpi_card/badge/dist_table/柱状图）。

### 2.7 质量闭环未工具化
- 修改布局后需手动串联：生成 → 转 PDF → 渲染 → 像素分析 → 改坐标，迭代 3+ 轮。
- **建议**：提供 `verify.py <输入> --format pptx|docx` 一键闭环：create→convert→render→audit→输出结构化报告，定位到"第几页哪个元素超界"。

---

## 三、下一版本值得沉淀的能力清单

### P0（本次直接痛点）
| 能力 | 形态 | 解决 |
|---|---|---|
| PPTX spec 扩展（table/kpi/badge/chart/rect/theme） | create.py 内容类型 | 消除 90% 手写 |
| 渲染审计 render_audit（边界/溢出/重叠 + 阈值断言） | scripts/quality/ | 替代手写像素分析 |
| 转换同名冲突处理 | office_convert.py | 避免静默覆盖 |

### P1（效率显著提升）
| 能力 | 形态 | 解决 |
|---|---|---|
| xlsx/analyze.py 自动分析（列概要/质量评分/口径校验） | scripts/xlsx/ | 分析零手写 |
| 一键质量闭环 verify.py | scripts/quality/ | 布局迭代自动化 |
| 行高/尺寸估算工具 layout.py | scripts/common/ | 减少试错轮次 |

### P2（资产沉淀）
| 能力 | 形态 | 解决 |
|---|---|---|
| 数据报告主题 + 组件库（corporate/light 等） | examples/themes | 风格统一、复用 |
| 分析→报告 SOP 样例（本案例沉淀为 reference 场景） | references/sop/ | 新用户开箱即用 |

---

## 四、沉淀到技能的建议位置

- 新脚本：`scripts/pptx/` 增加表格/图表/主题支持；`scripts/quality/render_audit.py`、`scripts/xlsx/analyze.py`、`scripts/quality/verify.py`。
- 公共模块：`scripts/common/layout.py`（尺寸估算、安全边距、边界校验）。
- 资产：`examples/themes/corporate.json` + `examples/specs/dashboard-report.json`。
- SOP：新增 `references/sop/analysis-to-presentation.md`，沉淀"分析→DOCX→PPTX→双 PDF→布局校验"全链路最佳实践（含本案例）。
