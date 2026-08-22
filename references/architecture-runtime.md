# 架构与 Runtime

> 当前版本：0.1.4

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

## 0.1.2 架构变化

0.1.2 在 atomic edit layer 之外继续补齐 atomic creation / generic analysis / quality audit：PPTX create 使用基础结构原子组合，XLSX analyze 只提供通用数据画像，Quality 分为结构审计与真实渲染审计。`verify.py` 只验证已有产物，不负责生成内容，避免演化成固定工作流。

## 0.1.3 场景路由变化

0.1.3 不修改 Atomic Capability / Runtime 架构，而是在其上明确 Scenario SOP Router：Agent 先识别真实工作方法，选择一个主 SOP，并仅在任务跨越不同工作方法时增加少量辅助 SOP。SOP 收敛只影响决策和上下文加载，不削减 DOCX/XLSX/PPTX/PDF 底层能力。


## 0.1.4 方法论路由

Atomic Capability / Runtime 架构继续保持不变。0.1.4 在 Scenario SOP Router 上增加 Task Model 分类和 U-I-C-P-E-V-D 协议，并通过四级 Validation Contract 与 Workflow Shared Facts 约束跨格式交付质量；不引入重型 Office Orchestrator。
