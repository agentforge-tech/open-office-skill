# Skill 打包与发布

## 1. 打包目标

`skills/` 下每一个一级文件夹都被视为一个独立 Skill 发布单元。仓库提供：

```bash
python3 bin/package_skills.py
```

自动将它们分别打包为 ZIP。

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
    ├── auto/
    ├── scripts/
    ├── wheels/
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

## 4. GitHub 发布建议

建议仓库维护方式：

1. 修改 Skill 或项目文档；
2. 运行 Skill 自身测试；
3. 执行 `python3 bin/package_skills.py --force`；
4. 检查 ZIP 顶层目录和关键文件；
5. 创建 Git tag；
6. 将生成 ZIP 附加到 GitHub Release。

后续可通过 GitHub Actions 自动执行测试、打包和 Release Artifact 上传。

## 5. 打包脚本约束

脚本默认排除：

- `.git`；
- `__pycache__`；
- `.pytest_cache`；
- `.DS_Store`；
- `*.pyc`。

除此以外保持 Skill 内容与目录结构不变。
