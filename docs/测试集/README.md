# open-office-skill 四件套标准测试集

针对 DOCX / XLSX / PPTX / PDF 四个 tab 的标准用例集，通过**统一 CLI**（`--tool` / `--params`）端到端验证真实办公能力，而不是直接调用底层脚本。

## 快速开始

```bash
cd docs/测试集

# 全部四件套（推荐）
office-python run_suite.py

# 单个 tab
office-python run_suite.py --tab docx
office-python run_suite.py --tab xlsx
office-python run_suite.py --tab pptx
office-python run_suite.py --tab pdf

# 指定产物目录与 JSON 报告
office-python run_suite.py --out /tmp/office-suite --json-report /tmp/office-suite/report.json

# 按用例 id 过滤
office-python run_suite.py --filter conv-
```

`office-python` 由 `auto/init.py` 生成；若未生成，等价写法是
`PYTHONPATH=<runtime> python3 run_suite.py`。

## 用例分布

| Tab | 覆盖链路 | 用例数 |
|---|---|---|
| 📄 DOCX | 创建 → 深度检查 → 编辑 → 替换 → 格式化 → 角色重映射 → 批注 → 排版一致性 | 8 |
| 📊 XLSX | 创建 → 检查 → 数据画像 → 公式编辑 → 报表格式化 | 5 |
| 📽 PPTX | 创建 → 检查 → 结构审计 → 文字编辑 → 字体规范化 | 5 |
| 📕 PDF | 创建 → 检查 → 水印页码 → 合并 → 拆分 → 交付断言 | 6 |
| 🔄 转换 | DOCX/PPTX/XLSX→PDF、防覆盖、Pandoc → Markdown | 5 |
| ✅ 质量 | 交付验证（verify）×2、内容保真比较 | 3 |

## 结果语义

执行器区分四种状态，避免把环境问题误报成功能故障：

| 状态 | 含义 | 处理建议 |
|---|---|---|
| ✅ PASS | 工具返回成功 **且** 内容断言通过 | — |
| ❌ FAIL | 工具失败或内容不符合预期 | 看 `problems` 定位 |
| ⏭ SKIP | 缺少系统工具（soffice / pandoc / pdftoppm） | 按提示安装后重跑 |
| ⛔ BLOCKED | 前置用例未通过 | 先修前置 |

> **为什么需要 SKIP 而不是 FAIL**：四件套的 Python 读写只依赖 pip 包，转换与渲染才依赖
> 系统工具。缺少 Poppler 时 `verify` 无法渲染，但 DOCX/XLSX/PPTX/PDF 的创建与编辑依然可用，
> 应如实反映为「能力降级」。

## 断言分两层

只断言「退出码为 0」会漏掉真实缺陷——文件生成了，但公式没写进去、批注没插进去、文字没改成功。因此每个关键用例都有**内容级断言**：

| 断言类型 | 校验内容 |
|---|---|
| `xlsx_cell` | 读回指定单元格，值必须精确等于期望（含公式文本） |
| `docx_has_comments` | DOCX 内必须存在 comments 部件 |
| `docx_text` | 正文必须包含指定文本 |
| `pptx_shape_text` | 指定 slide/shape 的文本必须包含指定片段 |
| `pdf_pages` | 页数必须精确匹配 |

负向自检（验证断言本身有效）：

```bash
# 把期望值改成错误值，应当 FAIL 并打印实际值
# 输出示例：
#   - finance-edited.xlsx:E2 expected '=WRONG_FORMULA()' got '=IFERROR(D2/B2,"")'
```

## 文件说明

```text
docs/测试集/
├── cases.json      # 用例定义（tab / tool / params / expect / depends_on / needs）
├── run_suite.py    # 执行器
└── README.md       # 本文件
```

### 用例字段

| 字段 | 说明 |
|---|---|
| `id` | 唯一标识，命名 `<tab>-<序号>-<动作>` |
| `tab` | 归属 tab（`docx` / `xlsx` / `pptx` / `pdf`） |
| `tool` | 统一 CLI 的工具名 |
| `params` | 传给工具的 JSON 参数，`{out}` 会替换为产物目录 |
| `expect.ok` | 期望工具成功与否 |
| `expect.files` | 必须存在的产物（相对 `{out}`） |
| `expect.verify` | 内容级断言列表 |
| `depends_on` | 前置用例 id，保证执行顺序 |
| `needs` | 需要的系统工具，缺失则 SKIP |

## 环境要求

- Python **3.10+**（`Pillow 12.x` 要求，`auto/init.py` 会明确拒绝更低版本）
- 四件套读写：仅需 pip 依赖（三端均已内置 wheel，可完全离线）
- 格式转换：LibreOffice（`soffice`）
- 渲染与边界审计：Poppler（`pdftoppm` / `pdfinfo`）
- 语义转换：Pandoc

检查当前环境：

```bash
office-python scripts/cli/office_cli.py --tool doctor --params '{}' --pretty
```

## 已知环境限制

- **LibreOffice 生成 PDF 的中文字体嵌入**：在 macOS 上，若 LibreOffice 未配置可用的 CJK
  字体，转换后的 PDF 会以替代字体渲染，`pypdf` 提取出的中文可能乱码。这属于本机字体
  环境问题，不影响 DOCX 文件本身（XML 中 `eastAsia` 字体名正确）。验证转换链路是否通畅时，
  应以“PDF 页数、版式、是否生成成功”为准，而非中文提取字符。
