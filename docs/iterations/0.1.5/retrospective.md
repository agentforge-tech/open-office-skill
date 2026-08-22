# open-office-skill 改进建议复盘文档（v0.2 候选）

> 版本基准：open-office-skill v0.1.1
> 复盘依据：`references/sop/skill-feedback-and-improvement.md`（Human-triggered improvement review）
> 核心理念基准：README —— **优先沉淀可复用的精细 Office 原子能力与真实办公场景 SOP，而不是把一次任务固化成固定模板或固定 workflow**
> 证据来源：真实任务「乱排版 DOCX 修复压力测试」的完整执行链路（含失败重试与临时补丁）
> 结论分级：✅ 立即沉淀 / 👀 继续观察 / ⛔ 不进入 Skill（Harness 或单次业务问题）

---

## 1. 任务背景与真实调用链

| 项 | 内容 |
|---|---|
| 用户目标 | 优化一个故意做乱的 DOCX（排版压力测试：7 种标题样式、run 级三色混排、负缩进、列宽失控表格、合并/嵌套表格、3 个分节方向混乱、两套页眉页脚、半空白页） |
| 交付物 | 规范化 DOCX（5 页、统一样式/页边距/页眉页脚/表格/分节、保留全部内容语义） |
| 实际调用链 | `SKILL.md → init.py → inspect.py → (XML 手工三连) → format.py(评估后弃用) → 手写 build_docx.py → LibreOffice 转 PDF → check_pdf.py → 临时 bbox/ink 检查 → 目录页码两轮回填 → 交付` |

**弯路统计（本次真实成本）**：

| 阶段 | 次数 | 说明 |
|---|---|---|
| 手工解压 XML 解析 | 3 次 | run 级格式 / sectPr+页眉页脚 / 表格合并+嵌套，均为 inspect.py 未覆盖 |
| build_docx.py 迭代 | 3 次 | 列宽不生效 → 合并索引越界 → 分节方向继承 |
| 质检误报排查 | 1 次 | check_pdf.py 对页码字段误报 missing |
| 临时补丁脚本 | 4 段 | fix_table_layout / set_ea / page field / bbox+ink 检查 |

---

## 2. 执行证据：弯路与临时补丁

### 2.1 弯路 A：inspect.py 深度不足 → 手工 XML 三连

**现象**：inspect.py 只输出段落文本、style 名、表格预览，缺 run 级字体/字号/颜色、分节（pgSz/pgMar/orient）、页眉页脚文本、表格合并（gridSpan/vMerge）与嵌套结构。

**证据**：
- inspect.py 输出中段落 8 的 text 是"看起来正常"的一句话，但实际该段 3 个 run 是 10pt 宋体加粗斜体黑字 + 16pt Arial 红字 + 9pt 微软雅黑蓝字。仅凭 inspect 输出，**无法判断该走局部修复还是重建**，差点被误导选择局部 edit.py 路线（会漏掉大量 run 级污染）。
- 为拿到决策所需信息，手工写了 3 段 XML 解析（document.xml run 格式 / sectPr+header/footer / 表格 gridSpan+vMerge+嵌套）。

**根因**：inspect.py 定位为"结构检查"，但缺少"排版问题识别"所需的最小深度。

### 2.2 弯路 B：format.py 边界不清 → 评估后弃用

**现象**：format.py 只做全局归一化（统一字体/行距/边距/Table Grid 样式），对 run 级混排、表格合并/嵌套、页眉页脚、分节方向全部无力。

**证据**：逐一核对 format.py 源码后确认其无法完成任务 → 放弃局部修复路线，改为重建。SKILL.md 未标注该边界，Agent 需读源码才能判断。

### 2.3 弯路 C：表格列宽设置不生效（python-docx 通用坑）

**现象**：`cell.width = Cm(x)` 只写 `tcW`，`tblGrid` 仍为等宽列（1662×5），LibreOffice 按 tblGrid 渲染 → "需求项"列窄到 2 字换行。

**证据**：首版 PDF 中表 0 的"需求项"列（设定 4.6cm）实际被渲染为等宽 1/5，文字严重换行；手工补 `fix_table_layout()`（tblLayout fixed + tblW + tblGrid 重写 + 按 gridSpan 累计 tcW）后修复。

**结论**：这是任何"按列宽排版表格"任务的必踩坑，属于高频通用能力。

### 2.4 弯路 D：合并单元格后数据索引越界

**现象**：先 `merge()` 再按原始行列写值，合并区被 python-docx 折叠成单个 `_tc`，`data[r][c]` 越界（`IndexError: list index out of range`）。

**证据**：`make_table(t0_data, ..., merges=((3,1,3,2),))` 首次运行即崩溃；需在数据行补占位符 + 跳过合并区非锚点单元格。

### 2.5 弯路 E：新分节继承上一节方向

**现象**：横向节（sec1）之后新建的 sec2，若只改尺寸不改方向，会携带 `orient=landscape` + 纵向尺寸，Word 中可能旋转显示。

**证据**：最终版检查时 sec2 被检出 `orient=LANDSCAPE`，需显式 `sec.orientation = WD_ORIENT.PORTRAIT` 修复。

### 2.6 弯路 F：check_pdf.py 对页码字段误报

**现象**：`--expect-text "第1页,第5页"` 报 missing，但 pdftotext 明确有"第1页"。

**证据**：pypdf 将 PAGE 字段提取为 `'第1 页'`（字段与两侧文本间插入空格），而 pdftotext 为 `'第1页'`；`check_pdf.py` 做精确子串匹配 → 误报。另有 pypdf 对 CJK 引号的乱序噪声（`'“自动发现样式不一致'` 提取顺序异常）。

### 2.7 弯路 G：目录页码需要两轮渲染回填

**现象**：中文手打目录（点线引导 + 页码）无法自动生成，需 占位 → 渲染 → 回填真实页码 → 再渲染 复检。

**证据**：本次先以 0 占位生成，渲染后读各章起始页，写 `toc_pages.json` 再重建。skill 无此流程沉淀。

### 2.8 临时补丁清单（已在本任务验证可用的代码）

| 补丁 | 用途 | 建议沉淀位置 |
|---|---|---|
| `fix_table_layout()` | tblGrid/tblW/tblLayout fixed/tcW 一次写对（含 gridSpan） | edit.py `set_table_layout` |
| `set_ea()` | rFonts eastAsia 中文字体设置 | 公共 `set_fonts`（ascii/hAnsi/eastAsia） |
| `fldSimple PAGE` | 页脚自动页码字段 | edit.py `add_page_field` |
| `first_line_chars` | 中文首行缩进 2 字符（字符单位） | edit.py 段落操作 |
| `pdftotext -bbox` 边界检查 | 文本溢出页边距检测 | check_pdf.py `--bbox-margin` |
| PIL ink-ratio 空白页检测 | 视觉空白页兜底 | render_review.py 增强 |

---

## 3. 改进候选清单（按优先级）

| 优先级 | 归属类型 | 当前问题 | 真实执行证据 | 建议改进 | 结论 |
|---|---|---|---|---|---|
| **P0** | Atomic | 表格列宽设置不生效（tblGrid 与 tcW 不一致） | 首版 PDF 列宽错乱；手写 fix_table_layout 才修好 | 新增 `set_table_layout` 原子操作，一次写对 grid/tblW/跨度 | ✅ 立即沉淀 |
| **P0** | Atomic | 页眉页脚/页码字段无原子能力 | 手写 OxmlElement fldSimple PAGE | edit.py 增加 header/footer 操作 + `add_page_field` | ✅ 立即沉淀 |
| **P0** | Atomic | 中文字体 eastAsia 设置分散、易漏 | 手写 set_ea 多次；漏设则中文回退默认字体 | 统一"中英文字体"设置（ascii/hAnsi/eastAsia）三脚本共用 | ✅ 立即沉淀 |
| **P0** | Inspection | inspect.py 无 run 级格式 / 分节 / 页眉页脚 / 表格合并嵌套 | 被迫 3 次手工解压 XML；深度不足导致策略误判风险 | 增加 `--deep` 输出以上维度 | ✅ 立即沉淀 |
| **P0** | SOP | "乱排版文档修复"缺决策准则与重建骨架清单 | 本次凭经验判断必须重建，重建过程即 550 行临时脚本 | `document-polish-and-revision.md` 增加：编辑 vs 重建决策树 + 重建标准骨架 + 质检清单 | ✅ 立即沉淀 |
| **P1** | Atomic | 新分节继承上一节方向 | sec2 被检出 LANDSCAPE，需显式重置 | 增加 `set_section` 并文档化"新节必须显式设方向" | ✅ 立即沉淀 |
| **P1** | Atomic | 中文首行缩进用固定 twips 不贴合习惯 | 手写 firstLineChars（字符单位） | 提供 `first_line_chars` 支持 | ✅ 立即沉淀 |
| **P1** | Quality | check_pdf.py 精确匹配对字段文本误报；pypdf CJK 提取噪声 | `第1 页` vs `第1页` 误报 missing | `--expect-text` 空白归一化匹配；字段型文本提示 pdftotext 兜底 | ✅ 立即沉淀 |
| **P1** | Quality | 缺"文本溢出页边距"检查 | 临时 pdftotext -bbox 逐页比对 | check_pdf.py 增加 `--bbox-margin` | ✅ 立即沉淀 |
| **P1** | Quality | render_review.py 存在但 SKILL.md 无用法 | 本次手写 pdftoppm+PIL | SKILL.md 补命令示例；可加墨迹检测阈值 | ✅ 立即沉淀 |
| **P2** | Docs | SKILL.md 未标注 format.py 适用范围 | 评估后弃用，需读源码判断 | 标注 format.py 边界与"何时该重建"指引 | ✅ 立即沉淀 |
| **P2** | SOP | 中文手打目录页码两轮回填无流程沉淀 | 占位→渲染→回填→再渲染 | 并入文档修复 SOP 质检环节 | 👀 继续观察 |
| — | Harness | 附件经 host.docker.internal 下载；LibreOffice 无中文字体用 Noto 替代渲染 | 沙箱特性 | 写入 Runtime 文档提示，不进 Skill 本体 | ⛔ 不进入 |
| — | Harness | 具体配色/内容（深蓝标题、宋体正文等） | 单次业务决策 | 由 Agent 按文档语义动态决定 | ⛔ 不进入 |

---

## 4. 分类汇总与 v0.2 范围建议

### 4.1 Atomic Capability（新增/增强，5 项）
1. `set_table_layout`（表格固定布局：tblGrid/tblW/tblLayout/tcW 对齐，支持 gridSpan）
2. header/footer 操作 + `add_page_field`（自动页码字段）
3. `set_fonts`（ascii/hAnsi/eastAsia 中英文字体一次性设置）
4. `set_section`（方向/页边距/分页类型显式设置，杜绝方向继承）
5. `first_line_chars`（中文首行缩进 2 字符）

### 4.2 Inspection（1 项）
- inspect.py 增加 `--deep`：run 级字体/字号/颜色/b/i、各分节 pgSz/pgMar/orient/header/footer 引用、表格 gridSpan/vMerge/嵌套树、段间距/缩进异常标记。

### 4.3 Quality（3 项）
- check_pdf.py：`--expect-text` 空白归一化；新增 `--bbox-margin` 边距溢出断言。
- render_review.py：SKILL.md 补用法；可选墨迹覆盖阈值检测空白页。
- 建议质检链路固化进 SOP：**转 PDF → check_pdf 断言 → render_review → 目检 → 局部修正 → 重渲染**（SKILL.md Quality workflow 已提，但缺命令示例）。

### 4.4 Scenario SOP（2 项）
- `document-polish-and-revision.md` 增加"编辑 vs 重建决策树"：
  - **局部 edit.py**：单点问题（错字、单段格式、单表微调、标题样式映射）
  - **重建**：run 级格式混排 + 合并/嵌套表格 + 多分节方向混乱 + 页眉页脚不统一 同时存在
  - 重建标准骨架清单（页面/样式/页眉页脚/表格/分节）+ 质检清单（含目录页码回填两轮流程）
- 目录页码回填流程沉淀（占位→渲染→回填→复检）。

### 4.5 Documentation（2 项）
- SKILL.md：format.py 边界说明；各脚本命令速查；Quality 链路命令示例。
- runtime 文档：中文字体替代渲染提示（Noto 替代宋体/黑体，PDF 预览与 Word 打开有差异）。

---

## 5. 可复用代码附录（本次验证，建议直接内聚进 Skill）

### 5.1 表格固定布局（建议：edit.py `set_table_layout`）
```python
def fix_table_layout(t, widths_cm):
    """显式设置 tblGrid / tblW / tblLayout(fixed) / 各单元格 tcW（含合并跨度）。"""
    tbl = t._tbl
    tblPr = tbl.tblPr
    tws = [int(round(w * 567)) for w in widths_cm]
    total_tw = sum(tws)
    tblW = tblPr.find(qn('w:tblW'))
    if tblW is None:
        tblW = OxmlElement('w:tblW'); tblPr.append(tblW)
    tblW.set(qn('w:w'), str(total_tw)); tblW.set(qn('w:type'), 'dxa')
    layout = OxmlElement('w:tblLayout'); layout.set(qn('w:type'), 'fixed')
    tblLook = tblPr.find(qn('w:tblLook'))
    if tblLook is not None: tblLook.addprevious(layout)
    else: tblPr.append(layout)
    grid = tbl.find(qn('w:tblGrid'))
    for gc in list(grid.findall(qn('w:gridCol'))): grid.remove(gc)
    for tw in tws:
        gc = OxmlElement('w:gridCol'); gc.set(qn('w:w'), str(tw)); grid.append(gc)
    for tr in tbl.findall(qn('w:tr')):
        gcol = 0
        for tc in tr.findall(qn('w:tc')):
            tcPr = tc.get_or_add_tcPr()
            span = 1
            gs = tcPr.find(qn('w:gridSpan'))
            if gs is not None: span = int(gs.get(qn('w:val')))
            w = sum(tws[gcol:gcol + span])
            tcW = tcPr.find(qn('w:tcW'))
            if tcW is None:
                tcW = OxmlElement('w:tcW'); tcPr.insert(0, tcW)
            tcW.set(qn('w:w'), str(w)); tcW.set(qn('w:type'), 'dxa')
            gcol += span
```

### 5.2 中文字体设置（建议：公共 `set_fonts`）
```python
def set_ea(style_or_run, ea):
    rPr = style_or_run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts'); rPr.insert(0, rFonts)
    rFonts.set(qn('w:eastAsia'), ea)
```

### 5.3 页脚自动页码字段（建议：edit.py `add_page_field`）
```python
fld = OxmlElement('w:fldSimple')
fld.set(qn('w:instr'), ' PAGE ')
r = OxmlElement('w:r')
rPr = OxmlElement('w:rPr')
sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '18'); rPr.append(sz)
r.append(rPr)
t = OxmlElement('w:t'); t.text = '1'; r.append(t)
fld.append(r)
p._p.append(fld)   # p 为页脚段落
```

### 5.4 中文首行缩进 2 字符（建议：edit.py 段落操作）
```python
def first_line_chars(p, chars=200, twips=480):
    pPr = p._p.get_or_add_pPr()
    ind = pPr.get_or_add_ind()
    ind.set(qn('w:firstLineChars'), str(chars))
    ind.set(qn('w:firstLine'), str(twips))
```

### 5.5 文本溢出页边距检查（建议：check_pdf.py `--bbox-margin`）
```bash
pdftotext -bbox report.pdf -   # 输出每页文本包围盒
# 逐页比较 maxX > 页面宽-右边距 或 maxY > 页高-下边距 → 判溢出
```

### 5.6 空白页墨迹检测（建议：render_review.py 增强）
```python
from PIL import Image
im = Image.open(png).convert('L')
px = list(im.getdata())
ink = sum(1 for v in px if v < 200) / len(px)  # ink < 阈值 → 判空白
```

---

## 6. 风险与遗留事项

1. **分节方向在 Word 中的实际表现**：沙箱仅有 LibreOffice，`orient=landscape` + 纵向尺寸在 Word 中是否旋转未实机验证，建议在 Word 中做一次兼容性确认后固化到文档。
2. **check_pdf.py 误报的完整修复方案**：`--expect-text` 空白归一化是立即可做的最小修复；pypdf 对 CJK 标点的乱序噪声建议加一条针对性的回归用例。
3. **嵌套表格的 tblGrid**：本次嵌套表在 LibreOffice 渲染正常，但 `fix_table_layout` 对更深层嵌套（3 层以上）未验证，建议补用例。
4. **目录页码回填**：仅一次证据，先作为 SOP 流程沉淀（👀 继续观察），不新增原子能力，避免过度设计。

---

## 7. 一句话结论

> 下一版本（v0.2）的三大核心投入：**① inspect.py 增加 --deep（先"深"再动手）；② 补齐表格布局 / 页眉页脚页码 / 中文字体 / 分节方向四块 python-docx 通用原子能力；③ check_pdf.py 文本归一化匹配 + 边距溢出断言，并在 SKILL.md 补全命令速查与 format.py 边界。** 全部候选均有本次真实失败/手写证据，按理念过滤后均为通用能力；配色、内容、沙箱网络问题已排除，不进入 Skill。
