# SOP：从材料或分析结果制作演示材料

> Task Model: **Transform + Generate**

## 适用场景

将数据分析、DOCX/PDF 报告、会议材料、方案、笔记或结构化事实转化为适合演示的 PPTX。它不是固定“报告转 PPT”模板。

## Transform ≠ Convert

从 Word / PDF / Excel / 分析结果制作 PPT 属于 Transform，不是简单 Convert。必须先理解受众与核心结论，再提炼、重组为故事线和视觉结构；禁止把源文档标题机械映射为幻灯片页面。

## 步骤

1. **明确演示目标**：判断受众、场合、时间长度、决策问题和希望受众记住的核心信息。
2. **提炼叙事**：从源材料中抽取少量主结论和证据链，不按原报告章节逐页复制。
3. **选择证据**：每个关键结论保留最能支持它的数据、图表、表格、图片或事实；复杂明细进入附录或源材料。
4. **规划页面角色**：根据内容动态决定结论页、趋势页、对比页、过程页、案例页、附录页等，不固定页数或版式。
5. **使用原子结构创建**：新建 PPT 优先组合 `pptx/create.py` 的 `textbox / rect / image / table / chart`；样式 token 来自用户/材料要求，不套固定企业主题。
6. **精细编辑**：用 `pptx/edit.py` 调整具体文本、字体、Shape、图片、位置和尺寸；已有 PPT 可直接从这一步进入。
7. **结构审计**：使用 `pptx/audit.py` 检查越界、重叠、安全边距和异常文本密度。
8. **真实渲染验证**：组合 `office-quality-and-local-repair.md`，转 PDF、做 render audit，并在必要时逐页视觉复核。
9. **局部迭代**：只修改失败页面或元素，保证结论清楚、证据对应、页面可读，而不是追求某套固定模板。

## 可组合

- 多份异构来源：先用 `multi-source-material-integration.md`。
- 数据尚未分析：先用 `spreadsheet-analysis-to-report.md`。
- 已有 PPT 需要重构：改走 `presentation-rework-and-polish.md`。
