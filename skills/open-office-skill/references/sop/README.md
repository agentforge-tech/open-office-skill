# Office 场景 SOP 路由

这些 SOP 描述**真实办公工作的最优工作方法**，不是固定模板。目标是用少量高质量 SOP 覆盖大多数真实 Office 任务，再动态组合 DOCX / XLSX / PPTX / PDF 原子能力完成细节操作。

统一方法论见 [`_meta/统一执行协议.md`](_meta/统一执行协议.md)。

## 统一执行协议

```text
Understand → Inspect → Classify → Plan → Execute → Validate → Deliver
```

Task Model：`Generate / Edit / Analyze / Transform / Convert / Workflow`，复杂任务可组合。

## 目录结构：类型操作 / 应用场景 / 通用 三层

```text
references/sop/
├── README.md          # 本文件：总路由
├── docx/  xlsx/  pptx/  pdf/   # 按文件类型
│   ├── README.md             #   类型内路由（核心操作 vs 场景）
│   ├── 精细操作指南.md        #   核心工具操作（原子能力 / 命令 / 示例）
│   └── <场景>.md             #   该类型的场景工作流 SOP
├── scenario/                 # 跨类型应用场景
│   ├── README.md
│   └── <场景>.md
└── _meta/                    # 贯穿所有任务
    ├── README.md
    ├── 统一执行协议.md
    ├── 质量检查与局部返修.md
    └── Skill反馈与改进.md
```

## 多层路由（从 SKILL.md 出发）

```text
SKILL.md
  → references/sop/README.md（本文件，总路由）
  → docx|xlsx|pptx|pdf/README.md（类型内路由） 或 scenario/README.md 或 _meta/README.md
  → 精细操作指南.md（核心工具操作：怎么做某个具体对象）
     或 <场景>.md（工作流：为某个目的怎么组织工作）
```

> 路由口诀：**先问“改哪类文件” → `docx/xlsx/pptx/pdf`；先问“为什么做这件事” → `scenario`；任何交付都叠加 `_meta/质量检查与局部返修.md`。**

## 一、按文件类型（核心操作 + 场景分离）

| 类型 | 类型路由 | 核心精细化操作 | 场景工作流 |
|---|---|---|---|
| **DOCX** | [docx/README.md](docx/README.md) | [docx/精细操作指南.md](docx/精细操作指南.md)（创建/检查/重映射/编辑/格式化/替换/**批注**） | [docx/文档审阅与润色.md](docx/文档审阅与润色.md) |
| **XLSX** | [xlsx/README.md](xlsx/README.md) | [xlsx/精细操作指南.md](xlsx/精细操作指南.md)（创建/检查/分析/编辑/格式化） | [xlsx/表格清洗与规范化.md](xlsx/表格清洗与规范化.md) |
| **PPTX** | [pptx/README.md](pptx/README.md) | [pptx/精细操作指南.md](pptx/精细操作指南.md)（原语创建/检查/编辑/字体/审计） | [pptx/演示重构与美化.md](pptx/演示重构与美化.md) |
| **PDF/转换/渲染** | [pdf/README.md](pdf/README.md) | [pdf/精细操作指南.md](pdf/精细操作指南.md)（检查/创建/合并/拆分/水印/转换/渲染） | [pdf/格式转换与交付.md](pdf/格式转换与交付.md) |

## 二、按应用场景（scenario）

路由与详情见 [scenario/README.md](scenario/README.md)：

| 应用场景 | 主 SOP | 常用辅助 |
|---|---|---|
| 从材料创作文档（报告/方案/总结/纪要） | [scenario/从材料创作文档.md](scenario/从材料创作文档.md) | 多源整合 / 质量 |
| 数据分析与报告 | [scenario/数据分析与报告.md](scenario/数据分析与报告.md) | 从材料创作文档 / 从分析制作演示 |
| 从分析制作演示 | [scenario/从分析制作演示.md](scenario/从分析制作演示.md) | 多源整合 / 质量 |
| 多源材料整合 | [scenario/多源材料整合.md](scenario/多源材料整合.md) | 从材料创作文档 / 从分析制作演示 |

## 三、通用（_meta）

路由见 [_meta/README.md](_meta/README.md)：

- [_meta/统一执行协议.md](_meta/统一执行协议.md)：U-I-C-P-E-V-D、Task Model、四条原则、Validation、环境与初始化、工具输出兼容；
- [_meta/质量检查与局部返修.md](_meta/质量检查与局部返修.md)：**Content / Data / Structure / Visual** 四级质量契约与精确局部返修（交付 Gate），含验证/质量工具速查；
- [_meta/Skill反馈与改进.md](_meta/Skill反馈与改进.md)：**仅 Skill 制作者显式触发**，普通 Office 任务禁止自动触发。

## 核心原则

1. **Read Before Write**：已有文件默认先 Inspect；
2. **Minimal Change**：Edit 优先局部 Patch，不默认整份重建；
3. **Evidence First**：Analyze 保持可追溯证据链；
4. **Transform ≠ Convert**：重构表达与格式保真是两种任务；
5. **Validate independently**：save/convert 成功不代表任务成功；
6. **先识别工作方法，再看文件格式**；
7. 一个任务优先选择 **1 个主 SOP + 0~2 个辅助 SOP**；
8. SOP 不固定业务指标、章节、页数、配色、图表或企业模板；
9. 底层能力不因 SOP 收敛而减少。

## Workflow 一致性

跨格式任务不能只是把 SOP 顺序串联。需要维护统一 Shared Facts：指标、值、单位、时间范围、计算口径、来源和结论，并让后续 Word/PPT/PDF 等交付物从同一事实层派生。

## 新 SOP 门槛

先用现有 SOP 组合验证。只有反复真实案例证明出现了一种无法被现有 SOP 合理覆盖的**新工作方法**时才新增核心 SOP。行业不同、文件顺序不同、指标不同、模板不同都不是新增 SOP 的理由。
