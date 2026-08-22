# open-office-skill

> 面向 Agent / Sandbox 场景的开源 Office 文档处理 Skill 仓库，提供 DOCX、PPTX、XLSX、PDF 的创建、检查、编辑、格式化、转换与渲染质量检查能力。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Skill](https://img.shields.io/badge/Skill-open--office--skill-blue.svg)](skills/open-office-skill/)

## 项目简介

`open-office-skill` 是一个用于维护 Office 文档处理 Skills 的开源仓库。当前仓库内置一个同名核心 Skill：`skills/open-office-skill/`。

项目希望解决一个很实际的问题：Agent 在沙箱、容器或自动化工作流中处理 Word、PowerPoint、Excel、PDF 时，通常需要同时面对 Python 文档库、LibreOffice、Pandoc、Poppler、字体环境、文件转换以及多架构依赖等问题。`open-office-skill` 将这些能力封装成可复用 Skill，并提供初始化、脚本化处理和质量检查流程，使上层 Agent 可以更稳定地完成 Office 文档任务。

当前核心 Skill 采用 **offline-first + online fallback** 的 Python 依赖初始化策略，并已经包含 `amd64` / `arm64` 对应的 Python 3.11 manylinux wheels。更完整的设计背景、运行时模型和限制见 [`references/`](references/README.md)。

## 核心能力

| 场景 | 主要能力 | 典型用途 |
| --- | --- | --- |
| DOCX | 创建、结构检查、文本替换、格式规范化 | 报告、方案、说明书、业务文档 |
| PPTX | 创建、结构检查、格式规范化、布局审计 | 汇报、方案演示、自动化出稿 |
| XLSX | 创建、检查、格式化、报表化处理 | 数据分析、测试集、运营报表 |
| PDF | 创建、检查、合并、拆分、水印、页码 | 交付件、归档、合并输出 |
| 格式转换 | Pandoc / LibreOffice Headless 转换 | Office ↔ PDF、Markdown / HTML 等 |
| 质量检查 | PDF 渲染、页面转 PNG、人工/Agent 复核闭环 | 版式检查、交付前验收 |
| 环境初始化 | 本地 wheels 优先，缺失时 PyPI 兜底 | 沙箱、容器、内网环境快速准备 |

详细能力矩阵见 [`references/capabilities.md`](references/capabilities.md)。

## 仓库结构

```text
open-office-skill/
├── README.md
├── LICENSE
├── .gitignore
├── bin/
│   └── package_skills.py       # 将 skills 下的 Skill 文件夹快速打成 ZIP
├── references/                 # 项目级背景、架构、能力、发布与合规文档
│   ├── README.md
│   ├── project-background.md
│   ├── capabilities.md
│   ├── architecture-runtime.md
│   ├── packaging-release.md
│   ├── license-compliance.md
│   └── project-whitepaper.md
└── skills/
    └── open-office-skill/      # 核心 Skill，保持原始内容不改动
        ├── SKILL.md
        ├── auto/
        ├── scripts/
        ├── wheels/
        ├── examples/
        ├── references/
        └── ...
```

## 快速开始

### 1. 获取项目

```bash
git clone <your-repository-url>
cd open-office-skill
```

### 2. 使用核心 Skill

```bash
cd skills/open-office-skill
python3 auto/init.py
```

初始化器会检测目标架构并优先使用 Skill 自带 wheels；本地 wheel 不完整、架构未知或离线安装失败时，再回退到 PyPI。

如果只想检查当前环境而不安装：

```bash
python3 auto/init.py --check-only
```

> `pandoc`、LibreOffice、Poppler 等属于系统级运行时依赖，应由宿主机/沙箱镜像提供；Python 依赖由 Skill 自身初始化器管理。详见 [`references/architecture-runtime.md`](references/architecture-runtime.md)。

## 一键打包 Skill

在仓库根目录执行：

```bash
python3 bin/package_skills.py
```

脚本会扫描 `skills/` 下的每个一级文件夹，并分别生成：

```text
./open-office-skill.zip
```

ZIP 内保持 Skill 文件夹作为顶层目录，因此解压后可以直接得到完整 Skill。

常用参数：

```bash
# 只打包指定 Skill
python3 bin/package_skills.py open-office-skill

# 指定输出目录
python3 bin/package_skills.py --output-dir ./dist

# 覆盖已经存在的 ZIP
python3 bin/package_skills.py --force
```

更多说明见 [`references/packaging-release.md`](references/packaging-release.md)。

## 开源与许可

仓库自身代码和项目级文档以 **MIT License** 发布，见 [`LICENSE`](LICENSE)。

`skills/open-office-skill/` 内随包分发的第三方 Python wheels，以及运行时使用的 LibreOffice、Pandoc、Poppler 等独立组件，仍遵循各自许可证；MIT License 不会对这些第三方组件进行重新授权。具体说明见：

- [`skills/open-office-skill/THIRD_PARTY_NOTICES.md`](skills/open-office-skill/THIRD_PARTY_NOTICES.md)
- [`skills/open-office-skill/ORIGIN.md`](skills/open-office-skill/ORIGIN.md)
- [`references/license-compliance.md`](references/license-compliance.md)

## 设计原则

- **Skill 内容独立**：仓库只负责组织、文档和发布，不侵入 Skill 实现。
- **可直接分发**：每个 `skills/<name>/` 都可以独立 ZIP 打包与发布。
- **环境自适应**：能离线就离线，缺失依赖再联网兜底。
- **多架构友好**：当前核心 Skill 覆盖 Linux `amd64` / `arm64`。
- **合规优先**：项目源码 MIT，第三方依赖保留其原始许可证关系与声明。
- **Agent 友好**：以脚本化、确定性、可检查、可复用为主要设计目标。

## 文档导航

| 文档 | 内容 |
| --- | --- |
| [`project-background.md`](references/project-background.md) | 项目背景、目标、定位与适用场景 |
| [`capabilities.md`](references/capabilities.md) | DOCX / PPTX / XLSX / PDF / 转换能力矩阵 |
| [`architecture-runtime.md`](references/architecture-runtime.md) | Skill 架构、初始化器、系统依赖、多架构策略 |
| [`packaging-release.md`](references/packaging-release.md) | Skill 打包、发布与 GitHub 仓库维护方式 |
| [`license-compliance.md`](references/license-compliance.md) | MIT 与第三方依赖合规边界 |
| [`project-whitepaper.md`](references/project-whitepaper.md) | 当前版本完整背景与能力白皮书 |
| [`github-repository.md`](references/github-repository.md) | GitHub Description 与 Topics 建议 |

## Roadmap

后续可以在不改变仓库组织方式的前提下逐步扩展：

- 增加更多可独立分发的 Office / Document Skills；
- 增加更多 Python / Linux 架构 wheel 组合；
- 补充 GitHub Actions 自动测试与 Release ZIP；
- 增加更多文档模板、渲染审计规则与回归测试集；
- 增加 SBOM 与自动化 License Scan 流程。

## License

MIT © 2026 AgentHub Contributors
