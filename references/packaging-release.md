# 打包与发布

> 当前版本：0.1.3

## 打包 Skill

```bash
python3 bin/package_skills.py --force
```

默认扫描 `skills/` 下一级目录并生成同名 ZIP。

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
git tag v0.1.3
git push origin v0.1.3
```

## 下一版本迭代初始化

```bash
python3 bin/start_iteration.py
```

该脚本只创建 `docs/iterations/` 仓库级记录，不向 `skills/` 写入迭代文档。
