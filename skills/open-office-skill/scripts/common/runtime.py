from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]


import os
from pathlib import Path
import subprocess
import sys

try:
    from .platform_support import (
        find_tool,
        interpreter_tag,
        lo_profile_arg,
        missing_tool_hint,
        path_sep,
        runtime_abi_compatible,
        runtime_base,
        runtime_target,
    )
except ImportError:  # 作为脚本直接运行/被 scripts.* 导入时，common 目录在 sys.path 上
    from platform_support import (  # type: ignore[no-redef]
        find_tool,
        interpreter_tag,
        lo_profile_arg,
        missing_tool_hint,
        path_sep,
        runtime_abi_compatible,
        runtime_base,
        runtime_target,
    )

# --------------------------------------------------------------------------- #
# Runtime 注入
# --------------------------------------------------------------------------- #
#: 当前解释器专属的依赖目录（按 ABI 隔离，避免多版本混装）
RUNTIME_PYTHON = runtime_target()
#: 旧版共享目录，仅作只读兜底：升级到隔离目录后仍兼容尚未重装的环境
LEGACY_RUNTIME_PYTHON = runtime_base() / "python"


def _has_dependencies(path: Path) -> bool:
    """目录内是否真的装有 Python 依赖（而非仅剩空壳）。"""
    try:
        for entry in path.iterdir():
            if entry.is_dir() and (entry.name.endswith(".dist-info")
                                   or entry.name.endswith(".egg-info")):
                return True
    except OSError:
        return False
    return False


def runtime_candidates() -> list[Path]:
    """按优先级返回可用 runtime 目录。

    隔离目录永远优先。旧共享目录只在 **ABI 兼容** 时才兜底：其中可能残留其它
    Python 版本编译的 C 扩展（如 lxml/etree.cpython-314-*.so），注入后会让当前
    解释器导入失败，因此必须排除。
    """
    candidates: list[Path] = []
    if RUNTIME_PYTHON.is_dir():
        candidates.append(RUNTIME_PYTHON)
    # 旧共享目录在迁移后会作为父容器保留下来，通常只剩空壳；
    # 只有确实还含依赖（有 dist-info 或包目录）时才值得注入。
    if (LEGACY_RUNTIME_PYTHON.is_dir()
            and _has_dependencies(LEGACY_RUNTIME_PYTHON)
            and runtime_abi_compatible(LEGACY_RUNTIME_PYTHON)):
        candidates.append(LEGACY_RUNTIME_PYTHON)
    return candidates


def _inject_runtime() -> None:
    """把 runtime 目录放入 sys.path 头部。

    隔离目录优先；只有当隔离目录不存在（尚未运行新版 init）时才回退旧共享目录，
    避免旧目录里 ABI 不匹配的包遮蔽新目录。
    """
    for path in runtime_candidates():
        s = str(path)
        if s not in sys.path:
            sys.path.insert(0, s)


_inject_runtime()


# --------------------------------------------------------------------------- #
# 外部命令
# --------------------------------------------------------------------------- #
def require_command(name: str) -> str:
    """查找必需的系统命令；失败时给出该平台的安装建议。"""
    path = find_tool(name)
    if not path:
        hint = missing_tool_hint(name)
        raise RuntimeError(
            f"Required command not found: {name}.\n"
            f"Install it with: {hint}\n"
            f"Then re-run: python3 auto/init.py"
        )
    return path


def run(argv: list[str], *, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    merged = os.environ.copy()
    if env:
        merged.update(env)
    # encoding/errors 固定，避免 Windows 控制台编码导致解码异常
    return subprocess.run(argv, check=True, text=True, capture_output=True, env=merged,
                          encoding="utf-8", errors="replace")


def libreoffice_profile_arg(profile: str | os.PathLike) -> str:
    """构造 LibreOffice 的 ``-env:UserInstallation=`` 参数（跨平台正确的 URI）。"""
    return lo_profile_arg(profile)


__all__ = [
    "RUNTIME_PYTHON",
    "LEGACY_RUNTIME_PYTHON",
    "runtime_candidates",
    "require_command",
    "run",
    "libreoffice_profile_arg",
    "find_tool",
    "interpreter_tag",
    "path_sep",
]
