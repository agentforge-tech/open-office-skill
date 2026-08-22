# 架构与运行时

## 1. 仓库层与 Skill 层

仓库采用“两层结构”：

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

仓库层不侵入 Skill 实现。`skills/open-office-skill/` 是独立发布单元。

## 2. Skill 初始化模型

核心入口：

```bash
cd skills/open-office-skill
python3 auto/init.py
```

初始化器的核心策略：

1. 检测 CPU 架构；
2. 检查 requirements 中的 Python 依赖是否已经满足；
3. 缺失时优先从 `wheels/any` 与 `wheels/<arch>` 离线安装；
4. 本地 wheel 不满足时自动回退 PyPI；
5. 检查系统级命令是否可用并输出初始化报告。

这意味着已满足的 Python 依赖不会被重复安装；也可以通过 `--check-only` 只做环境检查。

## 3. Python 依赖与多架构

当前 Skill 锁定 Python 3.11 依赖，并将 wheel 分成：

```text
wheels/any/      # 纯 Python，跨架构
wheels/amd64/    # Linux x86_64 平台 wheel
wheels/arm64/    # Linux aarch64 平台 wheel
```

主要平台相关依赖包括 `lxml`、`Pillow`、`charset-normalizer`。

当前内置 wheel 主要面向 Linux manylinux + Python 3.11；macOS、Windows 或不同 Python ABI 不应直接复用这些平台 wheel。

## 4. 系统级运行时

以下能力属于宿主机/沙箱镜像提供，而不是 Skill 内部通过 apt/sudo 安装：

- Pandoc：文档格式转换；
- LibreOffice Headless：Office 文件转换与渲染；
- Poppler utilities：PDF 信息读取、页面渲染；
- Noto CJK / Liberation 等字体：中英文文档字体覆盖。

Skill 初始化器以普通用户权限工作，不应依赖修改系统目录。

## 5. 环境模式

### 模式 A：运行时已完整准备

可以先执行：

```bash
python3 auto/init.py --check-only
```

如果检查通过，说明系统命令和 Python 环境已经满足当前 Skill 使用条件。

### 模式 B：系统工具已具备，但 Python 依赖未初始化

直接执行：

```bash
python3 auto/init.py
```

优先使用 bundled wheels，适合内网/断网环境。

### 模式 C：系统级命令缺失

Python 层仍可初始化，但依赖 LibreOffice / Pandoc / Poppler 的能力不可完整使用。系统级依赖应在镜像或宿主机环境中预先提供，而不是由 Skill 使用 sudo/apt 动态修改系统。
