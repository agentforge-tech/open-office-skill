# Office Task Model 与统一执行协议

> 对应版本：0.1.4

## 1. 两层模型

面向人的 README 使用五步理解模型：

```text
Understand → Structure → Operate → Validate → Deliver
```

面向 Agent 的 SKILL.md 使用严格七步执行协议：

```text
Understand → Inspect → Classify → Plan → Execute → Validate → Deliver
```

## 2. 六类 Task Model

`Generate / Edit / Analyze / Transform / Convert / Workflow` 是任务分类语言，可组合使用。它们不是固定脚本、模板或大 Workflow。

## 3. 与 Scenario SOP 的关系

```text
Real Business Task
  ↓
Task Model classification
  ↓
1 primary Scenario SOP + minimal companions
  ↓
Atomic Office capabilities
  ↓
Validation + local repair
```

Scenario SOP 来自真实案例，固定“工作方法”，不固定行业、指标、章节、页数、配色和企业模板。

## 4. 执行原则

- Read Before Write
- Minimal Change for Edit
- Evidence First for Analyze
- Transform ≠ Convert
- Validate is independent from Save

## 5. Validation Contract

- Content: 内容、事实、文字是否正确；
- Data: 数值、公式、汇总、单位是否正确；
- Structure: 文件内部结构和引用是否完整；
- Visual: 渲染后是否可读、无溢出/重叠/异常分页。

## 6. Workflow 一致性

多文件任务应维护 Shared Facts，例如指标名、数值、单位、时间范围、口径、来源和结论。不同交付物从同一事实层派生，避免每次重新总结造成漂移。

## 7. 当前边界

不实现重型 Office Orchestrator。当前由 SKILL.md + SOP Router 承担轻量编排；只有真实任务反复证明该层不足时才升级为代码级协调器。
