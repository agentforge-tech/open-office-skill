# docs

`docs/` 只维护 **open-office-skill 仓库级的设计、版本迭代、真实执行复盘与优化决策**。

> **边界规则：迭代记录绝不放进 `skills/`。** `skills/open-office-skill/` 只保留 Agent 运行时真正需要的 Skill 能力、脚本、运行资源和场景 SOP。

## 目录约定

```text
docs/
├── README.md
├── research/               # 市场/方法研究原始资料（仓库级）
├── design/                 # 长期有效的核心设计原则
├── versions/               # 0.1.0 / 0.1.1 历史版本说明（旧规则保留）
└── iterations/             # 从 0.1.2 起的标准迭代目录
    ├── README.md
    ├── 0.1.2/
    │   ├── retrospective.md
    │   └── 0.1.2.md
    ├── 0.1.3/
    │   ├── retrospective.md
    │   └── 0.1.3.md
    ├── 0.1.4/
    ├── 0.1.5/
    └── 0.1.6/
        ├── retrospective.md
        └── 0.1.6.md
```

## 从 0.1.2 起的迭代规则

每一次版本改进必须新增一个独立目录：

```text
docs/iterations/<next-version>/
├── retrospective.md       # 真实任务执行复盘：发生了什么、证据是什么、人工反馈是什么
└── <next-version>.md       # 基于复盘形成的优化判断、质疑、实现、验收与效果
```

两份文件职责严格分离：

- `retrospective.md` 记录**事实与证据**，尽量保留真实上下文，不替实现找理由；
- `<version>.md` 记录**工程判断**，允许对复盘建议提出质疑、拒绝或降级，并说明为什么。

版本递增遵循本项目约定：`0.1.1 → 0.1.2`，`0.1.9 → 0.2.0`。可使用：

```bash
python3 bin/start_iteration.py
```

该脚本只创建仓库级 `docs/iterations/` 文件，不修改 `skills/`。

## 当前记录

- [0.1.0](versions/0.1.0.md) — 开源基线
- [0.1.1](versions/0.1.1.md) — 精细原子能力 + 真实场景 SOP
- [0.1.2 迭代](iterations/0.1.2/0.1.2.md) — PPTX 原子创建增强、通用 XLSX 分析、质量审计、防覆盖与迭代治理
- [0.1.3 迭代](iterations/0.1.3/0.1.3.md) — 真实办公场景覆盖、核心 SOP 路由组合与 README/SKILL.md 同步优化

- [0.1.4 迭代](iterations/0.1.4/0.1.4.md) — Task Model、U-I-C-P-E-V-D、四级质量契约与跨文件一致性方法论
- [0.1.5 迭代](iterations/0.1.5/0.1.5.md) — DOCX deep inspect、原子修复与 PDF Quality 可靠性
- [Office 市场场景与 SOP 调研](research/office-market-scenarios-and-sop-research-2026-08-22.md) — 0.1.4 的市场研究依据

- [0.1.6 迭代](iterations/0.1.6/0.1.6.md) — 已有文档角色修复、编号诊断、内容保真、排版一致性、渲染复用与 Runtime 能力探查

- 最新版本摘要：[`versions/0.1.6.md`](versions/0.1.6.md)
- 最新迭代证据：[`iterations/0.1.6/`](iterations/0.1.6/)
