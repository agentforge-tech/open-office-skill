#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
open-office-skill 运行时探查器。

打印当前可用的 Python runtime 路径、便捷启动器位置与推荐用法，
避免在脚本/文档中硬编码环境路径。可直接运行：

    office-run <此脚本路径>
    或
    python3 <此脚本路径>
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

_skill_root = Path(__file__).resolve().parents[2]

CANDIDATE_ROOTS = [
    Path.home() / ".sandbox-agent" / "runtime" / "open-office-skill" / "python",
    Path("/opt/open-office-skill/runtime/python"),
    Path("/usr/local/lib/open-office-skill/python"),
]

# 若当前进程的 sys.path 已包含 runtime（通过 office-python 启动），优先展示
current_runtime = next((p for p in sys.path if Path(p).name == "python"
                        and (Path(p) / "docx").is_dir()), None)

report = {
    "skill_root": str(_skill_root),
    "python_executable": sys.executable,
    "current_runtime_in_syspath": current_runtime,
    "detected_runtime": None,
    "launcher_dir": str(Path.home() / ".local" / "bin"),
    "launchers": {
        "office-python": shutil.which("office-python"),
        "office-run": shutil.which("office-run"),
    },
    "recommended_pythonpath": None,
    "importable": {},
}

# 优先用已注入的 runtime；否则探查候选目录
if current_runtime:
    report["detected_runtime"] = current_runtime
else:
    for root in CANDIDATE_ROOTS:
        if root.is_dir():
            report["detected_runtime"] = str(root)
            break

rt = report["detected_runtime"]
if rt:
    report["recommended_pythonpath"] = rt
    for mod in ("docx", "pptx", "openpyxl", "pypdf"):
        sys.path.insert(0, rt)
        try:
            __import__(mod)
            report["importable"][mod] = True
        except Exception:
            report["importable"][mod] = False

print(json.dumps(report, ensure_ascii=False, indent=2))
print()
if rt:
    print(f'# 推荐用法（无需硬编码路径）')
    print(f'export PATH="{report["launcher_dir"]}:$PATH"')
    print(f"office-python your_script.py")
else:
    print("# 未发现 runtime：请先运行 auto/init.py")
