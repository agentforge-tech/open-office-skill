# 打包与发布

> 当前版本：0.1.4

## 打包 Skill

```bash
python3 bin/package_skills.py --force
```

默认扫描 `skills/` 下一级目录，并在 **`skills/`** 下生成同名 ZIP（即 `skills/open-office-skill.zip`），方便用户一键下载整包。可用 `--output-dir <目录>` 指定其他输出位置。

## 发布前检查

1. `VERSION` 与 `skills/open-office-skill/VERSION` 一致；
2. README badge / 当前版本一致；
3. `CHANGELOG.md` 有当前版本；
4. `docs/iterations/<version>/retrospective.md` 与 `docs/iterations/<version>/<version>.md` 已新增；
5. Skill 测试通过；
6. `bin/package_skills.py` 可生成合法 ZIP；
7. `unzip -t` 通过；
8. 第三方 notices 未被删除。

## Git tag

当前版本建议使用：

```bash
git tag v0.1.4
git push origin v0.1.4
```

## 下一版本迭代初始化

```bash
python3 bin/start_iteration.py
```

该脚本只创建 `docs/iterations/` 仓库级记录，不向 `skills/` 写入迭代文档。
