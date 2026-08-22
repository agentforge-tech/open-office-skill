# Iteration Records

从 `0.1.2` 起，每个版本一个目录，并固定包含：

```text
<version>/
├── retrospective.md
└── <version>.md
```

## retrospective.md

来源必须是真实 Agent 执行或明确人工反馈，记录：任务、链路、耗时、失败、临时代码、重复操作、质量问题和用户反馈。

## <version>.md

以项目 README 的核心理念为判断准则，对复盘建议逐项审查：

1. 是否应沉淀为可组合 Atomic Capability；
2. 是否属于真实 Scenario SOP；
3. 是否属于 Quality / Inspection；
4. 是否其实是 Runtime / Harness；
5. 是否只是 Documentation 不清晰；
6. 是否会把单次需求固化成固定模板或固定 Workflow。

允许明确写“不同意复盘建议”或“继续观察”。复盘不是需求清单，工程判断优先。

## 版本递增

本项目约定第三位到 `9` 后进位：

- `0.1.1 → 0.1.2`
- `0.1.8 → 0.1.9`
- `0.1.9 → 0.2.0`

使用 `python3 bin/start_iteration.py` 自动生成下一迭代目录。

## SOP 类迭代补充原则

当真实反馈涉及 SOP 时，`retrospective.md` 应保留具体案例证据；版本优化文件需要先判断是否能优化已有 SOP。只有出现无法由现有 SOP 组合覆盖的新工作方法时，才新增核心 SOP。SOP 数量收敛不得作为删除 Atomic Capability 的理由。
