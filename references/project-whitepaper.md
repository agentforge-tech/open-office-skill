# open-office-skill · 项目能力白皮书

> 当前版本：2.1.0  
> 协议：MIT（仓库自身代码与文档）  
> 更新日期：2026-08-22

## 1. 项目概述

`open-office-skill` 是一个面向 AI Agent / Sandbox 的 Office 文档处理 Skill 开源仓库。核心目标不是简单封装几个 Python 库，而是提供一套可独立分发、可初始化、可验证、可检查、可渲染的 Office 工作能力。

当前核心 Skill 支持：

- DOCX：创建、检查、替换、格式化；
- PPTX：创建、检查、格式化、布局审计；
- XLSX：创建、检查、报表化格式处理；
- PDF：创建、检查、合并、拆分、水印、页码；
- 转换：Pandoc / LibreOffice Headless；
- 渲染：PDF → PNG；
- 环境：bundled wheels 离线优先、PyPI fallback、多架构；
- 2.1.0 新增：便捷启动器、runtime probe、四格式 smoke、PDF 自动质量断言、ready cache。

## 2. 架构分层

```text
GitHub Repository
├── README / CHANGELOG / LICENSE
├── bin/
│   └── package_skills.py
├── references/
│   └── 项目级设计、架构、版本、合规文档
└── skills/
    └── open-office-skill/
        └── 可独立分发的 Skill 本体
```

仓库层用于维护和发布；Skill 层用于真实执行。两者保持边界清晰。

## 3. 运行时策略

### 3.1 Python 依赖

Skill 采用：

```text
架构检测
  ↓
检查已满足依赖
  ↓
bundled wheels 离线优先
  ↓
缺失/未知架构/失败时 PyPI fallback
```

当前主要覆盖 Linux + Python 3.11：

- `wheels/any/`：纯 Python wheel；
- `wheels/amd64/`：x86_64 平台 wheel；
- `wheels/arm64/`：aarch64 平台 wheel。

### 3.2 系统依赖

Pandoc、LibreOffice、Poppler、字体等由宿主环境或沙箱镜像提供。Skill 不要求 sudo，也不应在运行期间擅自改系统层。

## 4. 2.1.0：从“能力可用”到“Agent 快速开工”

2.1.0 不改变原有 Office 接口，而是补齐 Agent 的“第一公里”。

### 4.1 便捷启动器

`init.py` 尝试生成：

```text
$HOME/.local/bin/office-python
$HOME/.local/bin/office-run
```

解决依赖安装在用户级 runtime 后，系统 `python3` 无法自然 import 的上手问题。

### 4.2 Runtime Probe

`scripts/common/runtime_probe.py` 动态输出 Skill 根目录、runtime、launchers、Python 库健康度与推荐 `PYTHONPATH`，避免固定路径依赖。

### 4.3 Smoke

`scripts/common/smoke.py` 在临时目录创建并读回 DOCX / PPTX / XLSX / PDF：

```bash
office-run scripts/common/smoke.py
```

一条命令即可确认 Python Office 工作链路是否就绪。

### 4.4 PDF 自动质量断言

`scripts/quality/check_pdf.py` 将交付检查从“只能看图片”扩展为“机器先判定”：

- 精确页数；
- 最大页数；
- 关键词；
- 空白页；
- 每页最少字符。

推荐质量流程：

```text
生成/编辑
  ↓
结构检查
  ↓
转 PDF
  ↓
check_pdf 自动断言
  ↓
PDF → PNG
  ↓
视觉复核
```

### 4.5 Ready Cache

成功初始化后使用 requirements 哈希 + 架构等信息建立 `.ready.json`。缓存命中时跳过重复逐包校验；`--force-check` 可强制完整重验。

根据 2.1.0 随附验收数据，缓存命中的二次初始化约 `0.22s`，旧版约 `4.1s`。

## 5. Agent 推荐最短路径

```bash
cd skills/open-office-skill
python3 auto/init.py
export PATH="$HOME/.local/bin:$PATH"
office-run scripts/common/smoke.py
```

确认通过后，根据任务选择 DOCX / PPTX / XLSX / PDF 脚本。

如果不确定 runtime：

```bash
office-run scripts/common/runtime_probe.py
```

## 6. 测试与验收

2.1.0 随附变更说明记录的验收结果包括：

- `test/test_init_adaptive.py`：22 项 OK；
- `test/test_check_pdf.py`：9 项 OK；
- `smoke.py`：四格式全过；
- `runtime_probe.py`：动态发现 runtime；
- DOCX → PDF → check_pdf：中文关键词断言通过；
- 既有 DOCX 等脚本回归无破坏；
- CLI `--help` 冒烟通过。

仓库集成时还应额外执行：

1. 最新 Skill 与用户提供 ZIP 的逐文件 SHA-256 对比；
2. `bin/package_skills.py` 实际打包；
3. ZIP 完整性检查；
4. ZIP 顶层目录检查。

## 7. 开源与合规

- 仓库自身新增代码和项目级文档采用 MIT；
- Skill 自身 LICENSE / ORIGIN / THIRD_PARTY_NOTICES 保持独立；
- bundled Python wheels 保留各自第三方许可证；
- LibreOffice / Pandoc / Poppler 等系统级组件保持各自许可关系。

仓库 MIT 不意味着对第三方组件重新授权。

## 8. 版本资料

- 2.1.0 原始优化说明：[`releases/2.1.0.md`](releases/2.1.0.md)
- 版本变化：[`../CHANGELOG.md`](../CHANGELOG.md)
- GitHub 信息建议：[`github-repository.md`](github-repository.md)
