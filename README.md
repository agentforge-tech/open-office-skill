# open-office-skill

> 让 AI Agent 像熟练办公人员一样操作 Office：**理解任务与材料 → 选择场景方法 → 组合精细原子能力 → 质量验证 → 交付可直接使用的文件。**

[中文](README.md) | [English](README.en.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.1.6-blue.svg)](VERSION)
[![Format](https://img.shields.io/badge/Word%20%7C%20Excel%20%7C%20PPT%20%7C%20PDF-blue.svg)](skills/open-office-skill/)

一个面向 AI Agent / Sandbox 的**开源 Office 精细操作 Skill**。不是模板生成器，而是「**场景 SOP + 原子能力 + 质量闭环**」三层能力体系，覆盖 Word / Excel / PowerPoint / PDF 的真实办公任务。

---

## 🎯 它解决什么问题

- 传统方案要么只有粗粒度“生成文件”，要么把业务场景写死成模板/固定 Workflow。
- `open-office-skill` 让 Agent 真正**在已有文件上工作**：读懂结构，做局部精细修改；从材料生成文档与演示；从数据得出结论；跨格式重构；并**对最终交付负责**（四级质量契约 + 精确返修）。

**核心价值：精细、可控、可验证。** 修改只动该动的地方，交付前用机器断言 + 真实渲染验收。

## ✨ 核心亮点

- **精细原子能力不缺失** —— 段落 / Run / 表格 / 单元格 / 公式 / Sheet / Shape / 图片 / 位置尺寸 / 图表 / PDF 页面均可精细操作。
- **支持插入 Word 批注** —— 不修改正文即可把评审意见挂到段落或具体词句（`docx/comment.py`），是文档批改/评审的标准做法。
- **场景 SOP 来自真实案例** —— 去行业化、去模板化，只沉淀可复用的**工作方法**。
- **少量 SOP 覆盖大量场景** —— 优先 `1 个主 SOP + 最少辅助 SOP + 原子能力`，不按业务名称无限新增 Workflow。
- **局部修改优先（Minimal Change）** —— 先定位再 Patch，不默认整份重建。
- **质量是独立阶段** —— Content / Data / Structure / Visual 四级契约，**保存成功 ≠ 任务成功**。
- **Edit/Convert 可验保真** —— 用 `compare_docs.py` 对比前后内容，防止误改。
- **离线优先 + 三端内置依赖** —— `wheels/` 按 wheel 平台标签分目录：`any`（纯 Python）、`macos-arm64`、`macos-universal2`（Intel + Apple Silicon 共用一份）、`macos-x86_64`、`win-amd64`（共约 38 MB，控制在 100 MB 预算内），**Python 3.12 + macOS/Windows 可完全离线安装**；其它版本自动走在线安装。
- **环境自检与引导** —— `--tool quickstart` 一条命令给出当前状态下「最小可执行步骤」；初始化器会自动挑选本机可用解释器、按需降级，无需用户判断。
- **跨平台开箱即用** —— 解释器 ABI 隔离、Windows `.cmd` / POSIX `.sh` 启动器、LibreOffice `file://` URI 跨平台修正、`soffice`/Pandoc/Poppler 自动探测（含 macOS `.app` 与 Windows `Program Files`），缺工具时只降级不阻断。

---

## ⬇️ 一键下载安装（推荐）

一行命令直接从仓库下载打包好的 Skill（`curl` 直接从 GitHub 原始文件映射下载）：

```bash
curl -fsSL -o ags-open-office-skill.zip \
  https://raw.githubusercontent.com/agentforge-tech/open-office-skill/master/skills/ags-ags-open-office-skill.zip

unzip ags-open-office-skill.zip -d "<你的 Agent/Sandbox Skills 目录>"
```

- 该 URL 直接映射仓库中的 `skills/ags-ags-open-office-skill.zip`（默认分支 `master`），一行命令即可下载安装。
- 也可从仓库的 `skills/ags-ags-open-office-skill.zip` 或 Releases 直接下载；该 zip 已纳入版本管理。

**从源码一键打包（可选）**

```bash
git clone https://github.com/agentforge-tech/open-office-skill.git
cd ags-open-office-skill
python3 bin/package_skills.py --force     # 产物：skills/ags-ags-open-office-skill.zip
```

## 🚀 快速开始（初始化 + 冒烟）

**推荐 Python 3.12** —— 内置离线依赖包按 3.12 打包，可完全离线安装。
3.10/3.11/3.13+ 也能用（走在线安装，约 7 秒）；低于 3.10 不支持。

### macOS / Linux

```bash
cd skills/ags-open-office-skill
sh auto/bootstrap.sh                    # 一键引导：缺 Python 时自动下载便携 3.12（离线 wheel 优先）
# 或本机已有 Python 3.10+：
python3 auto/init.py                    # 离线优先，内置 macOS/Windows/Linux wheel
export PATH="$HOME/.local/bin:$PATH"
office-run scripts/common/smoke.py      # 四格式冒烟
```

### Windows

```bat
cd skills\open-office-skill
auto\bootstrap.cmd                                    :: 双击或 cmd 运行，缺 Python 也能用
:: 等价于：powershell -ExecutionPolicy Bypass -File auto\bootstrap.ps1
set "PATH=%USERPROFILE%\AppData\Local\open-office-skill\bin;%PATH%"
office-python scripts\common\smoke.py
```

`bootstrap.cmd` / `bootstrap.ps1` 会：优先复用本机 Python 3.10+（`py` 启动器 / PATH / 官方安装目录兜底）；
找不到就从 npmmirror（失败回退 GitHub）下载 python-build-standalone 便携 Python 3.12，解压即用、无需管理员权限；
随后调用 `auto/init.py` 安装依赖（内置离线 wheel 优先，缺失走国内 pip 镜像）并生成 `office-python.cmd` / `office-run.cmd`。
透传初始化器参数：`auto\bootstrap.cmd --force-online`、`--check-only`。

初始化器会：按**解释器 ABI 隔离 runtime**（避免多版本 Python 混装导致 `lxml` 导入失败）、
生成跨平台启动器（POSIX `.sh` / Windows `.cmd`）、并做**能力分级**——只缺转换或渲染工具时
标记 `CORE_READY`，四件套读写照常可用，不会被连带阻断。

## 🖥️ 统一 CLI（推荐用法）

所有能力通过一个入口调用，`--tool` 选工具，`--params` 传 JSON，输出固定
`{"ok": true, "tool": "...", "data": {...}, "error": null}`：

```bash
# 环境体检
office-python scripts/cli/office_cli.py --tool doctor --params '{}' --pretty

# 查看全部 33 个工具
office-python scripts/cli/office_cli.py --tool list_tools --params '{}'

# Word：创建 → 深度检查 → 精细编辑
office-python scripts/cli/office_cli.py --tool docx_create  --params '{"spec":{"content":[{"type":"heading","level":1,"text":"报告"},{"type":"paragraph","text":"正文"}]},"output":"a.docx"}'
office-python scripts/cli/office_cli.py --tool docx_inspect --params '{"input":"a.docx","deep":true}'
office-python scripts/cli/office_cli.py --tool docx_edit    --params '{"input":"a.docx","operations":[{"op":"append_paragraph","text":"追加"}],"output":"b.docx"}'

# Excel：公式写入 → 数据画像 → 报表格式化
office-python scripts/cli/office_cli.py --tool xlsx_edit    --params '{"input":"a.xlsx","operations":[{"op":"set_formula","cell":"C2","formula":"=A2+B2"}],"output":"b.xlsx"}'
office-python scripts/cli/office_cli.py --tool xlsx_analyze --params '{"input":"a.xlsx"}'

# PPT：结构审计 → 文字编辑
office-python scripts/cli/office_cli.py --tool pptx_audit   --params '{"input":"a.pptx","safe_margin_ratio":0.02}'
office-python scripts/cli/office_cli.py --tool pptx_edit    --params '{"input":"a.pptx","operations":[{"op":"set_text","slide":0,"shape":0,"text":"新标题"}],"output":"b.pptx"}'

# PDF：水印页码 → 合并 → 断言
office-python scripts/cli/office_cli.py --tool pdf_stamp   --params '{"input":"a.pdf","output":"b.pdf","page_numbers":true,"watermark":"内部资料"}'
office-python scripts/cli/office_cli.py --tool check_pdf   --params '{"input":"b.pdf","no_blank":true}'

# 转换与交付验证
office-python scripts/cli/office_cli.py --tool convert_office --params '{"input":"a.docx","to":"pdf","outdir":"out/"}'
office-python scripts/cli/office_cli.py --tool verify         --params '{"input":"a.docx","expect_text":"关键结论"}'
```

完整命令清单、必填参数与选型要点见
[`skills/ags-open-office-skill/SKILL.md`](skills/open-office-skill/SKILL.md)。

## 🧪 四件套标准测试集

`docs/测试集/` 提供 30 项端到端用例，覆盖四个 tab 的创建、检查、编辑、转换与质量验证：

```bash
cd docs/测试集
office-python run_suite.py            # 全部
office-python run_suite.py --tab pptx # 单个 tab
```

用例区分 `PASS / FAIL / SKIP / BLOCKED`，缺系统工具时记为 SKIP 而非 FAIL，并带**内容级断言**
（读回单元格公式、检查批注部件、校验形状文本），避免“文件生成了但内容没写对”被误判为通过。

---

## 📦 能力覆盖（按文件类型）

| 类型 | 覆盖能力 |
|---|---|
| **DOCX** | 创建 · 深度检查（Run / 编号 / 分节 / 页眉页脚 / 表格）· 角色重映射 · 精细编辑 · 全局格式化 · 文本替换 · **插入批注** |
| **XLSX** | 创建 · 检查 · 通用分析画像 · 精细编辑（值/公式/区域/行列/合并/样式/冻结/筛选/图表）· 报表格式化 |
| **PPTX** | 原语创建（textbox / rect / image / table / chart）· 检查 · 精细编辑 · 字体规范化 · 结构布局审计 |
| **PDF** | 创建 · 检查 · 合并 · 拆分 · 水印 / 页码 |
| **转换 / 渲染** | Pandoc 语义转换 · LibreOffice 保真转换（冲突安全）· PDF → PNG 渲染 · 渲染边界审计 |
| **质量** | 内容保真比较 · 布局一致性审计 · 渲染复核与缓存 · 交付验证 · 精确局部返修 |

## 🗂️ 支持的场景（应用场景 SOP）

按**真实工作方法**路由，而不是按扩展名。每个场景对应一个 SOP；「文件类型操作」与「跨类型应用场景」分层摆放。

| 你的意图 | 主 SOP | 常用辅助 SOP |
|---|---|---|
| 分析表格数据、发现规律、产出结论/报告 | `scenario/数据分析与报告.md` | 从材料创作文档 / 从分析制作演示 / 质量 |
| 清洗、规范、校验或整理工作簿 | `xlsx/表格清洗与规范化.md` | 质量 / 格式转换 |
| 从材料创建新的 Word 报告/方案/总结 | `scenario/从材料创作文档.md` | 多源材料整合 / 质量 |
| 润色、改版式、批注审阅已有 Word | `docx/文档审阅与润色.md` | 质量 |
| 从分析/报告/笔记/PDF 制作 PPT 汇报 | `scenario/从分析制作演示.md` | 多源材料整合 / 质量 |
| 重构叙事、局部美化已有 PPT | `pptx/演示重构与美化.md` | 质量 |
| 多个 Office/PDF/图片整合为一份交付物 | `scenario/多源材料整合.md` | 从材料创作文档 / 从分析制作演示 / 质量 |
| Office↔PDF、合并拆分、水印、最终交付 | `pdf/格式转换与交付.md` | 质量 |
| 任意正式交付的最终质量门 | `_meta/质量检查与局部返修.md`（辅助 SOP） | — |

**SOP 目录结构**

```text
references/sop/
├── docx/ xlsx/ pptx/ pdf/   # 文件类型：README.md（类型路由）+ 精细操作指南.md（核心操作）+ <场景>.md
├── scenario/                # 跨类型应用场景 SOP（为某个目的怎么组织工作）
└── _meta/                   # 统一执行协议 / 质量 Gate / Skill 反馈
```

**三层路由**：`SKILL.md` → `references/sop/README.md`（总路由）→ 类型 `README.md`（再分「精细操作指南 / 场景 SOP」）或 `scenario/` / `_meta/`。核心工具操作与场景工作流**分文件维护**，Agent 可逐层快速定位。

---

## 🧩 环境适配与内置依赖

- **离线优先** —— `python3 auto/init.py` 无需联网即可装好依赖，适合沙箱 / 内网 / 无网 CI。
- **内置多架构 wheels** —— 仓库自带 `wheels/`，无需外部源：
  - `wheels/any/` —— 纯 Python 依赖（python-docx、python-pptx、openpyxl、XlsxWriter、pypdf、reportlab、typing_extensions、et_xmlfile）；
  - `wheels/amd64/`、`wheels/arm64/` —— 针对 x86_64 / aarch64（manylinux）的二进制依赖（lxml、Pillow、charset-normalizer）。
- **多架构自适应** —— 初始化器按当前架构与 `requirements.txt` 哈希选择依赖并写入 ready 缓存；完整重验依赖用 `--force-check`。
- **系统能力探测** —— `scripts/common/runtime_probe.py` 报告 LibreOffice / Pandoc / Poppler / qpdf / Tesseract 等系统工具能力与降级模式（只报告，不越界安装系统包）。

## 🧭 工作原理

```text
理解 → 组织 → 操作 → 验证 → 交付              # 面向人
Understand → Inspect → Classify → Plan → Execute → Validate → Deliver   # 面向 Agent
```

**六类 Task Model（路由语言，不是固定模板）**：`Generate / Edit / Analyze / Transform / Convert / Workflow`。

**四条核心原则**：Read Before Write · Minimal Change · Evidence First · Transform ≠ Convert。

**组合流程**

```text
真实任务 → Task Model 分类 → 1 主 Scenario SOP + 最少辅助 SOP
        → Atomic Office Engine（DOCX / XLSX / PPTX / PDF / Convert）
        → Content / Data / Structure / Visual 验证 → Local Repair → Deliver
```

## ✅ 质量契约

正式交付按任务需要验证，闭环为 `执行 → 验证 → 局部返修 → 验证 → 交付`：

- **Content** —— 内容、事实、关键文本、名称、日期、结论；
- **Data** —— 数值、公式、汇总、单位、图表数据源与口径；
- **Structure** —— 文件内部结构、Sheet/Section/Slide/Page 与引用关系；
- **Visual** —— 真实渲染后的溢出、重叠、乱码、分页、可读性与图片变形。

跨文件任务维护统一 **Shared Facts**，让 Word/PPT/PDF 从同一事实层派生，避免数值/结论漂移。

## 🏗️ 仓库结构

```text
open-office-skill/
├── README.md / README.en.md
├── CHANGELOG.md / CHANGELOG.zh-CN.md
├── VERSION                         # 0.1.6
├── githooks/                       # pre-commit / pre-push：自动打包 Skill zip
├── bin/package_skills.py           # 打包脚本 → skills/ags-ags-open-office-skill.zip
├── docs/                           # 研究 / 设计 / 版本 / 迭代记录（仅仓库级）
└── skills/ags-open-office-skill/       # Agent 运行时 Skill（不含迭代记录）
    ├── SKILL.md                    # 总入口与路由表
    ├── auto/  scripts/  examples/  test/  wheels/
    └── references/sop/             # docx/ xlsx/ pptx/ pdf/ + scenario/ + _meta/
```

## 🧑💻 开发者：提交即自动打包（Git Hooks）

仓库内置 `githooks/`：commit / push 时自动把 `skills/ags-open-office-skill` 打包到 `skills/ags-ags-open-office-skill.zip`。启用一次即可：

```bash
git config core.hooksPath githooks
```

- `pre-commit`：打包并把 `skills/ags-ags-open-office-skill.zip` 加入本次提交；
- `pre-push`：推送前校验 zip 是否为最新，过期则拒绝推送（先提交再 push）。

也可随时手动打包：

```bash
python3 bin/package_skills.py --force       # 默认输出 skills/ags-ags-open-office-skill.zip
python3 bin/package_skills.py --output-dir <目录> --force
```

---

## 📮 联系与相关链接

- 仓库：[github.com/agentforge-tech/open-office-skill](https://github.com/agentforge-tech/open-office-skill)
- 问题反馈 / 建议：GitHub Issues
- English README：[README.en.md](README.en.md)
- 能力详情与打包发布：[references/项目参考.md](references/项目参考.md)
- 场景路由（运行时）：[skills/ags-open-office-skill/references/sop/README.md](skills/open-office-skill/references/sop/README.md)

## License

MIT License。第三方依赖保持各自上游许可证，详见 Skill 内 `THIRD_PARTY_NOTICES.md`。
