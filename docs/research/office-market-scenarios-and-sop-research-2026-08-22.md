# Office 四件套真实市场场景调研与核心 SOP 最终结论报告

> 调研日期：2026-08-22  
> 调研范围：Word / Writer、Excel / Spreadsheet、PowerPoint / Presentation、PDF，以及跨格式 Office 工作流  
> 调研目的：从真实市场产品、模板供给、公开下载热度与主流 AI Office 产品能力中，识别高频办公场景，并进一步抽象出可复用于通用 Office Skill 的核心执行 SOP。

---

# 第一章 市场调研分析

## 1.1 调研方法

本次调研不是从“Office 软件有哪些功能”出发，而是从“市场上用户究竟反复在做哪些工作”出发。

主要参考以下几类真实市场信号：

1. **WPS Template 模板市场**
   - 观察 Business、Plan、Report、Finance、Schedule、Meeting、Sales、Budget、Purchase、Contract、Resume、Letter 等标签。
   - 使用模板数量和公开累计下载量作为场景成熟度与热度的方向性指标。

2. **Microsoft Create**
   - 观察 Microsoft 官方在 Word、Excel、PowerPoint 首页重点推荐的模板与任务入口。
   - 重点验证 Resume、Minutes、Budget、Gantt、Invoice、Schedule、Tracker、Pitch Deck 等场景是否为主流办公需求。

3. **Google Workspace**
   - 观察 Google Docs、Sheets、Slides 以及 Gemini in Workspace 当前产品化的 AI 场景。
   - 重点验证结构化文档生成、表格分析、公式、数据清洗、Pivot、图表、从 Docs/Sheets/PDF 生成演示等新一代 AI Office 工作流。

4. **Adobe Acrobat**
   - 观察 PDF 在线工具与 AI 能力。
   - 重点验证 PDF 转换、OCR、合并拆分、页面处理、签名、保护、摘要与问答等场景。

5. **Canva / Smartsheet**
   - 用于交叉验证 Business Presentation、Report、Project Tracking、Gantt、Dashboard、Timeline、Budget 等办公场景的成熟度。

因此，最终优先级不是单纯按模板数量排序，而是综合：

> **跨平台重复出现程度 + 模板市场热度 + 企业工作流复用度 + AI Office 产品化程度**

---

## 1.2 市场数据所呈现出的核心趋势

WPS 模板市场当前公开数据提供了很有价值的量化信号：

| 标签 | 模板总量 | Presentation | Writer | Spreadsheet | 主要结论 |
|---|---:|---:|---:|---:|---|
| Business | 1,986 | 980 | 617 | 365 | 企业综合办公场景最丰富 |
| Plan | 939 | 694 | 126 | 113 | 计划、方案高度偏向 PPT |
| Report | 916 | 780 | 26 | 107 | 报告、汇报高度偏向 PPT |
| Letter | 536 | - | 509 | - | Word 正式信函需求成熟 |
| Resume | 308 | 3 | 291 | - | 简历是 Word 典型高频场景 |
| Finance | 302 | 83 | 42 | 177 | 财务以 Excel 为中心 |
| Schedule | 248 | 26 | 43 | 170 | 排期、项目、Tracker 偏 Excel |
| Meeting | 155 | 123 | 13 | 19 | 会议材料明显偏 PPT |
| Sales | 99 | 6 | 6 | 86 | 销售分析明显偏 Excel |
| Budget | 78 | - | - | 78 | 预算几乎是纯 Excel 场景 |
| Purchase | 69 | - | 9 | 60 | 采购、比价、进销存偏 Excel |
| Contract | 31 | - | 22 | 9 | 合同正文偏 Word，管理延伸到 Excel |

同时，公开模板中还可以观察到大量百万级累计下载的财务报表、费用报销、简历、会议纪要等内容。

这说明市场上的 Office 使用并不是平均分布，而是高度集中在少数大类任务中。

---

## 1.3 Word：核心不是“写文章”，而是正式结构化文档

Word 的高频场景集中在：

- 工作总结；
- 周报、月报、年度报告；
- 项目方案；
- 技术方案；
- 商业计划书；
- 调研报告；
- 会议纪要；
- 简历、求职信；
- 通知、公告、商务信函；
- 合同、NDA；
- SOP、操作手册；
- 制度、岗位说明；
- 投标、验收、复盘等正式文档。

更值得关注的是，AI Office 正在明显增加：

- 润色；
- 扩写；
- 缩写；
- 翻译；
- 修复排版；
- 套模板；
- 长文档重组；
- 基于已有材料继续编辑。

因此，Word Skill 的真实核心不是：

> “能不能新建一个 DOCX。”

而是：

> **能不能理解已有文档结构，并在不破坏原内容的前提下完成生成、编辑、重构与高质量排版。**

---

## 1.4 Excel：四件套中最强的“业务执行型”载体

Excel 市场场景非常集中，并且具备强业务属性。

最常见的场景包括：

### 财务类

- 预算；
- 收支；
- 费用；
- 现金流；
- 应收应付；
- 发票；
- 利润；
- 成本。

### 销售类

- 销售日报/月报；
- 销售排名；
- 目标达成率；
- Pipeline；
- 客户台账；
- 区域/产品分析。

### 项目管理类

- Task Tracker；
- Gantt；
- 里程碑；
- 项目计划；
- 多项目看板；
- 工时表。

### 供应链类

- 采购申请；
- 供应商比价；
- 采购进度；
- 库存台账；
- 库存预警；
- 盘点。

### HR 与运营类

- 员工花名册；
- 考勤；
- 排班；
- KPI；
- 培训；
- 合同台账；
- 固定资产。

此外，还有一类非常重要的“表格操作型需求”：

- 数据清洗；
- 去重；
- 格式统一；
- 拆列、合列；
- 多 Sheet 汇总；
- 多文件合并；
- XLOOKUP/VLOOKUP；
- 复杂公式；
- 公式排错；
- Pivot；
- 条件格式；
- 图表；
- 同比、环比；
- 异常检测；
- Dashboard。

因此 Excel 是四件套中最值得重点投入自动化能力的部分。

其核心不是“创建表格”，而是：

> **把业务数据变成可计算、可分析、可追踪、可决策的信息系统。**

---

## 1.5 PowerPoint：市场最大的需求不是“演讲”，而是“汇报与说服”

市场数据非常明确：

- Report 916 个模板中，780 个属于 Presentation；
- Plan 939 个模板中，694 个属于 Presentation；
- Meeting 155 个模板中，123 个属于 Presentation。

因此 PPT 的核心市场场景可以归纳为：

### 工作与项目汇报

- 周报、月报；
- 季度、年度总结；
- 项目汇报；
- 项目启动；
- 项目复盘。

### 方案与商业表达

- 项目方案；
- 技术方案；
- 商业计划；
- Pitch Deck；
- 公司介绍；
- 产品介绍；
- 销售提案；
- 客户汇报；
- 战略规划。

### 分析类

- 市场调研；
- 竞品分析；
- 销售分析；
- 财务经营分析；
- KPI Dashboard。

### 教学与知识传播

- 培训；
- Onboarding；
- 课程；
- 论文答辩；
- 学术报告。

AI 时代的 PPT 又进一步向以下方向发展：

- Word → PPT；
- PDF → PPT；
- Excel → PPT；
- 已有 PPT → 品牌模板；
- 自动生成图表；
- 自动生成架构图、流程图、时间线；
- 自动压缩/扩展页面；
- 单页重设计；
- Speaker Notes。

因此 PPT Skill 的真正能力不是“把文字放进幻灯片”，而是：

> **把复杂信息重新组织成适合汇报、表达和说服的故事线与视觉结构。**

---

## 1.6 PDF：核心不是“生成”，而是“已有文件处理”

PDF 与其他三件套的使用模式不同。

它最常见的任务不是从零创建，而是：

### 转换

- Word → PDF；
- Excel → PDF；
- PPT → PDF；
- PDF → Word；
- PDF → Excel；
- PDF → PPT；
- PDF → 图片。

### 页面处理

- 合并；
- 拆分；
- 删除；
- 插入；
- 重排；
- 旋转；
- 裁剪；
- 压缩。

### 理解与提取

- OCR；
- 表格提取；
- 长文档摘要；
- PDF 问答；
- 合同条款提取；
- 发票提取；
- 财报指标抽取；
- 多 PDF 比较。

### 安全与交付

- 填表；
- 电子签名；
- 加密；
- 水印；
- 脱敏；
- 批注；
- 页码；
- 书签。

因此 PDF Skill 的重点是：

> **高保真转换 + 文档理解 + 页面级操作 + OCR/结构重建。**

---

## 1.7 180 个真实场景最终呈现出的五个市场结论

### 结论一：市场需求高度集中，不需要为大量长尾场景分别设计能力

180 个场景表面不同，但核心工作模式高度重复。

例如：

```text
销售月报
财务月报
项目月报
运营月报
```

本质都是：

```text
数据/材料
 ↓
分析
 ↓
结构化
 ↓
总结
 ↓
交付
```

因此 Office Skill 不应围绕“业务名称”堆能力。

---

### 结论二：已有文件处理比单纯从零生成更重要

真正企业工作中大量需求是：

> “帮我把这个改一下。”

而不是：

> “给我新建一个空文件。”

因此：

- Read；
- Understand；
- Edit；
- Preserve；
- Validate；

应该成为第一等能力。

---

### 结论三：跨格式工作流是 AI Office 的核心增量价值

真实任务经常是：

```text
Excel
 ↓
分析
 ↓
PPT
 ↓
PDF
```

或者：

```text
会议记录
 ↓
Word 纪要
 ↓
Excel Action Tracker
```

或者：

```text
合同 PDF
 ↓
字段抽取
 ↓
Excel 合同台账
```

因此单独支持 Word/Excel/PPT/PDF 并不足够。

真正高价值的是：

> **Office Workflow。**

---

### 结论四：Transform 比单纯 Convert 更重要

Convert 是：

```text
Word → PDF
```

重点是保真。

Transform 是：

```text
Word → PPT
```

重点是：

```text
理解
 ↓
提炼
 ↓
重组
 ↓
表达
```

AI Office 的差异化价值主要来自 Transform，而不是传统格式转换。

---

### 结论五：最终应该用业务任务成功率衡量 Office Skill，而不是 API 数量

好的 Office Skill 不应宣传：

> 支持 50 个 Word API、100 个 Excel API。

真正应该衡量：

> **一个真实办公任务能不能从输入材料一路做到可直接交付。**

因此建议使用真实场景 Benchmark 衡量：

- 数据正确性；
- 内容正确性；
- 文件结构；
- 格式保真；
- 视觉质量；
- 指令遵循；
- 跨文件一致性。

---

# 第二章 核心 SOP 抽象：从 180 个真实场景收敛出的通用执行模型

## 2.1 180 个场景最终只需要六类任务模型

从全部场景继续向下抽象，可以将 Office 任务收敛成六类：

| 模型 | 本质 | 典型任务 |
|---|---|---|
| **Generate** | 从无到有 | 报告、方案、预算表、PPT |
| **Edit** | 修改已有文件 | 排版修复、单页重做、公式修复 |
| **Analyze** | 从材料获取结论 | 销售分析、财务分析、PDF 问答 |
| **Transform** | 重构表达形式 | Word→PPT、Excel→汇报 |
| **Convert** | 格式转换 | Word→PDF、PDF→Excel |
| **Workflow** | 多文件连续处理 | Excel→PPT→PDF |

这六种模型可以组合。

例如：

```text
销售 Excel → 管理汇报 PPT → PDF
```

实际对应：

```text
Analyze
+
Transform
+
Generate
+
Convert
```

---

## 2.2 Office 统一主 SOP

所有 Word / Excel / PPT / PDF 任务都可以统一收敛为：

```text
Understand
   ↓
Inspect
   ↓
Classify
   ↓
Plan
   ↓
Execute
   ↓
Validate
   ↓
Deliver
```

即：

> **U-I-C-P-E-V-D**

---

## 2.3 Understand：先理解最终工作目标

Agent 首先要理解的是：

> 用户最终想完成什么工作？

而不是只解析一句表面命令。

例如：

> “帮我看看这个销售 Excel，明天汇报。”

不应该只理解为：

```text
Edit Excel
```

而应该理解为可能的完整目标：

```text
销售数据
 ↓
分析
 ↓
发现问题
 ↓
形成结论
 ↓
生成管理汇报
```

因此需要识别：

- Business Goal；
- Deliverable；
- Audience；
- Input；
- Constraints；
- Style；
- Deadline/范围；
- 是否需要保留原始文件。

---

## 2.4 Inspect：先理解文件，再操作文件

如果存在输入文件，默认必须先读取并构建内部 Document Model。

### Word

理解：

- Heading；
- 段落；
- 表格；
- 图片；
- Section；
- 页眉页脚；
- 目录；
- 样式。

### Excel

理解：

- Sheet；
- 表头；
- 数据类型；
- 公式；
- 图表；
- Pivot；
- 条件格式；
- 数据验证；
- 合并单元格；
- 隐藏结构。

### PPT

理解：

- Slide；
- Layout；
- Master；
- Text；
- Shape；
- Image；
- Chart；
- Theme；
- Page Size。

### PDF

理解：

- Page；
- Text Layer；
- OCR；
- Table；
- Image；
- Form；
- Rotation；
- Encryption。

核心原则：

> **Read Before Write。**

---

## 2.5 Classify：识别当前任务属于哪一种模型

统一分类：

```text
Generate
Edit
Analyze
Transform
Convert
Workflow
```

不要求一个任务只能属于一种。

复杂任务使用组合模型。

---

## 2.6 Plan：执行前先形成结构化计划

真正可靠的 Office Agent 不应该：

```text
收到 Prompt
 ↓
立刻修改文件
```

而应该：

```text
目标
 ↓
结构
 ↓
操作步骤
 ↓
验收标准
 ↓
执行
```

例如 PPT：

```text
业务目标
 ↓
故事线
 ↓
页面大纲
 ↓
每页核心结论
 ↓
选择 Layout
 ↓
生成内容
 ↓
视觉表达
```

Excel：

```text
业务问题
 ↓
理解字段
 ↓
定义指标
 ↓
清洗规则
 ↓
计算逻辑
 ↓
汇总方式
 ↓
可视化
```

---

## 2.7 Execute：底层 Office Engine 只负责原子能力

执行层应该尽可能保持通用。

例如：

```text
read_docx
update_paragraph
apply_style

read_excel
write_formula
create_chart

create_slide
add_text
add_shape

extract_pdf_text
extract_table
render_pdf
```

业务场景不应该直接耦合到底层库。

---

## 2.8 Validate：文件成功生成，不等于任务成功

这是整个 SOP 最关键的一环。

传统自动化最容易把：

```text
save() 成功
```

理解成：

```text
任务成功
```

但 Office 文件可能仍然存在：

- Word 表格截断；
- Excel 公式错误；
- PPT 文字溢出；
- PDF 字体乱码；
- 数据总计错误；
- 图表引用错误；
- 页面顺序错误。

因此必须存在独立 Validate。

统一分为四类：

| Validation | 说明 |
|---|---|
| **Content** | 内容、文字、事实正确 |
| **Data** | 数字、公式、汇总、单位正确 |
| **Structure** | 文件内部结构没有损坏 |
| **Visual** | 最终呈现可以直接交付 |

执行闭环：

```text
Execute
 ↓
Validate
 ↓
Fail?
 ├─ Yes → Repair → Validate
 └─ No  → Deliver
```

---

## 2.9 三条最重要的执行原则

### 原则一：Minimal Change

Edit 场景默认遵循：

> **只修改用户要求的部分。**

例如：

> “统一 Word 字体。”

不能顺便修改正文、图片、目录和表格结构。

---

### 原则二：Evidence First

Analyze 必须遵循：

```text
Data
 ↓
Fact
 ↓
Calculation
 ↓
Insight
 ↓
Recommendation
```

不能：

```text
Data
 ↓
凭感觉猜业务原因
```

---

### 原则三：Transform ≠ Convert

Convert：

```text
Word → PDF
```

目标：

> 保真。

Transform：

```text
Word → PPT
```

目标：

> 理解、提炼、重新组织。

这是 AI Office 与普通转换工具的重要差异。

---

## 2.10 多 Office Workflow 应成为顶层能力

真实办公往往不是单文件任务。

### 数据到汇报

```text
Excel
 ↓
Analyze
 ↓
Insight
 ↓
Chart
 ↓
PPT
 ↓
PDF
```

### 会议到执行

```text
Meeting Transcript
 ↓
Word Meeting Minutes
 ↓
Action Items
 ↓
Excel Tracker
```

### 合同管理

```text
Contract PDF
 ↓
OCR / Extract
 ↓
Structured Fields
 ↓
Excel Ledger
 ↓
Expiry Analysis
```

因此应该存在一个：

> **Office Orchestrator**

用于规划：

- 哪个文件先处理；
- 哪个能力先执行；
- 不同 Office 产物如何传递信息；
- 如何保证跨文件数据一致；
- 如何统一验收。

---

## 2.11 最终推荐的三层架构

```text
┌────────────────────────────────────────┐
│        Business Scenario Layer         │
│                                        │
│ 汇报 / 财务 / 项目 / 销售 / 合同 / HR │
└─────────────────┬──────────────────────┘
                  ↓
┌────────────────────────────────────────┐
│            Office SOP Layer            │
│                                        │
│ Generate / Edit / Analyze              │
│ Transform / Convert / Workflow         │
└─────────────────┬──────────────────────┘
                  ↓
┌────────────────────────────────────────┐
│           Office Engine Layer          │
│                                        │
│ Word / Excel / PowerPoint / PDF        │
└────────────────────────────────────────┘
```

也就是说：

用户看到：

> “帮我做一份销售月报。”

SOP 层看到：

```text
Analyze
+
Generate
+
Transform
```

Engine 层执行：

```text
read_excel
calculate
create_chart
create_slide
render_pptx
```

通过这种方式，才能做到：

> **用少量稳定的通用 SOP，组合覆盖大量真实办公场景。**

---

## 2.12 最终结论

经过对 180 个真实市场 Office 场景的归纳，可以进一步把整个通用 Office Skill 压缩成五个核心动作：

```text
Understand
   ↓
Structure
   ↓
Operate
   ↓
Validate
   ↓
Deliver
```

其中：

- **Understand**：理解用户目标与已有文件；
- **Structure**：把信息组织成合适的文档、数据或演示结构；
- **Operate**：稳定执行 Word / Excel / PPT / PDF 操作；
- **Validate**：保证内容、数据、结构、视觉正确；
- **Deliver**：输出真正可以直接使用的办公交付物。

因此，一个真正成熟的 Office Skill 不应该定义为：

> “支持 Word、Excel、PPT、PDF 的读写。”

而应该定义为：

> **能够理解已有业务材料，在文档、数据、演示和 PDF 之间进行可靠的结构化加工、分析、编辑、转换与交付，并通过统一的质量校验机制保证最终产物可直接使用。**

这就是从 180 个真实市场场景最终收敛出的核心模型，也是后续通用 Office Skill 最适合作为顶层 Harness 的设计方向。
