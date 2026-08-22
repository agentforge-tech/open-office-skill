# open-office-skill 能力白皮书

> 当前版本：0.1.4

## 1. 定位

`open-office-skill` 为 AI Agent 提供精细 Office 操作、真实办公场景 SOP 与可验证质量闭环。

## 2. 能力模型

```text
精细操作（手）
+ Inspect/Audit/Render（眼睛）
+ Scenario SOP（经验）
= Office Agent 工作能力
```

## 3. 0.1.0 基线

已具备四格式创建/检查/格式化、PDF 工具、转换渲染、offline-first runtime、启动器、runtime probe、smoke、check_pdf 与 ready cache。

## 4. 0.1.1 演进

新增 DOCX/XLSX/PPTX 可组合精细编辑入口，并新增真实办公场景 SOP。核心目标不是把流程写死，而是减少 Agent 临时生成 Office 操作代码，同时保留开放任务下的自主判断。

## 5. 质量策略

所有布局敏感交付采用：

```text
inspect → atomic edit → inspect/audit → machine check → render → visual review → local revision
```

## 6. 版本留痕

0.1.0/0.1.1 历史说明保留在 `docs/versions/`；从 0.1.2 起，每次迭代独立记录于 `docs/iterations/<version>/`，拆分真实复盘与工程优化决策。

## 5. 0.1.2 演进

0.1.2 来源于真实 Excel→DOCX→PPTX 交付任务的复盘。新增 PPTX 原子创建结构、XLSX 通用画像、结构与渲染双层质量审计、转换防覆盖，并正式建立 `docs/iterations/<version>/` 的“复盘 + 优化决策”双文件机制。迭代治理资料保持在项目根 `docs/`，不进入 Skill 分发包。

## 7. 0.1.3 演进：真实工作方法覆盖

0.1.3 将项目从“已有一组真实场景 SOP”进一步演进为“少量核心工作方法 + 组合路由”。README 直接描述现实办公任务覆盖；SKILL.md 按真实工作方法选择主 SOP；具体 SOP 从真实案例复盘中持续校准。Atomic Capability Layer 保持完整，SOP 数量收敛不等于能力收敛。


## 8. 0.1.4 演进：Task Model 与统一执行协议

0.1.4 不继续扩张固定场景数量，而是在既有真实场景 SOP 上增加稳定的任务分类和执行骨架：Generate/Edit/Analyze/Transform/Convert/Workflow + Understand/Inspect/Classify/Plan/Execute/Validate/Deliver。验证统一分为 Content/Data/Structure/Visual，跨文件 Workflow 使用 Shared Facts 约束一致性。
