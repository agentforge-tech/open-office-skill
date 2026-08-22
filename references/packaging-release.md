# Skill 打包与发布

## 1. 打包目标

`skills/` 下每一个一级文件夹都被视为一个独立 Skill 发布单元。仓库提供：

```bash
python3 bin/package_skills.py
```

自动将它们分别打包为 ZIP。

当前仓库核心 Skill 版本为 `2.1.0`。

## 2. 默认行为

在仓库根目录执行：

```bash
python3 bin/package_skills.py
```

当前会生成：

```text
open-office-skill.zip
```

ZIP 结构：

```text
open-office-skill.zip
└── open-office-skill/
    ├── SKILL.md
    ├── VERSION
    ├── auto/
    ├── scripts/
    ├── wheels/
    ├── test/
    └── ...
```

保留 Skill 顶层目录，便于解压后直接使用或上传到 Skill 管理系统。

## 3. 常用命令

```bash
# 打包全部 Skill
python3 bin/package_skills.py

# 只打包一个 Skill
python3 bin/package_skills.py open-office-skill

# 输出到 dist
python3 bin/package_skills.py --output-dir ./dist

# 覆盖旧包
python3 bin/package_skills.py --force
```

输出路径相对于**命令执行时的当前目录**解析，脚本本身始终从仓库根目录定位 `skills/`。

## 4. 发布前验收建议

对于“用户提供最新版 Skill，本仓库仅负责整合”的场景，建议执行：

1. 解压用户提供的最新 Skill ZIP；
2. 用 SHA-256 对比 `skills/<skill-name>/` 与原 ZIP 的所有文件；
3. 确认文件数量与相对路径完全一致；
4. 运行 Skill 自带单元测试；
5. 在临时 HOME 执行 `auto/init.py`；
6. 使用 `office-run scripts/common/smoke.py` 做四格式验证；
7. 执行仓库 `bin/package_skills.py`；
8. 对生成 ZIP 做完整性检查；
9. 再次对比打包 ZIP 与仓库 Skill 的文件哈希。

这样可以同时保证“Skill 内容没被仓库集成修改”和“仓库确实可以重新分发最新 Skill”。

## 5. GitHub Release 建议

推荐流程：

1. 更新 `skills/` 下目标 Skill；
2. 更新根 `VERSION`、`CHANGELOG.md` 与 `references/releases/<version>.md`；
3. 完成测试与 SHA-256 完整性验收；
4. 执行 `python3 bin/package_skills.py --force`；
5. 创建 Git tag，例如 `v2.1.0`；
6. 将生成的 `open-office-skill.zip` 附加到 GitHub Release；
7. Release Notes 链接到 `references/releases/2.1.0.md`。

后续可通过 GitHub Actions 自动执行测试、打包和 Release Artifact 上传。

## 6. 打包脚本约束

脚本默认排除：

- `.git`；
- `__pycache__`；
- `.pytest_cache`；
- `.DS_Store`；
- `*.pyc`。

除此以外保持 Skill 内容与目录结构不变。
