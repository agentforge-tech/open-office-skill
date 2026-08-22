#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = ROOT / "VERSION"
ITERATIONS_DIR = ROOT / "docs" / "iterations"


def next_version(version: str) -> str:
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


def scaffold(version: str, force: bool = False) -> Path:
    target = ITERATIONS_DIR / version
    target.mkdir(parents=True, exist_ok=True)
    retrospective = target / "retrospective.md"
    version_doc = target / f"{version}.md"
    if force or not retrospective.exists():
        retrospective.write_text(
            f"# open-office-skill {version} 迭代复盘\n\n"
            "> 基于真实 Agent 任务执行上下文记录问题、证据与反馈。\n\n"
            "## 一、真实任务与目标\n\n## 二、Task Model 与实际执行链路\n\n## 三、Failure Stage 与问题证据\n\n## 四、映射现有核心 SOP\n\n## 五、人为反馈\n\n",
            encoding="utf-8",
        )
    if force or not version_doc.exists():
        version_doc.write_text(
            f"# open-office-skill {version} 优化与落地记录\n\n"
            "> 以 README 核心理念为判断准则：优先沉淀可组合原子能力、真实场景 SOP 与可验证质量能力，拒绝把单次任务固化为固定模板。\n\n"
            "## 一、版本目标\n\n## 二、复盘结论审查（含质疑）\n\n## 三、Task Model / Failure Stage 与现有 SOP 映射\n\n## 四、本次采纳的优化\n\n## 五、本次明确不采纳 / 继续观察\n\n## 六、能力完整性检查\n\n## 七、代码与文档改动\n\n## 八、验收结果\n\n## 九、下一步观察项\n\n",
            encoding="utf-8",
        )
    return target


def main():
    p = argparse.ArgumentParser(description="Create the next repository-level iteration folder under docs/iterations/.")
    p.add_argument("--from-version", default=None, help="defaults to repository VERSION")
    p.add_argument("--force", action="store_true")
    args = p.parse_args()
    current = args.from_version or VERSION_FILE.read_text(encoding="utf-8").strip()
    nxt = next_version(current)
    target = scaffold(nxt, args.force)
    print(f"current={current}")
    print(f"next={nxt}")
    print(target)


if __name__ == "__main__":
    main()
