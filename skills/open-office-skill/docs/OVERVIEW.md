# open-office-skill · 交付说明与能力白皮书

> 版本：2.0.0　|　协议：MIT　|　更新日期：2026-08-22
> 目录名：`open-office-skill`（原 `openoffice-skill`，本次更名为 `open-office-skill`）

---

## 目录

1. [项目背景与整体上下文](#1-项目背景与整体上下文)
2. [问题定位：初始化耗时 23s 的根因分析](#2-问题定位初始化耗时-23s-的根因分析)
3. [方案演进与最终决策](#3-方案演进与最终决策)
4. [open-office-skill 最终架构](#4-open-office-skill-最终架构)
5. [自适应初始化器（auto/init.py）设计](#5-自适应初始化器-autoinitpy-设计)
6. [当前 Office 能力清单](#6-当前-office-能力清单)
7. [目录结构说明](#7-目录结构说明)
8. [平台与架构支持矩阵](#8-平台与架构支持矩阵)
9. [性能实测数据](#9-性能实测数据)
10. [扩展指南](#10-扩展指南)
11. [测试与质量保障](#11-测试与质量保障)
12. [协议与合规](#12-协议与合规)

---

## 1. 项目背景与整体上下文

本次工作源于一次典型的「数据分析 → 可视化 → 基础设施优化」的完整任务链，最终沉淀为一个**开箱即用的 Office 文档处理 Skill 包**。整体脉络如下：

### 1.1 第一阶段：Excel 数据分析（触发点）

- 输入：`excel_large_test_dataset.xlsx`（1.2 MB，5 个工作表：说明 / 订单明细_5000 / 用户主数据_1200 / 产品数据_300 / 脏数据_300，共 6,800 行）。
- 产出：`数据分析报告.xlsx`（6 个 Sheet + 8 张图表）与一个可视化数据看板页面。
- 此阶段首次调用了 openoffice-skill 的初始化脚本，暴露了初始化的性能问题（见第 2 节）。

### 1.2 第二阶段：初始化耗时排查

- 现象：`python3 auto/init.py` 首次运行耗时 **23 秒**，其中约 19 秒（81%）消耗在 pip 联网安装 11 个 Python 包。
- 结论：这是**首次冷启动成本**——runtime 目录为空时需从 PyPI 下载约 15 MB wheel（含 lxml 5 MB、Pillow 6 MB 两个大体积原生扩展），加上 `--no-cache-dir` 与逐包子进程校验。
- 二次运行仅需 4.09 秒（纯校验），证明问题本质是「首次安装」，而非每次开销。

### 1.3 第三阶段：安装策略讨论与决策

围绕「依赖应该打进镜像还是放进 skills」，经历了多轮论证（详见第 3 节），最终决策为：

> **依赖 wheel 全部随 Skill 分发（放 skills），初始化器采用「本地离线优先 + PyPI 联网兜底」的自适应策略，镜像层不做 Python 依赖预装。**

该决策同时满足：
- 断网/内网环境可用（离线 wheel）；
- 多架构支持（amd64 / arm64 / 未来新架构）；
- 版本锁定（requirements.txt 单一真源）；
- 首次初始化耗时从 23s 降至约 7s。

### 1.4 第四阶段：完整 Skill 包交付（本次）

- 将上述能力整合进 Skill 本体，更名为 **open-office-skill**；
- 修复了 Skill 原有脚本中的若干缺陷（详见 5.4 与 11 节）；
- 打包为**解压即用**的完整 Skill 包，并完成「解压 → 初始化 → 功能冒烟」的端到端验证。

---

## 2. 问题定位：初始化耗时 23s 的根因分析

### 2.1 时间构成（实测）

| 阶段 | 耗时 | 占比 | 说明 |
|---|---|---|---|
| pip 下载+安装 11 个 Python 包 | ~19s | 81% | runtime 为空，联网拉包 |
| soffice --version | ~0.6s | 3% | LibreOffice 启动 |
| pandoc --version | ~0.9s | 4% | |
| Python 子进程逐包校验（11 包 × 2 次） | ~1.5s | 7% | 版本 + import 检查 |
| 其余（pdftoppm/pdfinfo、写报告） | <0.2s | <1% | |

### 2.2 为什么 pip 要 19 秒

- 需要下载 **11 个 wheel 共约 15 MB**：`pillow-12.3.0`（6.3 MB）、`lxml-6.1.1`（5.0 MB）、`reportlab`（2.0 MB）为大头；
- `--no-cache-dir --upgrade --target` 每次重新解析依赖并下载；
- 沙箱到 PyPI 的网络往返有额外延迟。

### 2.3 关键结论

**23s 是首次冷启动的一次性成本**，二次运行仅 4.09s。优化方向就是消除「首次联网安装」——这正是本地 wheel 方案的核心动机。

---

## 3. 方案演进与最终决策

### 3.1 候选方案对比

| 方案 | 首次 init 耗时 | 离线可用 | 体积成本 | 维护成本 | 结论 |
|---|---|---|---|---|---|
| A. 依赖打进 Docker 镜像 | ~4s | ✅ | 镜像 +11MB | 低 | 可行，但与用户「不放镜像」意愿相悖 |
| B. 全部 wheel 放 skills（联网装） | ~20s | ❌ | +15MB | 低 | 仍依赖网络，未解决核心痛点 |
| C. **全部 wheel 放 skills（离线装）+ PyPI 兜底** | **~7s** | ✅ | +26MB | 中 | ✅ 最终采用 |
| D. 只放纯 Python wheel（3.3MB） | 部分离线 | 部分 | +3.3MB | 中 | 实测发现 docx/pptx 强依赖 lxml，不可独立 |

### 3.2 关键实测发现（影响决策）

1. **纯 Python 包并不独立**：`python-docx` 依赖 `lxml`、`python-pptx` 依赖 `lxml + Pillow`、`reportlab` 依赖 `Pillow + charset-normalizer`。真正能纯 Python 独立工作的只有 openpyxl/pypdf/xlsxwriter/et-xmlfile 一组。
2. **架构兼容性**：lxml / Pillow / charset-normalizer 的 wheel 带 `cp311`（Python 3.11）与具体 `manylinux` 平台标签，amd64 与 arm64 的 wheel 文件名不同，**必须按架构隔离存放**。
3. **Pillow 12.3.0 双架构均可用**（amd64 6.9MB / arm64 6.3MB），此前「amd64 无 12.3.0」的判断系测试参数过旧导致的误判。

### 3.3 最终决策

- **镜像层**：不预装 Python 依赖（用户明确不需要）；
- **Skill 内**：`wheels/any`（纯 Python，跨架构）+ `wheels/amd64` + `wheels/arm64`（平台 wheel）；
- **初始化**：本地离线优先，缺失/未知架构/失败时自动回退 PyPI；
- **协议**：MIT。

---

## 4. open-office-skill 最终架构

```
open-office-skill/
├── SKILL.md                 # Skill 元数据（name: open-office-skill, license: MIT）
├── README.md                # 使用说明（含多架构策略）
├── LICENSE                  # MIT License
├── THIRD_PARTY_NOTICES.md   # 第三方依赖声明
├── ORIGIN.md                # 来源与 clean-room 声明
├── VERSION                  # 2.0.0
├── requirements.txt         # 11 个依赖，版本精确锁定（单一真源）
├── auto/
│   ├── init.py              # 自适应初始化器（默认入口）
│   └── init_adaptive.py     # 兼容薄封装（等价调用 init.py）
├── wheels/
│   ├── any/                 # 8 个纯 Python wheel（跨架构通用，~3.4MB）
│   ├── amd64/               # 3 个平台 wheel（x86_64，~12MB）
│   └── arm64/               # 3 个平台 wheel（aarch64，~11MB）
├── scripts/
│   ├── common/runtime.py    # 公共运行时工具
│   ├── docx/  (create/inspect/format/replace)
│   ├── pptx/  (create/inspect/format/audit)
│   ├── xlsx/  (create/inspect/format)
│   ├── pdf/   (create/inspect/merge/split/stamp)
│   ├── convert/ (pandoc_convert/office_convert/render_pdf)
│   └── quality/render_review.py
├── examples/                # JSON 示例（docx/pptx/pdf/xlsx）
├── references/              # Dockerfile.openoffice / 布局规范 / 许可策略
└── test/
    └── test_init_adaptive.py # 单元测试（10 项）
```

---

## 5. 自适应初始化器（auto/init.py）设计

### 5.1 安装策略（三级）

```
第 1 级  架构检测
         platform.machine() → x86_64/amd64 → amd64
                            → aarch64/arm64 → arm64
                            → riscv64/ppc64le/s390x/其他 → 原样或 unknown

第 2 级  本地离线安装（默认，零网络）
         pip install --no-index --find-links <wheels/any> --find-links <wheels/<arch>>
         仅安装缺失的包（版本精确匹配 requirements.txt）

第 3 级  PyPI 联网兜底（自动触发）
         触发条件：本地 wheel 缺失 / 架构 unknown / 离线安装失败 / --force-online
```

### 5.2 CLI 接口

```bash
python3 auto/init.py                 # 默认：自适应（离线优先 + 联网兜底）
python3 auto/init.py --check-only    # 只检查，不安装
python3 auto/init.py --force-online  # 强制走 PyPI（调试用）
python3 auto/init.py --wheels-dir X  # 指定 wheels 目录
python3 auto/init.py --allow-degraded # 系统命令缺失时允许降级返回
```

### 5.3 关键实现要点

- **wheel 分发名解析**：从文件名提取分发名（`name-version-...-platform.whl`），并做 pip 规范化（`_`→`-`、小写），正确处理 `typing_extensions`/`typing-extensions`、`Pillow`/`pillow` 等差异；
- **版本校验**：`importlib.metadata.version` 精确匹配 `requirements.txt`，**版本匹配即视为已安装**（避免 tmpfs noexec 等环境限制导致 import 失败时误判重装）；
- **报告输出**：`~/.sandbox-agent/reports/open-office-skill/init.md`，含 `detected_arch`、`install_mode`（none/offline:xxx/online）、`elapsed_seconds` 等。

### 5.4 顺带修复的 Skill 原有缺陷

| 缺陷 | 现象 | 修复 |
|---|---|---|
| `inspect.py` 遮蔽 Python 内置 `inspect` | openpyxl/pypdf 内部 `import inspect` 被脚本自身目录劫持 → 循环导入崩溃 | 所有 scripts 脚本启动时从 `sys.path` 移除脚本自身目录与 cwd |
| `from __future__` 位置错误 | guard 插到 future 之前导致 SyntaxError | guard 统一放在 future 之后 |
| `typing_extensions` 等包名匹配失败 | 本地 wheel 覆盖判定为 0 | 分发名规范化匹配 |

---

## 6. 当前 Office 能力清单

### 6.1 DOCX（python-docx + lxml）

| 脚本 | 用途 | 用法示例 |
|---|---|---|
| `scripts/docx/create.py` | 按 JSON spec 生成 Word 文档（标题/段落/项目符号/表格/分页） | `python3 scripts/docx/create.py spec.json out.docx` |
| `scripts/docx/inspect.py` | 读取段落/样式/表格结构 | `python3 scripts/docx/inspect.py in.docx` |
| `scripts/docx/format.py` | 版面规范化（字体/行距/页边距/标题层级/表格可读性） | `python3 scripts/docx/format.py in.docx out.docx` |
| `scripts/docx/replace.py` | 文本替换 | `python3 scripts/docx/replace.py in.docx out.docx 旧文本 新文本` |

### 6.2 PPTX（python-pptx）

| 脚本 | 用途 | 用法示例 |
|---|---|---|
| `scripts/pptx/create.py` | 按 JSON spec 生成演示文稿 | `python3 scripts/pptx/create.py spec.json out.pptx` |
| `scripts/pptx/inspect.py` | 检查幻灯片/形状几何 | `python3 scripts/pptx/inspect.py in.pptx` |
| `scripts/pptx/format.py` | 排版规范化（标题/正文层级、边距、对齐、留白） | `python3 scripts/pptx/format.py in.pptx out.pptx` |
| `scripts/pptx/audit.py` | 越界与重叠审计 | `python3 scripts/pptx/audit.py in.pptx` |

### 6.3 XLSX（openpyxl）

| 脚本 | 用途 | 用法示例 |
|---|---|---|
| `scripts/xlsx/create.py` | CSV/JSON 生成工作簿 | `python3 scripts/xlsx/create.py data.json out.xlsx --sheet 表1` |
| `scripts/xlsx/inspect.py` | 检查 Sheet/范围/公式 | `python3 scripts/xlsx/inspect.py in.xlsx --max-rows 20` |
| `scripts/xlsx/format.py` | 报表化排版（冻结表头/筛选/列宽/数字格式/网格线） | `python3 scripts/xlsx/format.py in.xlsx out.xlsx` |

### 6.4 PDF（pypdf + reportlab）

| 脚本 | 用途 | 用法示例 |
|---|---|---|
| `scripts/pdf/create.py` | 按 JSON spec 生成简单 PDF（中文字体 STSong-Light） | `python3 scripts/pdf/create.py spec.json out.pdf` |
| `scripts/pdf/inspect.py` | 提取页数/文本 | `python3 scripts/pdf/inspect.py in.pdf --text-limit 2000` |
| `scripts/pdf/merge.py` | 合并多个 PDF | `python3 scripts/pdf/merge.py out.pdf a.pdf b.pdf` |
| `scripts/pdf/split.py` | 按页拆分 | `python3 scripts/pdf/split.py in.pdf outdir/` |
| `scripts/pdf/stamp.py` | 加水印/页码 | `python3 scripts/pdf/stamp.py in.pdf out.pdf --watermark 机密 --page-numbers` |

### 6.5 转换与渲染（Pandoc + LibreOffice + Poppler）

| 脚本 | 用途 |
|---|---|
| `scripts/convert/pandoc_convert.py` | 文本型格式转换（DOCX/Markdown/HTML/EPUB 等） |
| `scripts/convert/office_convert.py` | LibreOffice headless 保真转换（Office↔PDF 等） |
| `scripts/convert/render_pdf.py` | PDF 页面渲染为 PNG（Poppler pdftoppm） |
| `scripts/quality/render_review.py` | 质量环：编辑 → PDF → PNG → 人工检查 |

### 6.6 系统级依赖（镜像提供，非 Skill 内置）

`pandoc`、`libreoffice-*-nogui`、`poppler-utils`（pdftoppm/pdfinfo）、`qpdf`、`tesseract-ocr`、`fonts-noto-cjk`、`fontconfig`。

---

## 7. 目录结构说明

见第 4 节架构图。关键点：

- `auto/init.py` 为唯一初始化入口，`init_adaptive.py` 为兼容别名；
- `wheels/` 为离线依赖源，**禁止删除**（缺失时自动回退 PyPI，但会退化到联网模式）；
- `scripts/` 所有脚本都内置了「自身目录隔离」保护，可安全地与标准库共存；
- `test/` 单元测试不联网、不实装，可随时运行。

---

## 8. 平台与架构支持矩阵

### 8.1 已内置 wheel

| 包 | 版本 | any | amd64 | arm64 |
|---|---|---|---|---|
| python-docx | 1.2.0 | ✅ | — | — |
| python-pptx | 1.0.2 | ✅ | — | — |
| openpyxl | 3.1.5 | ✅ | — | — |
| pypdf | 5.9.0 | ✅ | — | — |
| reportlab | 4.4.9 | ✅ | — | — |
| typing_extensions | 4.16.0 | ✅ | — | — |
| XlsxWriter | 3.2.9 | ✅ | — | — |
| et_xmlfile | 2.0.0 | ✅ | — | — |
| lxml | 6.1.1 | — | ✅ 5.1MB | ✅ 4.9MB |
| Pillow | 12.3.0 | — | ✅ 6.9MB | ✅ 6.3MB |
| charset-normalizer | 3.4.7 | — | ✅ | ✅ |

> 注：wheel 均为 **cp311（Python 3.11）** 与 **manylinux** 平台标签。Python 版本变化需重新下载平台 wheel（any/ 不受影响）。

### 8.2 架构识别规则

| platform.machine() | 归一化 |
|---|---|
| x86_64 / amd64 | amd64 |
| aarch64 / arm64 | arm64 |
| riscv64 / ppc64le / s390x | 原样（需按目录名放入对应 wheel） |
| 其他 | unknown（直接走 PyPI 兜底） |

---

## 9. 性能实测数据

| 场景 | 耗时 | 说明 |
|---|---|---|
| 原版 init.py 首次（联网） | **23.0s** | 改造前基线 |
| **新 init.py 首次（离线，arm64）** | **6.4~8.5s** | 11 包全本地覆盖，零网络 |
| 二次运行（纯校验） | **4.1s** | 版本全部命中 |
| 单元测试 | 0.01s | 10 项 mock 隔离 |
| 解压后全新 HOME 首次初始化 | **6.87s** | 模拟真实交付场景 |

---

## 10. 扩展指南

### 10.1 新增架构（如 riscv64）

```bash
# 在对应架构的机器/构建环境执行
pip download --only-binary=:all: \
  --platform manylinux_2_28_riscv64 --python-version 311 --implementation cp \
  -r requirements.txt -d wheels/riscv64/
# 平台相关 wheel 放入 wheels/riscv64/，any/ 无需变动
```

### 10.2 Python 版本升级（如 3.12）

```bash
# 重新下载平台相关 wheel（any/ 纯 Python 包通常仍兼容）
pip download --only-binary=:all: \
  --platform manylinux_2_28_aarch64 --python-version 312 --implementation cp \
  lxml==6.1.1 Pillow==12.3.0 charset-normalizer==3.4.7 -d wheels/arm64/
```

> 注意：某些包（如 Pillow）对 Python 版本有 wheel 可用性差异，升级前先验证目标版本是否有对应 wheel；若缺失，init 会自动回退 PyPI。

### 10.3 调整依赖版本

1. 修改 `requirements.txt`（唯一真源）；
2. 按目标架构重新下载 wheel 覆盖 `wheels/any`、`wheels/<arch>`；
3. 重跑 `auto/init.py` 验证。

---

## 11. 测试与质量保障

### 11.1 单元测试（10 项，全绿）

```bash
python3 test/test_init_adaptive.py
```

覆盖：
- 架构检测：7 种已知架构 + 未知 + 大小写；
- wheel 分发名解析与规范化；
- 本地/联网安装命令生成（`--no-index/--find-links` vs 默认）；
- 本地覆盖判定（arm64 不含 amd64 专属包、unknown 只取 any）。

### 11.2 端到端验证（交付前执行）

- ✅ zip 解压到全新目录 → `auto/init.py` 冷启动 6.87s，`mode=offline:arm64`，`status=READY`；
- ✅ 11 个包全部 import 成功；
- ✅ DOCX / PPTX / XLSX / PDF 的 create + inspect（+format/replace/merge/split/stamp）全流程通过；
- ✅ 二次运行纯校验通过；
- ✅ 20 个 CLI 脚本 `--help` 冒烟全部通过。

### 11.3 已知限制

- wheel 为 cp311/manylinux，**不适用于 macOS / Windows / 非 manylinux Linux**（容器内 Linux 场景无影响）；
- `lxml`/`Pillow` 等原生扩展在 **tmpfs（noexec）** 目录下可能无法加载 `.so`——runtime 应位于可执行分区（如 `/home/sandbox`），init 已对此做了容错（不误判重装）；
- 不执行宏、不保留 SmartArt/复杂动画等高级 Office 特性（忠实度敏感场景需人工复核）。

---

## 12. 协议与合规

- **Skill 本体**：MIT License（见 `LICENSE`），clean-room 原创代码；
- **第三方 Python 包**：python-docx / python-pptx / openpyxl / pypdf / reportlab / Pillow / lxml 等各自遵循其开源协议（详见 `THIRD_PARTY_NOTICES.md`），以 wheel 形式随包分发、不重新授权；
- **系统命令**：pandoc / LibreOffice / Poppler / Tesseract 由镜像提供，遵循各自许可。

---

*本文档与 open-office-skill 2.0.0 同步交付。*
