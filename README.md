# open-office-skill

> 面向 AI Agent / Sandbox 的开源 Office 文档处理 Skill 仓库。当前核心 Skill 版本：**2.1.0**。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.1.0-blue.svg)](VERSION)
[![Skill](https://img.shields.io/badge/Skill-open--office--skill-blue.svg)](skills/open-office-skill/)

## 项目简介

`open-office-skill` 用于将 Office 文档处理能力以 **Agent Skill** 的形式标准化、独立分发和持续维护。当前仓库内置一个同名核心 Skill：`skills/open-office-skill/`，支持 DOCX、PPTX、XLSX、PDF 的创建、检查、编辑/格式化、转换、渲染与质量验证。

项目关注的不是单个 Python 文档库，而是 Agent 真正进入工作场景时的一整条链路：

```text
获取 Skill
   ↓
初始化运行时
   ↓
一键确认环境可用
   ↓
创建 / 编辑 / 检查 Office 文件
   ↓
转换 / 渲染
   ↓
机器质量断言 + 视觉复核
   ↓
交付文件
```

2.1.0 在既有 Office 能力不变的前提下，重点降低 Agent 上手成本：新增 `office-python` / `office-run` 启动器、runtime 动态探查、一键四格式冒烟验证、PDF 自动质量断言，以及 ready 缓存加速重复初始化。

## 核心能力

| 能力域 | 主要能力 | 典型用途 |
| --- | --- | --- |
| DOCX | 创建、结构检查、文本替换、格式规范化 | 报告、方案、说明书、业务文档 |
| PPTX | 创建、结构检查、格式规范化、布局审计 | 汇报、方案演示、自动化出稿 |
| XLSX | 创建、检查、格式化、报表化处理 | 数据分析、测试集、运营报表 |
| PDF | 创建、检查、合并、拆分、水印、页码 | 交付件、归档、组合输出 |
| 格式转换 | Pandoc / LibreOffice Headless 转换 | Office ↔ PDF、Markdown / HTML 等 |
| 运行时探查 | 动态发现 runtime、启动器与 Python 库健康度 | Agent 快速判断调用方式 |
| 一键冒烟 | DOCX / PPTX / XLSX / PDF 四格式创建并读回 | 初始化后确认“装好即可用” |
| 自动质量断言 | PDF 页数、关键词、空白页、最少字符断言 | 无视觉工具时先做机器验收 |
| 渲染复核 | PDF → PNG + render review | 交付前视觉质量检查 |
| 环境初始化 | bundled wheels 离线优先 + PyPI 兜底 + ready 缓存 | 沙箱、容器、内网环境快速准备 |

详细能力矩阵见 [`references/capabilities.md`](references/capabilities.md)。

## 2.1.0 重点优化

### 1. Agent Quick Start

初始化成功后，Skill 会尝试在 `$HOME/.local/bin` 生成：

```bash
office-python
office-run
```

它们会自动处理 Skill Python runtime 的 `PYTHONPATH`，Agent 不需要先阅读源码再猜运行时目录。

### 2. 一键验证“环境是否真的可用”

```bash
office-run scripts/common/smoke.py
```

会在临时目录分别创建并读回 DOCX、PPTX、XLSX、PDF，返回 JSON 结果；exit code `0` 表示四种格式全部通过。

### 3. 动态运行时探查

```bash
office-run scripts/common/runtime_probe.py
```

输出 Skill 根目录、runtime、启动器位置、四类 Python 库 import 健康度和推荐 `PYTHONPATH`，避免硬编码 `/home/...` 等环境路径。

### 4. PDF 自动质量断言

```bash
office-run scripts/quality/check_pdf.py out.pdf \
  --expect-pages 9 \
  --expect-text "合计,结论,建议" \
  --no-blank \
  --min-chars 20
```

机器断言通过后，再进入 PDF → PNG 的视觉检查流程。

### 5. ready 缓存

`auto/init.py` 在首次成功后写入 `.ready.json`，以 requirements 哈希和 CPU 架构作为失效条件。缓存命中时跳过重复逐包校验；需要完整重验时可使用：

```bash
python3 auto/init.py --force-check
```

完整 2.1.0 改动说明见 [`references/releases/2.1.0.md`](references/releases/2.1.0.md)。

## 仓库结构

```text
open-office-skill/
├── README.md
├── VERSION                       # 仓库当前版本：2.1.0
├── CHANGELOG.md
├── LICENSE                       # 仓库级 MIT License
├── .gitignore
├── bin/
│   └── package_skills.py         # 将 skills 下的 Skill 快速打包为 ZIP
├── references/
│   ├── README.md
│   ├── project-background.md
│   ├── capabilities.md
│   ├── architecture-runtime.md
│   ├── packaging-release.md
│   ├── license-compliance.md
│   ├── github-repository.md
│   ├── project-whitepaper.md
│   └── releases/
│       └── 2.1.0.md
└── skills/
    └── open-office-skill/        # 最新 2.1.0 Skill，本体保持原样
        ├── SKILL.md
        ├── VERSION
        ├── auto/
        ├── scripts/
        ├── wheels/
        ├── examples/
        ├── references/
        ├── docs/
        └── test/
```

## 快速开始

### 1. 获取项目

```bash
git clone <your-repository-url>
cd open-office-skill
```

### 2. 进入核心 Skill 并初始化

```bash
cd skills/open-office-skill
python3 auto/init.py
```

初始化器会优先使用 Skill 自带的 bundled wheels；本地 wheel 不完整、架构未知或离线安装失败时，再自动回退 PyPI。

### 3. 启用便捷启动器

```bash
export PATH="$HOME/.local/bin:$PATH"
```

### 4. 一键冒烟验证

```bash
office-run scripts/common/smoke.py
```

### 5. 开始使用

```bash
# 探查运行时
office-run scripts/common/runtime_probe.py

# 示例：生成 DOCX
office-run scripts/docx/create.py examples/docx-spec.json out.docx

# 示例：PDF 自动断言
office-run scripts/quality/check_pdf.py out.pdf --expect-text "结论" --no-blank
```

如果希望绕过 ready 缓存、完整重新校验：

```bash
python3 auto/init.py --force-check
```

> `pandoc`、LibreOffice、Poppler 等属于系统级运行时依赖，应由宿主机/沙箱镜像提供。Python 层依赖由 Skill 自身初始化器管理。详见 [`references/architecture-runtime.md`](references/architecture-runtime.md)。

## 一键打包 Skill

在**仓库根目录**执行：

```bash
python3 bin/package_skills.py
```

脚本扫描 `skills/` 下的一级文件夹，并在当前执行目录生成：

```text
open-office-skill.zip
```

ZIP 保留 Skill 文件夹作为顶层目录，解压后可直接得到完整 Skill。

常用参数：

```bash
# 只打包指定 Skill
python3 bin/package_skills.py open-office-skill

# 指定输出目录
python3 bin/package_skills.py --output-dir ./dist

# 覆盖已有 ZIP
python3 bin/package_skills.py --force
```

更多说明见 [`references/packaging-release.md`](references/packaging-release.md)。

## 开源与许可

仓库自身新增的代码和项目级文档以 **MIT License** 发布，见 [`LICENSE`](LICENSE)。

`skills/open-office-skill/` 内随 Skill 分发的第三方 Python wheels，以及运行时使用的 LibreOffice、Pandoc、Poppler 等组件，继续遵循各自许可证，不因本仓库采用 MIT 而被重新授权。具体见：

- [`skills/open-office-skill/THIRD_PARTY_NOTICES.md`](skills/open-office-skill/THIRD_PARTY_NOTICES.md)
- [`skills/open-office-skill/ORIGIN.md`](skills/open-office-skill/ORIGIN.md)
- [`references/license-compliance.md`](references/license-compliance.md)

## 设计原则

- **Skill 本体独立**：仓库负责组织、说明和发布，不侵入最新 Skill 实现。
- **装好即可验证**：初始化后通过 `smoke.py` 快速确认四格式工作链路。
- **路径动态探查**：避免 Agent 依赖固定 HOME 或固定 sandbox 路径。
- **离线优先**：能使用 bundled wheels 时不依赖外网，缺失再联网兜底。
- **重复运行更快**：ready 缓存减少重复初始化检查成本。
- **质量可机器判断**：先 `check_pdf.py` 自动断言，再进入渲染视觉复核。
- **多架构友好**：当前核心 Skill 覆盖 Linux `amd64` / `arm64`。
- **合规优先**：仓库代码 MIT，第三方依赖许可证边界独立保留。

## 文档导航

| 文档 | 内容 |
| --- | --- |
| [`project-background.md`](references/project-background.md) | 项目背景、定位、目标与典型 Agent 场景 |
| [`capabilities.md`](references/capabilities.md) | DOCX / PPTX / XLSX / PDF / 验证 / 质量能力矩阵 |
| [`architecture-runtime.md`](references/architecture-runtime.md) | 初始化器、启动器、runtime probe、ready 缓存和多架构策略 |
| [`packaging-release.md`](references/packaging-release.md) | Skill 打包、校验与 GitHub Release 建议 |
| [`license-compliance.md`](references/license-compliance.md) | MIT 与第三方依赖合规边界 |
| [`project-whitepaper.md`](references/project-whitepaper.md) | 当前 2.1.0 项目能力白皮书 |
| [`releases/2.1.0.md`](references/releases/2.1.0.md) | 2.1.0 原始优化改动说明 |
| [`github-repository.md`](references/github-repository.md) | GitHub Description 与 Topics 建议 |

## Roadmap

- 增加更多可独立分发的 Office / Document Skills；
- 增加更多 Python 版本和 Linux 架构 wheel 组合；
- 增加 GitHub Actions 自动测试、ZIP 打包和 Release Artifact；
- 扩展文档模板、渲染审计规则与回归测试集；
- 增加 SBOM 与自动化 License Scan 流程。

## License

MIT © 2026 AgentHub Contributors
