# 架构与运行时

> 对应核心 Skill：`open-office-skill 2.1.0`

## 1. 仓库层与 Skill 层

仓库采用两层结构：

```text
Repository
├── bin/                 # 仓库维护/发布工具
├── references/          # 仓库级文档
└── skills/
    └── open-office-skill/
        ├── SKILL.md
        ├── auto/
        ├── wheels/
        ├── scripts/
        ├── examples/
        └── ...
```

`skills/open-office-skill/` 是独立发布单元；仓库层只负责组织、说明和打包。

## 2. 初始化模型

核心入口：

```bash
cd skills/open-office-skill
python3 auto/init.py
```

初始化器主要流程：

1. 检测 CPU 架构；
2. 解析并检查 `requirements.txt`；
3. 缺失时优先从 `wheels/any` 与 `wheels/<arch>` 离线安装；
4. 本地 wheel 不满足时自动回退 PyPI；
5. 检查系统级命令；
6. 生成初始化报告；
7. 尝试生成 `office-python` / `office-run` 启动器；
8. 成功后写入 ready 缓存。

## 3. 便捷启动器（2.1.0）

初始化器尝试写入：

```text
$HOME/.local/bin/office-python
$HOME/.local/bin/office-run
```

使用前：

```bash
export PATH="$HOME/.local/bin:$PATH"
```

启动器会把 Skill Python runtime 注入 `PYTHONPATH`，从而让 Agent 直接执行：

```bash
office-run scripts/docx/create.py spec.json out.docx
```

若 `$HOME/.local/bin` 不可写，初始化过程不会因此失败，调用方仍可根据初始化报告或 runtime probe 使用等效 `PYTHONPATH`。

## 4. Runtime Probe（2.1.0）

```bash
office-run scripts/common/runtime_probe.py
```

探查逻辑以动态发现为原则，输出包括：

- `skill_root`；
- `detected_runtime`；
- 启动器路径；
- 四类 Office Python 库健康度；
- 推荐 `PYTHONPATH`。

这避免了将 `/home/sandbox` 等某个具体环境绝对路径写入调用 SOP。

## 5. 一键 Smoke（2.1.0）

```bash
office-run scripts/common/smoke.py
```

冒烟程序在临时目录完成 DOCX / PPTX / XLSX / PDF 创建与读回，返回 JSON；exit code `0` 代表四格式全部通过。

因此 Agent 的标准进入工作场景流程变成：

```text
init.py
  ↓
export PATH
  ↓
smoke.py
  ↓
开始文档任务
```

## 6. Ready Cache（2.1.0）

成功初始化后写入：

```text
$HOME/.sandbox-agent/runtime/open-office-skill/.ready.json
```

缓存失效键包括：

- `requirements.txt` 哈希；
- CPU 架构；
- runtime 目录状态；
- 缓存内容有效性。

命中时可跳过重复逐包检查。需要强制完整重验：

```bash
python3 auto/init.py --force-check
```

根据 2.1.0 交付验证，二次 init 缓存命中实测约 `0.22s`，相比旧版约 `4.1s` 显著降低重复使用等待。

## 7. Python 依赖与多架构

当前 Skill 锁定 Python 3.11 依赖，并将 wheel 分成：

```text
wheels/any/      # 纯 Python，跨架构
wheels/amd64/    # Linux x86_64 平台 wheel
wheels/arm64/    # Linux aarch64 平台 wheel
```

主要平台相关依赖包括 `lxml`、`Pillow`、`charset-normalizer`。

当前 bundled wheel 面向 Linux manylinux + Python 3.11；macOS、Windows 或不同 Python ABI 不应直接复用这些平台 wheel。

## 8. 系统级运行时

以下能力由宿主机/沙箱镜像提供，而不是 Skill 内部通过 apt/sudo 安装：

- Pandoc；
- LibreOffice Headless；
- Poppler utilities；
- Noto CJK / Liberation 等字体。

Skill 初始化器以普通用户权限工作，不应依赖修改系统目录。

## 9. 可移植性原则

2.1.0 继续遵循：

1. runtime、启动器、报告目录基于 `$HOME` 动态推导；
2. 不在 Skill SOP 中固定 `/home/sandbox` 等绝对路径；
3. 启动器与 ready cache 在目标环境安装时生成；
4. requirements、架构或 runtime 状态变化时缓存自动失效；
5. bundled wheels 与联网 fallback 并存。
