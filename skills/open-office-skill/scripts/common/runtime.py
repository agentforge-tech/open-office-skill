from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]


import os
from pathlib import Path
import shutil
import subprocess
import sys

RUNTIME_PYTHON = Path.home() / ".sandbox-agent" / "runtime" / "open-office-skill" / "python"
if RUNTIME_PYTHON.exists():
    sys.path.insert(0, str(RUNTIME_PYTHON))


def require_command(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Required command not found: {name}. Run auto/init.py and use the Office-ready Sandbox image.")
    return path


def run(argv: list[str], *, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    merged = os.environ.copy()
    if env:
        merged.update(env)
    return subprocess.run(argv, check=True, text=True, capture_output=True, env=merged)
