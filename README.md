# open-office-skill

> 面向 AI Agent / Sandbox 的开源 Office 精细操作 Skill。当前版本：**0.1.1**。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.1.1-blue.svg)](VERSION)
[![Skill](https://img.shields.io/badge/Skill-open--office--skill-blue.svg)](skills/open-office-skill/)

## 一、项目背景

随着 AI Agent、Coding Agent 与企业级 Sandbox 场景逐步落地，Agent 已经不再只处理纯文本，而需要像真实办公人员一样完成 Word、Excel、PowerPoint、PDF 的读取、创建、修改、排版、转换与交付验收。

传统做法往往有两个极端：

- 只有“生成一个文档”的粗粒度脚本，无法对现有文件做局部精细修改；
- 把办公场景固化成固定模板或固定 workflow，虽然快，但一旦数据、受众和交付要求变化就失去灵活性。

`open-office-skill` 的目标不是做一个 Office 模板生成器，而是为 Agent 提供：

> **精细 Office 原子操作能力 + 真实办公场景 SOP + 可验证的质量闭环。**

Agent 应该能够先理解用户目标和现有文件，再根据 SOP 选择最合适的操作，像人一样逐步完成任务，而不是把所有输入强行套入某个固定模板。

## 二、项目介绍

`open-office-skill` 是一个采用 MIT License 的开源 Agent Skill，覆盖 DOCX、PPTX、XLSX、PDF 和跨格式转换。项目强调三层能力：

```text
open-office-skill
│
├── Atomic Capabilities
│   ├── DOCX 精细编辑
│   ├── XLSX 精细编辑
│   ├── PPTX 精细编辑
│   └── PDF / 转换原子工具
│
├── Quality & Inspection
│   ├── inspect
│   ├── audit
│   ├── check_pdf
│   └── render review
│
└── Scenario SOPs
    ├── Excel 分析 → 报告
    ├── Excel 清洗与报表整理
    ├── Word 审阅与润色
    ├── PPT 重构与美化
    └── Office 转换与交付
```

SOP 固定的是“**观察 → 判断 → 操作 → 验证**”的真实工作步骤，不固定业务指标、章节数、配色、图表或模板。

## 0.1.1 核心升级

### 1. 新增精细可组合编辑能力

| 格式 | 精细编辑入口 | 典型能力 |
| --- | --- | --- |
| DOCX | `scripts/docx/edit.py` | 段落增删改、段落格式、Run 字体、表格单元格、合并、页边距、插图 |
| XLSX | `scripts/xlsx/edit.py` | 单元格/公式、范围写入、行列增删、合并、样式、宽高、冻结、筛选、图表、Sheet 管理 |
| PPTX | `scripts/pptx/edit.py` | 文本、字体、形状位置与尺寸、文本框、图片、删除形状、增页 |
| PDF | 独立原子脚本 | inspect、merge、split、stamp、create |

这些入口使用 JSON operation list 表达“要修改什么”，适合 Agent 根据任务动态组合，而不是绑定固定模板。

### 2. 新增真实办公场景 SOP

位于 [`skills/open-office-skill/references/sop/`](skills/open-office-skill/references/sop/README.md)：

- Excel 数据分析并形成报告
- Excel 清洗、校验与报表整理
- Word 文档审阅、润色与精细修改
- PPT 汇报材料重构与美化
- Office 格式转换与交付验收

### 3. 保留并强化质量闭环

```text
inspect
  ↓
判断修改策略
  ↓
原子精细操作
  ↓
结构复核
  ↓
PDF 机器断言
  ↓
PNG 视觉检查
  ↓
局部返修
```

### 4. 独立 docs 版本留痕

从 0.1.1 起，项目使用 [`docs/versions/`](docs/versions/) 保存每个版本的背景、改动、能力效果、验收和后续方向：

- [`0.1.0.md`](docs/versions/0.1.0.md)：此前能力基线
- [`0.1.1.md`](docs/versions/0.1.1.md)：精细原子能力 + 场景 SOP

后续每个版本都新增独立文档，不覆盖历史记录。

## 核心能力矩阵

| 能力域 | 能力 |
| --- | --- |
| DOCX | create / inspect / edit / format / replace |
| PPTX | create / inspect / edit / format / audit |
| XLSX | create / inspect / edit / format |
| PDF | create / inspect / merge / split / stamp |
| 转换 | Pandoc / LibreOffice Headless |
| 渲染 | PDF → PNG |
| 质量 | check_pdf / render review |
| 环境 | offline-first init / runtime probe / smoke / ready cache |
| 方法 | 真实办公场景 SOP |

更详细说明见 [`references/capabilities.md`](references/capabilities.md)。

## 仓库结构

```text
open-office-skill/
├── README.md
├── VERSION                       # 0.1.1
├── CHANGELOG.md
├── LICENSE
├── bin/
│   └── package_skills.py
├── docs/
│   ├── README.md
│   ├── design/
│   │   └── atomic-capability-and-sop.md
│   └── versions/
│       ├── 0.1.0.md
│       └── 0.1.1.md
├── references/                   # 项目级长期参考资料
└── skills/
    └── open-office-skill/
        ├── SKILL.md
        ├── VERSION               # 0.1.1
        ├── auto/
        ├── scripts/
        │   ├── docx/
        │   ├── xlsx/
        │   ├── pptx/
        │   ├── pdf/
        │   ├── convert/
        │   ├── quality/
        │   └── common/
        ├── references/
        │   └── sop/
        ├── wheels/
        ├── examples/
        └── test/
```

## 快速开始

```bash
cd skills/open-office-skill
python3 auto/init.py
export PATH="$HOME/.local/bin:$PATH"
office-run scripts/common/smoke.py
```

### 精细修改示例

先准备操作文件：

```json
[
  {"op": "set_cell", "sheet": "Sheet1", "cell": "B2", "value": 100},
  {"op": "set_formula", "sheet": "Sheet1", "cell": "B3", "formula": "SUM(B2:B2)"},
  {"op": "set_column_width", "sheet": "Sheet1", "column": "B", "width": 18}
]
```

然后执行：

```bash
office-run scripts/xlsx/edit.py input.xlsx operations.json output.xlsx
```

DOCX / PPTX 同理：

```bash
office-run scripts/docx/edit.py input.docx operations.json output.docx
office-run scripts/pptx/edit.py input.pptx operations.json output.pptx
```

> 具体操作应由 Agent 根据用户目标和 SOP 动态组合，不建议把 operation list 固化成业务模板。

## 一键打包 Skill

在项目根目录执行：

```bash
python3 bin/package_skills.py --force
```

会将 `skills/` 下的一级 Skill 分别打包到当前目录。

## 版本管理

项目从当前开源基线采用 `0.1.x` 版本线：

- **0.1.0**：此前已有 Office 创建、检查、格式化、转换、运行时与质量能力基线。
- **0.1.1**：新增精细原子编辑能力和真实办公场景 SOP，并建立 `docs/versions/` 版本效果留痕机制。

详见 [`CHANGELOG.md`](CHANGELOG.md) 与 [`docs/versions/`](docs/versions/)。

## 开源协议

项目自身代码和文档使用 **MIT License**。Skill 分发的第三方 Python wheels 仍遵循各自上游许可证，详见 [`skills/open-office-skill/THIRD_PARTY_NOTICES.md`](skills/open-office-skill/THIRD_PARTY_NOTICES.md)。

## Project Description

> Fine-grained Office automation Skill for AI Agents, combining composable DOCX/PPTX/XLSX/PDF operations, real-world office SOPs, and verifiable quality workflows.
