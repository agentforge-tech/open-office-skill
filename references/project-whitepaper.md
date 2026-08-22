# open-office-skill 能力白皮书

> 当前版本：0.1.1

## 1. 定位

`open-office-skill` 为 AI Agent 提供精细 Office 操作、真实办公场景 SOP 与可验证质量闭环。

## 2. 能力模型

```text
精细操作（手）
+ Inspect/Audit/Render（眼睛）
+ Scenario SOP（经验）
= Office Agent 工作能力
```

## 3. 0.1.0 基线

已具备四格式创建/检查/格式化、PDF 工具、转换渲染、offline-first runtime、启动器、runtime probe、smoke、check_pdf 与 ready cache。

## 4. 0.1.1 演进

新增 DOCX/XLSX/PPTX 可组合精细编辑入口，并新增真实办公场景 SOP。核心目标不是把流程写死，而是减少 Agent 临时生成 Office 操作代码，同时保留开放任务下的自主判断。

## 5. 质量策略

所有布局敏感交付采用：

```text
inspect → atomic edit → inspect/audit → machine check → render → visual review → local revision
```

## 6. 版本留痕

每次发布独立记录于 `docs/versions/`，包含背景、改动、效果、验收和后续方向。
