# 快捷 Issue 创建与 Commit 规范

> 用途：记录本仓库创建 Issue 与提交 Commit 的标准做法，后续按同样方式复用。
> 参考：`AgentForge-Desktop/docs/快捷issue创建/`，并结合本仓库既有的 commit 风格（`[版本][Office Skill][摘要]`）。

---

## 1. 适用场景

- 一次较大的能力改造或问题修复需要留下可追溯的设计依据；
- 需要把「为什么做、做到什么程度、如何验收」沉淀下来，而不只是提交信息；
- 需要让后续迭代能回看当时的判断与取舍。

小改动（错别字、单文件修复、依赖微调）不必开 Issue，直接提交即可。

---

## 2. Issue 正文模板

```markdown
## 背景

<!-- 现状是什么、痛点是什么、为什么现在要做。有真实故障就写清复现方式与报错 -->

## 目标

<!-- 一段话说明要建成什么，核心目的逐条列出，不超过 5 条 -->

## 需求范围

1. **能力一**：…
2. **能力二**：…
3. **能力三**：…

## 设计约束

- 兼容性 / 体积预算 / 离线要求 / 安全边界 / 不越界的事

## 非目标（本 issue 不包含）

- …

## 验收标准

1. …（必须可测试、可判定）

> 涉及方案与提交记录已单独发布在下方评论中。
```

写作要点：

- **背景**写清「现状 → 问题 → 影响」，真实故障附上报错原文与复现命令。
- **目标**与背景中的痛点一一对应，不写空话。
- **需求范围**编号成条，与验收标准尽量一一对应。
- **非目标**必须显式列出，这是防止范围蔓延最有效的一节。
- **验收标准**要能跑出结果：命令 + 期望输出，而不是「功能正常」。
- 「涉及方案与提交」**不要**放进正文，单独发评论。

---

## 3. 「涉及方案与提交」评论模板

```markdown
## 涉及方案与提交

- 设计方案：[文档名](https://github.com/agentforge-tech/open-office-skill/blob/<full-sha>/docs/<path>.md)
- 相关规范：[文档名](https://github.com/agentforge-tech/open-office-skill/blob/<full-sha>/docs/<path>.md)

### 提交记录

- [<full-sha>](https://github.com/agentforge-tech/open-office-skill/commit/<full-sha>) `[0.1.7][Office Skill][<摘要>]`
- [<full-sha>](https://github.com/agentforge-tech/open-office-skill/commit/<full-sha>) `[0.1.7][docs/references/bin][<摘要>]`

### 验收结果

| 项 | 命令 | 结果 |
| --- | --- | --- |
| 单元测试 | `pytest test/` | 104 passed, 3 skipped |
| 四件套端到端 | `run_suite.py` | 30 PASS / 0 FAIL / 2 SKIP |
| 离线安装 | `auto/init.py` | offline install ok, skip PyPI |
```

要点：

- 文档链接必须用**完整 commit SHA**，不要用分支名（未合入主干会 404）。
- 验收结果贴真实数字，不写「通过」。

---

## 4. 快捷命令

```bash
# 创建 issue
gh issue create \
  --repo agentforge-tech/open-office-skill \
  --title "[Feature] <中文标题>" \
  --body-file .tmp-issue/issue.md

# 追加「涉及方案与提交」评论
gh issue comment <number> \
  --repo agentforge-tech/open-office-skill \
  --body-file .tmp-issue/comment.md

# 查看 / 关闭
gh issue view <number> --repo agentforge-tech/open-office-skill
gh issue close <number> --repo agentforge-tech/open-office-skill
```

本仓库有 `origin`（GitHub）与 `gitee` 两个远端，`gh` 相关命令须显式指定 `--repo`。

---

## 5. Commit 规范

### 5.1 标题格式

沿用本仓库既有风格：

```text
[<version>][<scope>][<中文摘要>]
```

| 段 | 说明 | 示例 |
| --- | --- | --- |
| `version` | Skill 版本号，与根 `VERSION` 一致 | `0.1.7` |
| `scope` | 涉及范围，多范围用 `/` | `Office Skill`、`docs/references/bin` |
| `摘要` | 中文，先结论后细节，分号分隔 |

需要区分类型时（可选，参考 AgentForge 规范）：

```text
[<type>_<version>_<seq>][<scope>][<中文摘要>]
```

`type` 取 `feat` / `fix` / `docs` / `chore`。

### 5.2 示例

```text
[0.1.7][Office Skill][跨平台与开箱即用改造：解释器 ABI 隔离修复四件套不可用、能力分级解耦系统工具连带失败、三端内置 wheel 离线安装、统一 33 工具 CLI 与四件套标准测试集]
[0.1.7][docs/references/bin][历史文档合并为单篇：docs 27 份并入《项目演进史》、references 8 份并入《项目参考》，迭代脚本改为追加式，README/CHANGELOG 同步 CLI 用法与跨平台说明]
```

### 5.3 要点

- **一次提交一件事**：工程改造与文档合并分开提交；wheel 与代码同属一次能力改造，可同提交。
- 摘要写清「做了什么 + 关键实现」，模块名、文件名、行为变化写具体。
- 不要把 Issue 正文直接当 commit message。
- 需要关联时在提交正文写 `Refs #<issue>` / `Closes #<issue>`。
- 提交前确认 `.gitignore` 已覆盖缓存与产物；本仓库 `pre-commit` 钩子会自动重新打包 `skills/ags-ags-open-office-skill.zip`，属正常现象。

---

## 6. 版本推进

```bash
python3 bin/start_iteration.py            # 按 VERSION 推算下一版本
python3 bin/start_iteration.py --dry-run  # 只预览不写入
```

脚本会向 `docs/项目演进史.md` 追加一节迭代模板（不再创建 `docs/iterations/`）。
每个小节固定两块：**事实与证据**（发生了什么）与**工程判断**（是否沉淀、沉淀到哪一层）。

版本号推进规则：第三位到 `9` 后进位 —— `0.1.9 → 0.2.0`。

---

## 7. CHANGELOG 同步

- 位置：根目录 `CHANGELOG.md`（英文）与 `CHANGELOG.zh-CN.md`（中文），两份必须同步。
- 分类：新增 `### Added`、行为调整 `### Changed`、缺陷修复 `### Fixed`。
- 与 Issue、Commit 保持一致，避免三处描述互相矛盾。

---

## 8. 自检清单

- [ ] 背景、目标与真实痛点一致，故障有报错原文或复现命令。
- [ ] 需求范围编号成条，验收标准可测试、可判定。
- [ ] 非目标已列出。
- [ ] 「涉及方案与提交」作为独立评论，文档链接用完整 commit SHA。
- [ ] Commit 标题符合 `[版本][scope][摘要]`。
- [ ] `git status` / `git diff` 确认无多余文件、无密钥、无缓存。
- [ ] CHANGELOG 中英文已同步。
- [ ] 验收数字为真实执行结果。
