# References

本目录保存 `open-office-skill` **仓库级**设计、维护与版本文档。`skills/open-office-skill/` 为独立 Skill 发布单元，仓库级资料不会覆盖或替代 Skill 自身文档。

| 文档 | 说明 |
| --- | --- |
| [project-background.md](project-background.md) | 项目背景、定位、目标用户与 Agent 使用场景 |
| [capabilities.md](capabilities.md) | 当前 2.1.0 核心 Skill 的 Office、验证与质量能力矩阵 |
| [architecture-runtime.md](architecture-runtime.md) | 初始化、启动器、runtime probe、ready 缓存和多架构策略 |
| [packaging-release.md](packaging-release.md) | `bin/package_skills.py` 使用方式、验收与发布建议 |
| [license-compliance.md](license-compliance.md) | MIT 项目与第三方依赖的合规边界 |
| [project-whitepaper.md](project-whitepaper.md) | 当前 2.1.0 项目白皮书 |
| [github-repository.md](github-repository.md) | GitHub Description、中文简介与 Topics 建议 |
| [releases/2.1.0.md](releases/2.1.0.md) | 2.1.0 原始优化改动说明 |

## 文档分层

```text
根 README
  └─ 面向第一次访问仓库的人：是什么、能做什么、怎么开始

references/
  └─ 面向维护者/集成者：背景、能力、架构、发布、合规、版本改动

skills/open-office-skill/
  └─ 面向 Skill 使用者与 Agent：SKILL.md、README、脚本、示例、运行时和测试
```
