# Office 场景 SOP 路由

这些 SOP 描述**真实办公工作的最优工作方法**，不是固定模板。目标是用少量高质量 SOP 覆盖大多数真实 Office 任务，再动态组合 DOCX / XLSX / PPTX / PDF 原子能力完成细节操作。

## 核心路由原则

1. **先识别工作方法，再看文件格式。** “Excel→Word→PPT”不是一个新 SOP，而是多个工作方法的组合。
2. 一个任务优先选择 **1 个主 SOP + 0~2 个辅助 SOP**，避免把所有 SOP 全部加载。
3. SOP 固定的是“观察 → 判断 → 操作 → 验证 → 局部返修”，不固定业务指标、章节、页数、配色、图表或模板。
4. 底层能力不因 SOP 收敛而减少；需要精细操作时继续使用对应 `create.py / inspect.py / analyze.py / edit.py / audit.py / quality/*`。
5. 真实任务中若出现新工作方式，先用现有 SOP 组合验证；只有反复证明现有 SOP 无法覆盖时才新增核心 SOP。

## 核心 SOP

| 主 SOP | 典型真实场景 | 常用辅助 SOP |
|---|---|---|
| [数据分析与报告](spreadsheet-analysis-to-report.md) | “分析这个 Excel”“做经营/质量/统计分析并形成报告” | 文档创作、演示制作、质量检查 |
| [表格清洗与整理](spreadsheet-cleaning-and-standardization.md) | 清洗 Excel、规范字段、公式/格式修复、报表整理 | 质量检查、格式转换 |
| [从材料创作文档](document-creation-from-materials.md) | 根据资料、笔记、表格、PDF 等撰写 Word 报告/方案/总结 | 多源整合、质量检查 |
| [文档审阅与润色](document-polish-and-revision.md) | 修改已有 Word、排版、局部重写、表格/图片调整 | 质量检查 |
| [从材料制作演示](analysis-to-presentation.md) | 根据分析结果、Word、PDF、笔记制作 PPT 汇报 | 多源整合、质量检查 |
| [演示重构与美化](presentation-rework-and-polish.md) | 修改已有 PPT、重构叙事、局部美化、布局返修 | 质量检查 |
| [多源材料整合](multi-source-material-integration.md) | 多个 Excel/Word/PDF/PPT/图片合并为一个交付物 | 文档创作或演示制作、质量检查 |
| [格式转换与交付](office-format-conversion-and-delivery.md) | Word/PPT/Excel 转 PDF、PDF 合并拆分、水印、多格式交付 | 质量检查 |

## 通用辅助 SOP

- [Office 质量检查与局部返修](office-quality-and-local-repair.md)：任何布局敏感或正式交付任务都可作为辅助 SOP。
- [Skill 真实任务反馈与改进抽取](skill-feedback-and-improvement.md)：**仅 Skill 制作者显式触发**，普通 Office 任务禁止自动触发。

## 组合示例

### “分析 Excel，给我 Word 报告，再做一个 PPT”

```text
主：数据分析与报告
  ├─ 辅：从材料创作文档
  ├─ 辅：从材料制作演示
  └─ 交付前：质量检查与局部返修
```

不是创建一个固定的 `Excel→Word→PPT` Workflow。

### “把这几份 Word、PDF、Excel 整理成一份汇报 PPT”

```text
主：多源材料整合
  ├─ 辅：从材料制作演示
  └─ 辅：质量检查与局部返修
```

### “这份 PPT 第 6 页太挤，整体也不统一，帮我优化”

```text
主：演示重构与美化
  └─ 辅：质量检查与局部返修
```

## 新增 SOP 的门槛

只有当真实案例反复证明存在一种**新的工作方法**，且不能通过现有主 SOP + 辅助 SOP 合理覆盖时，才新增核心 SOP。仅仅文件组合不同、行业不同、指标不同、报告名字不同，不构成新增 SOP 的理由。
