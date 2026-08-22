# Office 统一执行协议

> 定位：所有 Office 场景 SOP 共享的执行方法论，不是固定 Workflow，不替代具体场景 SOP。

## 1. U-I-C-P-E-V-D

```text
Understand → Inspect → Classify → Plan → Execute → Validate → Deliver
```

1. **Understand**：理解最终业务目标、交付物、受众、输入、限制、风格和是否必须保留原文件。
2. **Inspect**：存在输入文件时默认 Read Before Write；先理解完成任务真正需要的结构、内容、公式、样式、Shape、页面和约束。
3. **Classify**：标记当前任务涉及的 Task Model：`Generate / Edit / Analyze / Transform / Convert / Workflow`，复杂任务可以组合。
4. **Plan**：先确定目标结构、操作步骤、需要的主/辅助 SOP、原子能力和验收标准，再开始修改文件。
5. **Execute**：使用最小必要的 Scenario SOP + Atomic Capability 执行；避免临时编写已有 Skill 能力可以完成的大段 Office 代码。
6. **Validate**：按任务需要执行 Content / Data / Structure / Visual 四级验证；失败则定位对象、局部 Repair、重新验证。
7. **Deliver**：交付真正可直接使用的文件，并明确已知保真限制或仍需人工判断的部分。

## 2. 六类 Task Model

| Task Model | 本质 | 典型行为 |
|---|---|---|
| Generate | 从无到有 | 报告、方案、表格、演示 |
| Edit | 修改已有文件 | 局部排版、公式修复、单页重构 |
| Analyze | 从材料获取结论 | 数据分析、质量分析、文档理解 |
| Transform | 重构表达形式 | Word→PPT、Excel→管理汇报 |
| Convert | 格式转换 | Word→PDF、PDF→图片 |
| Workflow | 多文件连续处理 | Excel→分析→PPT→PDF |

Task Model 只负责分类和路由，不应被做成六个固定的大型 Workflow。

## 3. 四条核心原则

### Read Before Write

有输入文件时先 inspect。除非用户明确要求从零重建，否则不要在不了解现有结构的情况下直接写入。

### Minimal Change

Edit 默认只修改用户要求的部分：`Inspect → Locate → Patch → Validate`。局部问题不应触发整份文件重建。

### Evidence First

Analyze 默认保持：`Data → Fact → Calculation → Insight → Recommendation`。无法从数据/材料支持的业务原因应明确为假设，而不是事实。

### Transform ≠ Convert

Convert 的目标是保真；Transform 的目标是理解、提炼、重组和适配新的表达媒介。Word→PPT 不应机械复制原文标题和段落。

## 4. Validation Contract

- **Content**：关键事实、文本、名称、日期、结论完整且正确；
- **Data**：数字、公式、单位、汇总、图表引用和口径正确；
- **Structure**：Sheet/Section/Slide/Page/关系和文件结构未损坏；
- **Visual**：真实渲染无明显溢出、重叠、乱码、异常分页、不可读表格或图片变形。

```text
Execute → Validate → Fail? → Local Repair → Validate → Deliver
```

## 5. Workflow Shared Facts

跨文件任务应保持一份统一事实层。至少关注：实体、指标、值、单位、时间范围、计算口径、来源、结论。Word/PPT/PDF 等交付物应从同一事实层派生，避免每次重新总结造成数值和结论漂移。
