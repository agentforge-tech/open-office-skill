# 设计：精细 Office 原子能力 + 真实场景 SOP

## 1. 核心定位

`open-office-skill` 不是固定模板生成器。它的目标是让 Agent 同时拥有：

- 足够细的 Office 操作“手”；
- 能检查结构与质量的“眼睛”；
- 处理真实办公任务的 SOP“经验”。

## 2. 为什么需要原子能力

真实办公任务经常是“把第 3 页标题改小一点”“给 Excel 新增一列公式”“只调整 Word 第 2 张表”“把 PPT 某张图向右移动”。如果只有 create/format 这种粗粒度能力，Agent 会被迫现场写大量 python-docx/openpyxl/python-pptx 代码，推理时间长且容易引入 Bug。

因此 0.1.1 引入 `docx/edit.py`、`xlsx/edit.py`、`pptx/edit.py`，将常见局部动作标准化为可组合 operation。

## 3. 为什么 SOP 不能是模板

SOP 定义的是**工作的阶段和判断原则**，不是固定输出：

```text
观察现状 → 理解目标 → 选择动作 → 执行 → 验证 → 局部返修
```

它不应固定：

- 必须分析 GMV / 客单价；
- 必须 8 个章节；
- 必须某种配色；
- 必须某张图；
- 必须固定模板。

同一个“Excel 分析报告”场景，经营数据、测试数据、财务数据应产生完全不同的分析路径。

## 4. 分层

### Atomic Capabilities
负责精细 Office 动作，可独立组合。

### Inspection & Quality
负责 inspect、audit、机器断言和视觉复核。

### Scenario SOPs
负责真实场景中的顺序、判断和返修策略。

## 5. Agent 的推荐行为

优先：

```text
inspect → plan → edit operations → verify → render → revise
```

避免：

```text
看不懂工具 → 临时写几百行 Office 操作代码 → 整份重建 → 再猜是否正确
```


## 6. 0.1.3：SOP 不是越多越好

少量核心 SOP 应覆盖稳定的真实工作方法，复杂任务通过主 SOP + 辅助 SOP 组合。SOP 从真实案例中校准，但不保留案例的固定业务指标、章节、页数或配色。详见 [`scenario-sop-routing.md`](scenario-sop-routing.md)。

SOP 收敛只减少 Agent 的路由复杂度，**不减少 Atomic Capability Layer 的操作覆盖**。


## 7. 0.1.4：Task Model 是分类，不是能力替代

0.1.4 引入 Generate/Edit/Analyze/Transform/Convert/Workflow 只用于识别任务性质和路由 Scenario SOP。Atomic Capability 仍然必须完整；SOP/Task Model 不能成为删减底层精细操作能力的理由。
