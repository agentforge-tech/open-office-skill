# License 与开源合规说明

> 当前仓库版本：2.1.0

## 1. 仓库许可证

`open-office-skill` 仓库自身新增的代码与项目级文档以 **MIT License** 发布。

Skill 本体也提供 MIT License，并包含 clean-room 来源声明。

## 2. 第三方 Python 依赖

核心 Skill 随包分发了 Python wheels。它们是独立第三方组件，不因为放入 MIT 项目而被重新授权。

当前声明中包括 MIT、BSD、MIT-CMU、PSF-2.0 等许可证族，具体版本和许可证以：

```text
skills/open-office-skill/THIRD_PARTY_NOTICES.md
```

为准。

## 3. 系统级第三方组件

Skill 会调用 Pandoc、LibreOffice、Poppler、字体等系统组件。这些组件由宿主环境/镜像提供，各自遵循 GPL、MPL/LGPL、OFL 等许可证。

“仓库采用 MIT”只覆盖本项目自己的代码和文档，不改变独立系统组件的许可证义务。

## 4. 当前检查结论

基于当前 Skill 自带的 `LICENSE`、`ORIGIN.md` 与 `THIRD_PARTY_NOTICES.md`：

- Skill 本体声明为 clean-room 原创并采用 MIT；
- 随包 Python wheels 已单独列出第三方许可证；
- GPL/MPL 等系统命令被作为独立运行时程序调用，而非将其源码并入本项目；
- 对预构建 Docker 镜像的发行义务已明确要求单独遵循相应组件许可证。

因此，**仓库自身以 MIT 开源是合理的**；但发布二进制 wheel、Docker 镜像或其他聚合分发物时，仍应继续保留第三方 notices，并建议在正式 Release 流程中增加 SBOM 与自动 license scan。

> 本文是工程开源合规整理，不构成法律意见。若项目进入大规模商业分发，应由组织的法务/开源治理流程对最终发行物再做一次审查。
