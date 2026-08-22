# 0.1.4 方法论复盘：市场场景调研对当前 Skill 的启示

> 来源：`docs/research/office-market-scenarios-and-sop-research-2026-08-22.md`  
> 基线版本：0.1.3  
> 目标：判断市场调研第二章中哪些结论应沉淀为长期方法论，哪些不应直接变成固定 Workflow 或模板。

## 1. 已验证的方向

当前 0.1.3 已经建立“真实办公场景 → 主 SOP + 辅助 SOP → 完整原子能力 → 质量验证 → 局部返修”的基本结构。市场调研进一步证明：大量业务名称不同的 Office 任务，本质工作模式高度重复，不需要按销售、财务、项目、合同等业务名称不断增加 SOP。

## 2. 值得沉淀的方法论

1. **六类 Task Model**：Generate / Edit / Analyze / Transform / Convert / Workflow。它们适合作为任务分类和 SOP 路由标签，而不是六个固定脚本。
2. **统一执行协议 U-I-C-P-E-V-D**：Understand → Inspect → Classify → Plan → Execute → Validate → Deliver。对 Agent 来说，这比只写“生成/编辑文件”更可执行。
3. **Read Before Write**：有输入文件时先建立对现有结构、内容和约束的理解，再进行修改或重构。
4. **Minimal Change**：Edit 默认只改用户要求的部分，优先 Patch，不把局部修改扩大成整份重建。
5. **Evidence First**：Analyze 必须保持 Data → Fact → Calculation → Insight → Recommendation 的证据链。
6. **Transform ≠ Convert**：Convert 追求保真；Transform 要理解、提炼、重组和重新表达。
7. **统一 Validation Contract**：Content / Data / Structure / Visual 四个维度独立验收，文件 save 成功不代表任务成功。
8. **Workflow 跨文件一致性**：多文件任务不能只是顺序串联，要保证关键事实、数字、单位、时间范围和结论在不同交付物间一致。

## 3. 对 0.1.3 的差距判断

| 方向 | 0.1.3 状态 | 0.1.4 判断 |
|---|---|---|
| 真实场景 SOP | 已有 | 保留，不按业务名称扩张 |
| Task Model 分类 | 隐含存在 | 显式化为路由标签 |
| 统一执行协议 | 分散在各 SOP | 上收至 SKILL.md 统一定义 |
| Read Before Write | 已有 Inspect 原则 | 提升为一级原则 |
| Minimal Change | 已有局部返修倾向 | 明确成为 Edit 契约 |
| Evidence First | 数据分析 SOP 部分具备 | 明确成为 Analyze 契约 |
| Transform / Convert 区分 | 有不同工具，但方法论不够显式 | 明确写入 SOP |
| 四级验证 | 工具较完整、概念分散 | 建立统一质量契约 |
| 跨文件一致性 | 多源 SOP 已部分覆盖 | 增加 Shared Facts 方法 |
| 重型 Orchestrator | 不存在 | 暂不引入，继续使用轻量 SOP 路由 |

## 4. 明确质疑 / 不直接采纳

### 4.1 不把六类 Task Model 直接做成六个大 Workflow

Task Model 是分类语言，不是固定执行模板。真正执行仍由具体 Scenario SOP + Atomic Capability 动态组合。

### 4.2 不把 U-I-C-P-E-V-D 做成一个 monolithic orchestrator.py

当前 `SKILL.md + SOP Router` 已足以承担轻量编排。只有后续真实案例持续证明跨文件计划、状态传递和一致性管理反复失败，才考虑代码级 Orchestrator。

### 4.3 README 五步模型与 Agent 七步协议分层表达

对人展示可用更简单的 `Understand → Structure → Operate → Validate → Deliver`；对 Agent 执行必须保留 Inspect / Classify / Plan，以免方法论过度压缩后失去操作指导。

## 5. 本次结论

0.1.4 应是“方法论稳定化版本”：**不减少任何 Office Engine 能力，不增加固定模板，把市场真实场景抽象为可路由的 Task Model、统一执行协议和质量契约，并为未来真实案例迭代提供更稳定的判断框架。**
