# 架构与 Runtime

> 当前版本：0.1.1

```text
User Office Asset
       ↓
   inspect layer
       ↓
Scenario SOP / Agent decision
       ↓
Atomic operation layer
DOCX edit | XLSX edit | PPTX edit | PDF tools
       ↓
Inspection / Audit
       ↓
Conversion + check_pdf
       ↓
Render review
       ↓
Local revision
```

## Runtime

Python 依赖使用 bundled wheels 离线优先安装到用户级 runtime；amd64 / arm64 有独立平台 wheel。缺失时回退 PyPI。

`auto/init.py` 生成 `office-python` / `office-run`，并维护 ready cache。路径基于 `$HOME` 动态推导，不依赖固定用户目录。

## 0.1.1 架构变化

0.1.0 主要是“格式级工具”；0.1.1 在其中加入可组合 atomic edit layer 和 SOP decision layer。这样 Agent 既能精确控制文档细节，又不被固定 workflow 绑死。
