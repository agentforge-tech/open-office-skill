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

## 0.1.4

- `retrospective.md`: 市场调研第二章对 0.1.3 的方法论复盘。
- `0.1.4.md`: Task Model / U-I-C-P-E-V-D / Validation / Shared Facts 的采纳、质疑与落地记录。


## Tool / 脚本改动测试门槛

任何进入 Skill 的 Tool / 脚本新增或修改都必须同时具备单元测试或针对性回归测试，并在版本 `<version>.md` 中记录“改动 Tool → 测试文件 → 实际结果”。仅 Smoke、人工执行成功或代码审查不能替代针对性测试；有未通过测试的 Tool 不得作为该版本完成项。


## 0.1.5

- `retrospective.md`: 真实“乱排版 DOCX 修复压力测试”的失败、临时补丁和沉淀建议原始记录。
- `0.1.5.md`: 对复盘逐项采纳/质疑，并记录 DOCX deep inspect、原子能力、PDF Quality 修复和 Tool 测试门槛。


## 0.1.6

- `retrospective.md`: 8 条已有文档工具层候选的真实反馈与边界审查。
- `0.1.6.md`: retype、编号诊断、内容保真、排版一致性、渲染复用与 Runtime capability 的采纳/质疑/实现/测试。
