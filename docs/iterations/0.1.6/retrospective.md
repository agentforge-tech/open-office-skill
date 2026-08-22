# open-office-skill 0.1.6 迭代复盘

> 复盘来源：真实已有 DOCX 文档处理案例暴露出的通用 Tool 缺口，以及 0.1.5 之后的能力层审查。
> 核心理念：优先沉淀可复用、可组合、与业务无关的 Office 原子/支撑能力；不把一次业务任务固化成模板或固定 Workflow。

## 一、候选改进点

本次共审查 8 条工具层建议：

1. `docx/retype.py`：段落角色重映射；
2. `docx/inspect.py --deep`：增加编号 `numId/lvl/连续性` 诊断；
3. `quality/compare_docs.py`：编辑/转换前后内容一致性校验；
4. PDF 渲染结果复用，避免一流程重复渲染；
5. 新 Tool 的 CLI / JSON 返回协议规范化；
6. Runtime 自检补充系统工具缺失与降级能力；
7. 排版一致性审计：同级/同 Style 格式漂移、标题安全信号；
8. init 幂等快速路径。

这些候选均来自“业务案例作为试金石”后的通用抽象，不绑定具体行业、文档名称、内容、配色或模板。

## 二、真实问题归类

| 候选 | Task Model | Failure Stage | 类型 | 判断 |
|---|---|---|---|---|
| retype 段落角色重映射 | Edit | Inspect/Execute | Atomic | 立即沉淀 |
| 编号诊断 | Edit | Inspect | Inspection | 立即沉淀 |
| compare_docs 内容保真 | Edit/Convert | Validate | Quality | 立即沉淀 |
| 渲染复用 | Edit/Convert/Workflow | Validate | Quality Runtime | 立即沉淀 |
| CLI/JSON 统一 | 全部 | Execute | Runtime Contract | 部分采纳，渐进迁移 |
| 系统工具降级探查 | 全部 | Inspect/Execute | Runtime | 立即沉淀，但只探查不安装 |
| 排版一致性审计 | Edit | Validate | Quality | 立即沉淀 |
| init 快速路径 | 全部 | Runtime | Runtime | 不重复开发；先验证既有 ready cache |

## 三、关键质疑

### 1. 不把 `retype` 做成“文档重做器”

它只负责显式、可审计的段落角色/Style/Outline 重映射，默认保留正文文本，并提供 dry-run。自动套章节、配色、企业模板不属于该 Tool。

### 2. `compare_docs` 不适用于所有 Transform

Edit/Convert 的目标通常包含内容保真；Transform 的目标是理解、提炼、重组。如果 Word→PPT 仍要求文本完全相等，会错误约束 Transform。因此该 Tool 明确以 Edit/Convert 为主要使用场景。

### 3. CLI/JSON 不进行“大爆改”

统一协议有价值，但不能为了形式统一一次性改写全部稳定 Tool。0.1.6 只定义新 Tool 的 `ok / tool / result / warnings` Envelope，旧 Tool 在真实修改触及时逐步迁移。

### 4. Runtime 自检不能越界成环境管理器

Skill 可以探测 `soffice/pandoc/pdftoppm/pdftotext/qpdf/tesseract` 是否可用，并报告降级能力；不应自动承担 apt/yum、镜像治理、网络安装等 Sandbox/Harness 职责。

### 5. init fast-path 已存在

0.1.5 基线已有 `.ready.json + requirements hash + arch` 快速路径，并由 `test_init_adaptive.py` 覆盖。没有新的失败证据时不重复实现。

## 四、本次版本主题

> **Existing Document Intelligence & Fidelity**：已有文档深度理解、结构角色修复、内容保真与验证效率增强。
