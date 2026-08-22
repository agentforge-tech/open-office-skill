# SOP：Office 质量检查与局部返修

> Role: **Validation companion**（Content / Data / Structure / Visual）

## 定位

这是一个可与所有主 SOP 组合的**通用辅助 SOP**。它负责验证已有 DOCX / XLSX / PPTX / PDF 的结构、数据与真实渲染质量，不负责决定业务内容。

## Validation Contract

正式交付按任务需要覆盖四个维度：

1. **Content**：内容、事实、关键文本、日期、名称和结论正确；
2. **Data**：数字、公式、汇总、单位、图表数据源和业务口径正确；
3. **Structure**：文件结构、Sheet/Section/Slide/Page 以及必要引用关系完整；
4. **Visual**：真实渲染无溢出、重叠、乱码、异常分页、不可读表格或图片变形。

文件成功保存或转换不等于任务成功。Validate 失败后应定位具体对象，局部 Repair，再重新 Validate。

## 步骤

1. **定义验收标准**：根据文件类型和用户要求确认必须检查的关键文本、页数/Sheet/幻灯片、公式、图片、表格和布局约束。
2. **结构检查**：使用对应 `inspect.py`；PPTX 使用 `pptx/audit.py` 检查越界、重叠、安全边距和文本密度。
3. **内容/数据保真检查**：Edit/Convert 场景需要保留内容时，可用 `quality/compare_docs.py` 比较 DOCX/PPTX/XLSX/PDF；XLSX 另复核关键公式、行列数量、主键/汇总值。Transform 不用机械文本相等作为成功标准。
4. **机器断言**：PDF 使用 `check_pdf.py`；DOCX/PPTX/PDF 可用 `quality/verify.py` 串联转换与通用检查。
5. **一致性与真实渲染审计**：DOCX 可用 `layout_consistency.py` 检查同 Style 格式漂移与 Heading keep-with-next 安全信号；使用 `render_audit.py` 检查真实渲染内容边界。重复验证时用 `verify.py --artifacts-dir` / `render_review.py` 复用渲染结果。
6. **定位问题对象**：把问题落到具体页/slide/sheet/shape/paragraph/table/cell，而不是笼统判断“文件不好看”。
7. **局部返修**：优先通过 `edit.py` 或对应原子能力修复问题位置；不因为单点问题整份重建。
8. **重新验证**：只要发生会影响布局、内容或公式的修改，就重新执行相应检查直到通过。

## 验收边界

机器检查不能替代所有视觉判断。SmartArt、复杂动画、宏、特殊字体、复杂分页等高保真场景应明确限制并进行人工视觉复核。
