# open-office-skill

> 面向 AI Agent / Sandbox 的开源 Office 精细操作 Skill。当前版本：**0.1.3**。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.1.3-blue.svg)](VERSION)
[![Skill](https://img.shields.io/badge/Skill-open--office--skill-blue.svg)](skills/open-office-skill/)

## 一、项目背景

随着 AI Agent、Coding Agent 与企业级 Sandbox 场景逐步落地，Agent 已经不再只处理纯文本，而需要像真实办公人员一样完成 Word、Excel、PowerPoint、PDF 的读取、创建、修改、分析、排版、转换与交付验收。

传统方案通常有两个极端：

- 只有“生成一个文档”的粗粒度脚本，无法对现有文件做局部精细修改；
- 把办公场景固化成固定模板或固定 Workflow，短期看起来高效，但数据、受众、材料和交付要求变化后就失去灵活性。

`open-office-skill` 因此不定位为 Office 模板生成器，而是希望让 Agent 真正获得**完整、可组合、可判断、可验证**的办公能力。

## 二、核心设计理念

> **完整精细的 Office 原子能力 + 少量覆盖真实办公工作的场景 SOP + 可验证的质量闭环。**

### 1. 原子能力要足够细，而且不能因为 SOP 收敛而缺失

Agent 应能精确操作段落、Run、表格、单元格、公式、行列、Sheet、Shape、图片、位置、尺寸、图表、PDF 页面等具体对象，并根据任务动态组合，而不是每次现场写大段 `python-docx / openpyxl / python-pptx`。

**SOP 是能力的路由和工作经验，不是能力的替代。** 即使少量 SOP 已经覆盖大多数真实场景，底层 DOCX / XLSX / PPTX / PDF 原子能力仍应持续保持完整并按真实案例补齐。

### 2. SOP 来自真实案例，但沉淀的是“工作方法”

核心 SOP 应优先从真实任务中复盘得到：

```text
真实案例执行
  ↓
还原最有效的工作步骤与失败点
  ↓
去掉业务指标 / 行业 / 固定章节 / 固定配色等案例特征
  ↓
沉淀为可泛化的最优场景 SOP
```

SOP 固定的是：

```text
观察 → 判断 → 操作 → 验证 → 局部返修
```

SOP **不固定**业务指标、章节数、PPT 页数、配色、图表、组件或企业模板。具体内容结构和视觉设计仍由 Agent 根据用户目标、输入材料、受众和交付要求动态决定。

### 3. 少量核心 SOP 应覆盖大多数真实办公工作

真实办公需求名称很多，但底层工作方法高度重复。项目不追求几十个 SOP，而是优先通过：

```text
1 个主 SOP + 0~2 个辅助 SOP + 完整原子能力
```

覆盖复合任务。

例如“分析 Excel → Word 报告 → PPT 汇报”并不是一个需要写死的新 Workflow，而是：

```text
数据分析与报告
  + 从材料创作文档
  + 从材料制作演示
  + 质量检查与局部返修
```

### 4. 优先局部修改，不默认整份重建

发现某个段落、表格、单元格、Shape 或页面有问题时，应优先定位并精确修改问题位置；只有结构本身不适合继续维护时才重建。

### 5. 真实渲染是质量闭环的一部分

结构合法不等于最终视觉正确。正式交付和布局敏感任务应进入：

```text
结构检查 → 数据/文本断言 → PDF/真实渲染审计 → 必要时视觉复核 → 局部返修
```

### 6. Skill 演进必须来源于真实任务

Skill 制作者可以人为触发反馈复盘 SOP，从当前 Agent 上下文中提取值得沉淀的改进点。复盘首先判断是：Atomic Capability、Scenario SOP、Quality、Runtime/Harness 还是 Documentation，并以 README 核心理念重新审查，而不是“遇到问题就加模板/脚本”。

## 三、真实办公场景覆盖

README 首先按**用户真实要完成的工作**描述覆盖范围，而不是只列文件格式。

| 真实办公场景 | 核心 SOP | 典型能力组合 |
|---|---|---|
| 分析 Excel / 经营分析 / 数据质量分析 / 统计洞察 | 数据分析与报告 | inspect + analyze + 自定义统计 + XLSX/DOCX/PPTX 输出 |
| Excel 清洗、去重、字段规范、公式修复、报表整理 | 表格清洗与整理 | inspect + analyze + xlsx/edit + format + verify |
| 根据 Excel/PDF/笔记/资料写 Word 报告、方案、总结 | 从材料创作文档 | 多源理解 + docx/create + docx/edit + quality |
| 修改已有 Word、润色、排版、调整表格/图片/分页 | 文档审阅与润色 | docx/inspect + edit + format/replace + render verify |
| 根据分析/Word/PDF/笔记制作汇报 PPT | 从材料制作演示 | 内容提炼 + pptx primitives + edit + audit + render |
| 优化已有 PPT、重构叙事、修改某页、统一视觉 | 演示重构与美化 | pptx/inspect + edit + audit + local repair |
| 多份 Excel/Word/PDF/PPT/图片整合成一份报告或汇报 | 多源材料整合 | 多格式 inspect + 语义对齐 + 文档/演示创作 SOP |
| Word/PPT/Excel 转 PDF、PDF 合并拆分、水印、页码 | 格式转换与交付 | LibreOffice/Pandoc + PDF tools + collision-safe output |
| 检查现有 Office 文件是否可正式交付并精确返修 | 质量检查与局部返修 | inspect + audit + check_pdf + render_audit + edit |

这些场景由少量核心 SOP 覆盖；复杂任务通过 SOP 组合，而不是不断增加固定模板。

## 四、项目能力架构

```text
真实 Office 任务
      ↓
Scenario SOP Router
├── 选择 1 个主 SOP
└── 按需组合 0~2 个辅助 SOP
      ↓
Atomic Capabilities
├── DOCX create / inspect / edit / format / replace
├── XLSX create / inspect / analyze / edit / format
├── PPTX primitive create / inspect / edit / format / audit
├── PDF create / inspect / merge / split / stamp
└── Convert / render / layout helpers
      ↓
Quality & Inspection
├── machine assertions
├── structural audit
├── render boundary audit
└── local repair loop
```

## 五、0.1.3 核心升级

0.1.3 不删除任何既有能力，重点优化**真实场景覆盖与 SOP 路由层**。

### 1. 核心 SOP 从“按文件/案例罗列”升级为“按真实工作方法路由”

新增明确规则：

```text
真实任务 → 1 个主 SOP → 0~2 个辅助 SOP → 原子能力组合 → 质量闭环
```

不因为行业、报告名称、文件组合不同就新增 SOP。

### 2. 新增真实场景 SOP

补齐此前缺少的三个通用工作方法：

- **从材料创作文档**：资料/数据/笔记 → Word 报告、方案、总结；
- **多源材料整合**：多个 Excel/DOCX/PDF/PPTX/图片 → 统一语义结构 → 目标交付物；
- **Office 质量检查与局部返修**：作为所有正式交付任务可复用的辅助 SOP。

### 3. 优化既有 SOP

数据分析、Excel 清洗、Word 修改、PPT 制作/重构、格式转换 SOP 都补充了：

- 适用真实场景；
- 动态判断原则；
- 与其他 SOP 的组合方式；
- 原子能力与质量闭环的边界。

### 4. `SKILL.md` 增加场景路由规则

Agent 不再仅按文件格式选择脚本，而是先判断当前真实工作方法，再加载最少必要 SOP。底层能力列表保持完整，没有因为 SOP 收敛而删除。

## 六、核心能力矩阵

| 能力域 | 当前主要能力 |
|---|---|
| DOCX | create / inspect / **fine-grained edit** / format / replace |
| XLSX | create / inspect / **generic analyze** / **fine-grained edit** / format |
| PPTX | **primitive create** / inspect / **fine-grained edit** / format / structural audit |
| PDF | create / inspect / merge / split / stamp |
| 转换 | Pandoc / LibreOffice Headless / collision-safe output |
| 渲染 | PDF → PNG |
| 质量 | check_pdf / render_audit / verify / render review / local repair SOP |
| 环境 | offline-first init / runtime probe / smoke / ready cache |
| 方法 | 核心真实场景 SOP + SOP 组合路由 + 人为触发 Skill Feedback Meta SOP |

详细说明见 [`references/capabilities.md`](references/capabilities.md)。

## 七、核心 SOP

位于 [`skills/open-office-skill/references/sop/`](skills/open-office-skill/references/sop/README.md)：

### 主 SOP

1. 数据分析与报告；
2. 表格清洗、校验与报表整理；
3. 从材料创作文档；
4. 文档审阅、润色与精细修改；
5. 从材料或分析结果制作演示材料；
6. 演示材料重构与美化；
7. 多源材料整合；
8. Office 格式转换与交付。

### 通用辅助 SOP

- Office 质量检查与局部返修；
- Skill 真实任务反馈与改进抽取（**仅 Skill 制作者显式触发**）。

新增 SOP 的判断标准只有一个：**是否出现了一种无法被现有 SOP 组合合理覆盖的新工作方法。** 行业不同、指标不同、文件顺序不同，不构成新增 SOP 的理由。

## 八、快速开始

```bash
cd skills/open-office-skill
python3 auto/init.py
export PATH="$HOME/.local/bin:$PATH"
office-run scripts/common/smoke.py
```

### Excel 通用画像

```bash
office-run scripts/xlsx/analyze.py input.xlsx --output analysis.json
```

### 精细修改

```bash
office-run scripts/xlsx/edit.py input.xlsx operations.json output.xlsx
office-run scripts/docx/edit.py input.docx operations.json output.docx
office-run scripts/pptx/edit.py input.pptx operations.json output.pptx
```

### PPTX 结构 + 真实渲染验证

```bash
office-run scripts/pptx/audit.py output.pptx --safe-margin-ratio 0.02
office-run scripts/quality/verify.py output.pptx --no-blank --max-bottom 0.96
```

## 九、仓库结构

```text
open-office-skill/
├── README.md
├── VERSION                       # 0.1.3
├── CHANGELOG.md
├── LICENSE
├── bin/
│   ├── package_skills.py
│   └── start_iteration.py
├── docs/                         # 仓库治理 / 版本演进；绝不作为迭代记录打进 Skill
│   ├── design/
│   ├── versions/
│   └── iterations/
│       ├── 0.1.2/
│       └── 0.1.3/
│           ├── retrospective.md
│           └── 0.1.3.md
├── references/                   # 项目级长期说明
└── skills/
    └── open-office-skill/
        ├── SKILL.md
        ├── VERSION               # 0.1.3
        ├── auto/
        ├── scripts/
        ├── references/sop/       # Agent 运行时真实办公 SOP
        ├── wheels/
        ├── examples/
        └── test/
```

> **版本复盘、迭代方案始终只放项目根 `docs/`；`skills/` 只包含 Agent 真正运行所需的能力、SOP 和资源。**

## 十、一键打包 Skill

项目根目录执行：

```bash
python3 bin/package_skills.py --force
```

会将 `skills/` 下每个一级 Skill 分别打成 ZIP。仓库级 `docs/`、项目 `references/`、CHANGELOG 等不会被打入 Skill ZIP。

## 十一、License

项目使用 MIT License。Skill 内随包分发的第三方 Python wheel 保留各自上游许可证，详见 `THIRD_PARTY_NOTICES.md`。
