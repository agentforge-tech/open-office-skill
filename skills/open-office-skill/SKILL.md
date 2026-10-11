---
name: open-office-skill
description: 面向 AI Agent 的精细 Office 操作能力：完整的 DOCX/PPTX/XLSX/PDF 可组合原子能力 + 少量真实场景 SOP + 格式转换、渲染与质量验证。
license: MIT
---

# Office 精细操作专家

用于 Word、Excel、PowerPoint、PDF 以及跨格式的办公任务。本文件是**总入口与路由表**：只说明有哪些能力、以及细粒度操作/场景方法分别在哪个 SOP 文件中维护，具体操作指南不再堆在本文件里。

## 核心定位

三层能力体系：

1. **场景 SOP 层** —— 从真实案例沉淀的少量工作方法（按文件类型 + 应用场景分目录）。
2. **Office 原子能力引擎** —— 完整、精确、可组合的 DOCX / XLSX / PPTX / PDF 操作。
3. **验证与返修层** —— Content / Data / Structure / Visual 检查 + 精确局部返修。

```text
面向人：理解 → 组织 → 操作 → 验证 → 交付
面向 Agent：Understand → Inspect → Classify → Plan → Execute → Validate → Deliver
```

任务复杂或跨格式时，先读 [`references/sop/_meta/统一执行协议.md`](references/sop/_meta/统一执行协议.md)（含 U-I-C-P-E-V-D、Task Model、四条原则、Validation Contract、环境初始化）。

## Task Model（任务模型）

`Generate`（生成）· `Edit`（编辑）· `Analyze`（分析）· `Transform`（重构）· `Convert`（转换）· `Workflow`（工作流）。

Task Model 是**路由标签，不是固定工作流**；不要围绕它们写六个大而全的脚本。

## 核心执行原则

1. **先读后写（Read Before Write）**：存在输入文件时先检查结构，再编辑或重建。
2. **Edit 最小改动（Minimal Change）**：默认 `Inspect → Locate → Patch → Validate`，不因局部需求整份重建。
3. **Analyze 证据优先（Evidence First）**：`数据 → 事实 → 计算 → 洞察 → 建议` 可追溯。
4. **Transform ≠ Convert**：Convert 保真；Transform 理解、抽取、重组、重新表达。
5. 保留原文件（除非用户要求覆盖）；优先用 Skill 原子脚本而非临时大段 Office 代码；不执行宏。

## 质量契约

文件保存成功**不等于**任务成功，按任务验证 **Content / Data / Structure / Visual**，并执行 `执行 → 验证 → 局部返修 → 验证 → 交付`。完整契约与工具见 [`references/sop/_meta/质量检查与局部返修.md`](references/sop/_meta/质量检查与局部返修.md)。

## 跨文件一致性

多文件工作流维护统一 Shared Facts（实体、指标、值、单位、时间范围、计算口径、来源、结论），各交付物从同一事实层派生，避免数值/结论漂移。

## 场景路由规则

```text
真实任务 → 分类 Task Model → 选择 1 个主场景 SOP → 按需增加最少辅助 SOP
        → 组合原子能力 → 验证 → 精确局部返修
```

不要仅因文件格式组合不同就新建工作流；SOP 不得强加固定业务指标、章节、配色、版式或模板。

## Agent 快速开始

```bash
cd skills/open-office-skill
python3 auto/init.py
export PATH="$HOME/.local/bin:$PATH"
office-run scripts/common/smoke.py
```

初始化器离线优先、多架构自适应；系统能力探测用 `office-run scripts/common/runtime_probe.py`。详见 [`references/sop/_meta/统一执行协议.md`](references/sop/_meta/统一执行协议.md)。

## 选择工作模式

- **A. 已有文件精确修改**：`inspect → edit.py → inspect/audit → 质量检查`（不要整份重建）。
- **B. 从材料创建新文件**：`理解材料 → 规划内容 → create.py → edit.py 微调 → 质量检查`（spec 是结构，不是模板）。
- **C. 整体规范化**：先 inspect；确实缺乏统一样式才用 `format.py`，否则用 `edit.py` 选择性修改。

## 工具操作路由（细粒度能力在哪里维护）

本文件只列能力类别；**每个类型的核心工具操作在 `精细操作指南.md`，场景工作流在对应场景 SOP，类型内路由在各类型的 `README.md`**。三层路由：SKILL.md → `references/sop/README.md` → 类型目录 `README.md`（再分“核心操作 / 场景”）。

| 类型 | 细粒度能力（概览） | 核心精细化操作 | 场景工作流 |
|---|---|---|---|
| **DOCX** | 创建 · 深度检查（Run/编号/分节/页眉页脚/表格）· 角色重映射 · 精细编辑 · 格式化 · 文本替换 · **插入批注** | [docx/精细操作指南.md](references/sop/docx/精细操作指南.md) | [docx/文档审阅与润色.md](references/sop/docx/文档审阅与润色.md) |
| **XLSX** | 创建 · 检查 · 通用分析画像 · 精细编辑（值/公式/区域/行列/合并/样式/冻结/筛选/图表）· 报表格式化 | [xlsx/精细操作指南.md](references/sop/xlsx/精细操作指南.md) | [xlsx/表格清洗与规范化.md](references/sop/xlsx/表格清洗与规范化.md) |
| **PPTX** | 原语创建（textbox/rect/image/table/chart）· 检查 · 精细编辑 · 字体规范化 · 结构审计 | [pptx/精细操作指南.md](references/sop/pptx/精细操作指南.md) | [pptx/演示重构与美化.md](references/sop/pptx/演示重构与美化.md) |
| **PDF / 转换 / 渲染** | 检查 · 创建 · 合并 · 拆分 · 水印页码 · Pandoc/LibreOffice 转换 · PDF→PNG 渲染 | [pdf/精细操作指南.md](references/sop/pdf/精细操作指南.md) | [pdf/格式转换与交付.md](references/sop/pdf/格式转换与交付.md) |
| **质量与验证** | 内容保真比较 · 布局一致性 · 渲染边界/复核 · 交付验证 · 局部返修 · PPTX 审计 | [_meta/质量检查与局部返修.md](references/sop/_meta/质量检查与局部返修.md) | — |
| **统一协议与环境** | U-I-C-P-E-V-D · Task Model · JSON envelope · 离线初始化 · 运行时探测 | [_meta/统一执行协议.md](references/sop/_meta/统一执行协议.md) | — |

## 场景 SOP 路由（核心）

按**真实工作方法**路由，只读主 SOP 与必需的最少辅助 SOP。SOP 按**文件类型操作**（`docx/ xlsx/ pptx/ pdf/`）与**应用场景**（`scenario/`）分组，跨领域方法放 `_meta/`。

| 真实意图 | 主 SOP | 常用辅助 SOP |
|---|---|---|
| 分析表格数据、发现规律、产出结论/报告 | `scenario/数据分析与报告.md` | 从材料创作文档 / 从分析制作演示 / 质量 |
| 清洗、规范、校验或整理工作簿 | `xlsx/表格清洗与规范化.md` | 质量 / 格式转换 |
| 从材料创建新的 Word 报告/方案/总结 | `scenario/从材料创作文档.md` | 多源材料整合 / 质量 |
| 润色、改版式、批注审阅已有 Word | `docx/文档审阅与润色.md` | 质量 |
| 从分析/报告/笔记/PDF 制作 PPT 汇报 | `scenario/从分析制作演示.md` | 多源材料整合 / 质量 |
| 重构叙事、局部美化已有 PPT | `pptx/演示重构与美化.md` | 质量 |
| 多个 Office/PDF/图片整合为一份交付物 | `scenario/多源材料整合.md` | 从材料创作文档 / 从分析制作演示 / 质量 |
| Office↔PDF、合并拆分、水印、最终交付 | `pdf/格式转换与交付.md` | 质量 |
| 任意正式交付的最终质量门 | `_meta/质量检查与局部返修.md`（辅助 SOP） | — |

### 组合示例

```text
“分析 Excel，给我 Word 报告，再做 PPT”
  主：数据分析与报告 / 辅：从材料创作文档 + 从分析制作演示 / Gate：质量检查与局部返修
“把多个 Excel/Word/PDF 整理成一份汇报”
  主：多源材料整合 / 辅：从分析制作演示 + 质量检查与局部返修
“优化现有 PPT 第 6 页和整体一致性”
  主：演示重构与美化 / 辅：质量检查与局部返修
```

不要为每个行业、报告名、指标集或文件格式序列造专用 SOP；只有反复出现的真实案例暴露无法被现有组合覆盖的**新工作方法**时才新增核心 SOP。

- 总路由：[`references/sop/README.md`](references/sop/README.md)；场景路由：[`references/sop/scenario/README.md`](references/sop/scenario/README.md)；类型路由：`references/sop/<docx|xlsx|pptx|pdf>/README.md`（再分“精细操作指南 / 场景 SOP”）。
- **人工触发的改进复核**：仅当 Skill 制作者明确要求时，才读 [`references/sop/_meta/Skill反馈与改进.md`](references/sop/_meta/Skill反馈与改进.md)；普通任务禁止自动触发。

SOP 规则：**方法稳定、决策动态、原子能力完整。**

## 保真边界

把宏、SmartArt、复杂动画、修订记录、批注、Excel 高级特性以及不受支持的 OOXML 关系视为保真敏感项；低层修改前保留备份，并报告任何已知限制。
