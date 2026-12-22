#!/usr/bin/env python3
"""开启下一次版本迭代记录。

历史文档已合并为 `docs/项目演进史.md` 单篇。本脚本不再创建 `docs/iterations/` 目录，
而是在演进史中追加一节待填写的迭代模板，保持仓库是「单篇历史 + 当前迭代」的结构。

用法：
    python3 bin/start_iteration.py                # 按 VERSION 推算下一版本
    python3 bin/start_iteration.py --from-version 0.2.0
    python3 bin/start_iteration.py --dry-run      # 只看结果不写文件
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = ROOT / "VERSION"
HISTORY = ROOT / "docs" / "项目演进史.md"
SECTION_TITLE = "## 七、迭代记录（按需追加）"


def next_version(version: str) -> str:
    """按项目约定推进版本：第三位到 9 后进位到次版本。"""
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", version.strip())
    if not m:
        raise ValueError(f"unsupported version: {version!r}; expected x.y.z")
    major, minor, patch = map(int, m.groups())
    if patch < 9:
        patch += 1
    else:
        patch = 0
        minor += 1
        if minor > 9:
            minor = 0
            major += 1
    return f"{major}.{minor}.{patch}"


def build_section(version: str) -> str:
    """生成待填写的迭代小节（事实与判断分离，沿用原有治理习惯）。"""
    return f"""
### {version}

> 状态：进行中 ｜ 创建时间：{{DATE}}

**事实与证据（发生了什么）**

- 真实任务：
- 执行链路：
- 失败/临时代码/重复操作：
- 人工反馈：

**工程判断（是否沉淀、沉淀到哪一层）**

| 候选改进 | 归属 | 决策 | 理由 |
| --- | --- | --- | --- |
| | Atomic / SOP / Quality / Runtime / Docs / Harness | 采纳 / 观察 / 拒绝 | |

**改动与验收**

- 代码改动：
- 针对性测试：
- 实际结果：
"""


def ensure_anchor(text: str) -> str:
    """确保演进史中有追加锚点小节。"""
    if SECTION_TITLE in text:
        return text
    return text.rstrip() + f"\n\n---\n\n{SECTION_TITLE}\n"


def main() -> int:
    p = argparse.ArgumentParser(description="Append the next iteration section to docs/项目演进史.md.")
    p.add_argument("--from-version", default=None, help="defaults to repository VERSION")
    p.add_argument("--dry-run", action="store_true", help="print the section without writing")
    args = p.parse_args()

    current = (args.from_version or VERSION_FILE.read_text(encoding="utf-8")).strip()
    nxt = next_version(current)

    if not HISTORY.is_file():
        print(f"[ERROR] 历史文档不存在：{HISTORY}")
        return 2

    text = HISTORY.read_text(encoding="utf-8")
    if f"### {nxt}" in text:
        print(f"[SKIP] {nxt} 已在演进史中，未重复追加")
        return 0

    from datetime import date
    section = build_section(nxt).replace("{DATE}", date.today().isoformat())
    updated = ensure_anchor(text).rstrip() + "\n" + section

    if args.dry_run:
        print(f"[DRY-RUN] current={current} next={nxt}")
        print(section)
        return 0

    HISTORY.write_text(updated, encoding="utf-8")
    print(f"[OK] current={current} next={nxt}")
    print(f"[OK] 已追加到 {HISTORY}")
    print("[NEXT] 填写该小节；完成后把 VERSION 更新为 " + nxt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
