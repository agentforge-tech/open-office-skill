# 更新日志

`open-office-skill` 的重要版本变化记录于此。

从 `0.1.2` 开始，真实执行证据、复盘和工程决策统一保存在 `docs/iterations/<version>/`。这些内容属于仓库治理资料，永远不会进入 `skills/` 运行时 Skill 包。

[中文](CHANGELOG.zh-CN.md) | [English](CHANGELOG.md)

## 0.1.6 - 2026-08-23

### 新增

- `docx/retype.py`：显式 selector 驱动的段落角色/Style/Outline 重映射，支持 `--dry-run`。
- `docx/inspect.py --deep` 编号诊断：numId/lvl/abstract definition/format/levelText/continuity 与层级跳变信号。
- `quality/compare_docs.py`：DOCX/PPTX/XLSX/PDF 内容保真比较。
- `quality/layout_consistency.py`：DOCX 同 Style 格式漂移与 Heading keep-with-next 安全信号。
- `common/render_cache.py`：PDF 按 source hash + DPI 的渲染缓存。
- `common/cli.py`：新 Tool 的渐进式 JSON Envelope。
- `test/test_v016.py`：0.1.6 新增/修改 Tool 的 7 项直接回归测试。
- `docs/iterations/0.1.6/` 与 `docs/versions/0.1.6.md`。

### 增强

- `verify.py --artifacts-dir` 持久保存 PDF、渲染页和验证结果，重复验证可复用渲染。
- `render_review.py` 复用已存在的 PDF 页面渲染。
- `runtime_probe.py` 增加 LibreOffice/Pandoc/Poppler/qpdf/Tesseract capability/degraded 报告。
- 文档修改 SOP 增加 Role Repair 与编辑前后内容保真验证。
- Quality SOP 增加 compare / consistency / render reuse。

### 设计取舍

- `retype` 不做业务模板或整文重建器，默认保持文本内容。
- `compare_docs` 主要服务 Edit/Convert；Transform 不机械要求文本完全一致。
- CLI/JSON 只对新 Tool 先统一，稳定旧 Tool 不做一次性大迁移。
- Runtime 只探查系统工具和降级能力，不承担 OS 包安装。
- init ready cache 已存在且测试通过，本版本不重复实现快速路径。

### 测试

- 0.1.6 专项：7/7。
- 历史回归累计：52 个自动化测试全部通过。
- DOCX/PPTX/XLSX/PDF Smoke：`all_ok=true`。

详细迭代：[`docs/iterations/0.1.6/0.1.6.md`](docs/iterations/0.1.6/0.1.6.md)。

## 0.1.5 - 2026-08-22

### 新增

- `docx/inspect.py --deep`：Run 级格式、分节、页眉页脚、表格 merge/grid/nesting 与异常信号。
- DOCX 通用原子能力：固定表格 grid 布局、CJK 字体映射、Section 控制、Header/Footer、实时 PAGE 字段、字符单位首行缩进。
- `quality/check_pdf.py --bbox-margin` 可选文本边界断言。
- `test/test_v015.py`，对本版本每个修改 Tool 提供针对性回归测试。
- 补齐 `docs/versions/0.1.2` ~ `0.1.5` 版本摘要与 0.1.5 迭代记录。

### 变更

- `check_pdf.py` expected text 改为空白归一化匹配，降低 PAGE 字段/CJK 提取空格导致的误报。
- `docx/edit.py add_table` 先写数据再合并单元格，并在 merge 后同步固定列宽。
- 文档修复 SOP 增加“精确局部 Edit vs 有依据的系统性 Rebuild”决策边界。
- `SKILL.md` 明确 `format.py` 边界，并补 deep inspect / PDF Quality 命令示例。
- 版本治理新增硬门槛：所有 Tool 修改必须有针对性测试并实际通过。
- 项目与 Skill 版本统一升级到 0.1.5。

### 明确未增加

- 不新增固定“乱排版文档修复模板”。
- 暂不新增目录页码回填专用 Tool，继续作为 SOP 观察项。

详细迭代：[`docs/iterations/0.1.5/0.1.5.md`](docs/iterations/0.1.5/0.1.5.md)。

## 0.1.4 - 2026-08-22

### 新增

- 新增统一 Office 执行协议：`Understand → Inspect → Classify → Plan → Execute → Validate → Deliver`。
- 新增六类可组合 Task Model：`Generate / Edit / Analyze / Transform / Convert / Workflow`，只用于分类与路由，不固化为 Workflow。
- Skill 内新增 `references/sop/office-unified-execution-protocol.md`。
- 新增 Content / Data / Structure / Visual 四级质量契约。
- Workflow 新增 Shared Facts 方法，保证跨 XLSX/DOCX/PPTX/PDF 的指标、单位、时间范围、来源和结论一致。
- 新增 `docs/design/office-task-model-and-execution-protocol.md`。
- 将完整市场调研报告归档至 `docs/research/office-market-scenarios-and-sop-research-2026-08-22.md`。
- 新增 `docs/iterations/0.1.4/retrospective.md` 和 `docs/iterations/0.1.4/0.1.4.md`。
- README / CHANGELOG 增加中英文双版本。

### 优化

- 将 Read Before Write、Minimal Change、Evidence First、Transform ≠ Convert 提升为核心执行原则。
- 为核心 Scenario SOP 标注 Task Model，但不使用六个通用大 Workflow 取代真实场景 SOP。
- 质量 SOP 统一到 Content/Data/Structure/Visual 四级验证。
- 多源/跨格式 Workflow 明确 Shared Facts 一致性要求。
- Skill Feedback SOP 增加 Task Model 与 Failure Stage 维度，方便后续按真实失败阶段持续迭代。
- 项目与 Skill 版本统一升级到 0.1.4。

### 能力保持

- 不删除 0.1.3 的任何 Office Engine 脚本；本版本主要升级 Agent 的理解、分类、规划、SOP 路由与验证方法论。
- 暂不引入重型 Office Orchestrator，继续以 `SKILL.md + Scenario SOP Router` 作为轻量协调层。

详细记录：[`docs/iterations/0.1.4/0.1.4.md`](docs/iterations/0.1.4/0.1.4.md)。

## 0.1.3 - 2026-08-22

### 新增

- 新增“从材料创作文档” SOP；
- 新增“多源材料整合” SOP；
- 新增“Office 质量检查与局部返修”通用辅助 SOP；
- 新增 `docs/design/scenario-sop-routing.md`；
- 新增 0.1.3 迭代复盘与落地记录。

### 优化

- README 从文件格式能力列表升级为真实办公场景入口；
- `SKILL.md` 使用 `1 个主 SOP + 0~2 个辅助 SOP + 完整原子能力` 路由真实任务；
- 演示材料 SOP 泛化为支持分析、报告、笔记、PDF 等材料输入；
- 既有 Excel/Word/PPT/转换 SOP 增加动态判断、组合边界与质量闭环；
- Skill Feedback 优先优化已有 SOP，只有出现真正新工作方法才新增 SOP；
- 项目与 Skill 版本升级至 0.1.3。

### 能力保持

- 不删除任何 DOCX/XLSX/PPTX/PDF 原子、分析、转换、运行时和质量能力，SOP 收敛只改变路由，不收缩能力。

## 0.1.2 - 2026-08-22

### 新增

- PPTX `create.py` 增加 `textbox / rect / image / table / chart` 可组合原子结构，同时兼容旧 `title + bullets`；
- 新增 `xlsx/analyze.py` 通用列画像与质量信号，不写死业务 KPI；
- 新增 `render_audit.py`、`verify.py` 和 `common/layout.py`；
- 新增真实“分析→演示” SOP；
- 新增 `bin/start_iteration.py` 和标准版本迭代目录；
- 新增 0.1.2 回归测试。

### 优化

- `pptx/audit.py` 增强结构边界、安全边距、文本密度和重叠检查；
- `office_convert.py` 默认处理同名输出冲突；
- Excel 分析 SOP 使用通用画像 + 新质量闭环。

### 明确不做

- 不内置固定 corporate/light 主题库；
- 不写死 `kpi_card / badge` 业务组件模板；
- 不建立案例专用 Excel→DOCX→PPTX 固定 Workflow。

## 0.1.1 - 2026-08-22

### 新增

- 新增 DOCX / XLSX / PPTX 精细原子编辑入口；
- 新增真实 Office 场景 SOP；
- 新增仅人为触发的 `skill-feedback-and-improvement.md`；
- 新增项目级版本历史文档。

### 优化

- 项目版本统一进入 `0.1.x`；
- 核心定位升级为“精细 Office 原子能力 + 真实场景 SOP + 质量闭环”。

## 0.1.0 - 2026-08-22

开源基线：包含 DOCX/PPTX/XLSX/PDF 创建与检查、格式化、转换/渲染、离线优先初始化、运行时探查、Smoke Test、PDF 自动断言与 ready cache。
