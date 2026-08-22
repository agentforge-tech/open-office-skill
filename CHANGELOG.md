# Changelog

本文件记录 `open-office-skill` GitHub 仓库级版本变化。Skill 自身的详细实现改动以 `references/releases/` 中对应版本说明为准。

## 2.1.0 - 2026-08-22

本次仓库升级以用户提供的 `open-office-skill 2.1.0` Skill 包为唯一 Skill 本体，仓库层不修改其内部实现。

核心变化：

- 新增 `office-python` / `office-run` 便捷启动器，降低 Agent 对 `PYTHONPATH` 的感知成本；
- 新增 `scripts/common/runtime_probe.py`，动态探查 runtime 与推荐调用方式；
- 新增 `scripts/common/smoke.py`，一键验证 DOCX / PPTX / XLSX / PDF 四格式读写链路；
- 新增 `scripts/quality/check_pdf.py`，支持页数、关键词、空白页、最少字符等 PDF 自动质量断言；
- `auto/init.py` 新增 ready 缓存与 `--force-check`，缓存命中时显著降低重复初始化校验成本；
- `SKILL.md` 增加 Agent Quick Start、运行时探查、最短使用路径和自动质量断言说明；
- 仓库 README 与 `references/` 同步升级到 2.1.0。

详见：[references/releases/2.1.0.md](references/releases/2.1.0.md)。

## 2.0.0 - 2026-08-22

- 建立 `open-office-skill` 开源仓库结构；
- 引入 `skills/open-office-skill/` 独立 Skill 发布单元；
- 提供 `bin/package_skills.py` 一键 ZIP 打包；
- 建立项目背景、能力矩阵、运行时架构、打包发布和 License 合规文档；
- Skill 采用 bundled wheels 离线优先 + PyPI 联网兜底的初始化策略。
