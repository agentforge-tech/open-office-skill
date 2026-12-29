#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""跨平台支持基础设施（macOS / Linux / Windows）。

集中收敛三类此前散落在各脚本里的 POSIX 假设：

1. **Runtime 路径**：按解释器 ABI 隔离，避免多个 Python 版本共用同一 ``--target``
   目录导致 C 扩展（如 lxml/etree）被后装版本覆盖，从而出现
   ``ImportError: cannot import name 'etree'``。
2. **系统工具查找**：``soffice`` / ``pdftoppm`` 等在 Windows 往往不在 PATH，
   在 macOS 常位于 Homebrew 或 ``/Applications`` 内，需要候选路径兜底。
3. **LibreOffice profile URL**：统一用 ``Path.as_uri()``，避免 ``file://C:\\...``
   这类 Windows 非法 URI，以及含空格路径未转义。

本模块只依赖标准库，且不导入任何第三方包，可被 ``auto/init.py`` 与 ``scripts/`` 共用。
"""
from __future__ import annotations

import os
import platform
import re
import shutil
import sys
from pathlib import Path


# --------------------------------------------------------------------------- #
# 平台判定
# --------------------------------------------------------------------------- #
def is_windows(platform_name: str | None = None) -> bool:
    """是否为 Windows 平台。"""
    return (platform_name or sys.platform).startswith("win")


def os_family(platform_name: str | None = None) -> str:
    """归一化平台族：``windows`` / ``macos`` / ``linux`` / 其他原值。"""
    p = (platform_name or sys.platform).lower()
    if p.startswith("win"):
        return "windows"
    if p.startswith("darwin"):
        return "macos"
    if p.startswith("linux"):
        return "linux"
    return p


def path_sep() -> str:
    """当前平台的模块搜索路径分隔符（POSIX ``:`` / Windows ``;``）。"""
    return ";" if is_windows() else os.pathsep


# --------------------------------------------------------------------------- #
# 用户级安装目录（启动器）
# --------------------------------------------------------------------------- #
def launcher_dir() -> Path:
    """``office-python`` / ``office-run`` 启动器的统一安装目录。

    POSIX：``~/.local/bin``；Windows：``~/AppData/Local/open-office-skill/bin``
    （Windows 的 ``~/.local/bin`` 不在 PATH 约定里，且用户不一定有权限写系统目录）。
    init / CLI / probe 必须共用这一处，否则「写到了这里、去那里找」会互相看不到。
    """
    if is_windows():
        return Path.home() / "AppData" / "Local" / "open-office-skill" / "bin"
    return Path.home() / ".local" / "bin"


# --------------------------------------------------------------------------- #
# Runtime 路径（按解释器隔离）
# --------------------------------------------------------------------------- #
def interpreter_tag() -> str:
    """返回解释器 ABI 标签，形如 ``cp314-darwin-arm64``。

    同一个 skill 可能被不同 Python 版本调用（系统 3.9、Homebrew 3.12/3.14、venv 等）。
    C 扩展 wheel 与解释器 ABI 强绑定，因此 runtime 目录必须按标签隔离；只按架构
    隔离（旧做法）会让高版本安装的 ``lxml`` 覆盖低版本目录，造成静默导入失败。
    """
    version = f"cp{sys.version_info.major}{sys.version_info.minor}"
    system = platform.system().lower() or "unknown"
    machine = (platform.machine() or "unknown").lower()
    if machine in ("amd64", "x86_64"):
        machine = "x86_64"
    elif machine in ("arm64", "aarch64"):
        machine = "arm64"
    return f"{version}-{system}-{machine}"


def runtime_base() -> Path:
    """Skill runtime 根目录（与解释器无关的父级）。"""
    return Path.home() / ".sandbox-agent" / "runtime" / "open-office-skill"


def runtime_target(tag: str | None = None) -> Path:
    """当前解释器专属的 site-packages 安装目录。"""
    return runtime_base() / "python" / (tag or interpreter_tag())


def legacy_runtime_target() -> Path:
    """旧版共享 runtime 目录（0.1.6 及之前，仅用于兼容兜底，不再写入）。"""
    return runtime_base() / "python"


def abi_tag() -> str:
    """当前解释器的 C 扩展 ABI 标签前缀，如 ``cp314``；用于校验 .so 是否可加载。"""
    return f"cp{sys.version_info.major}{sys.version_info.minor}"


#: 匹配扩展名中的 ABI 标签片段：``cp314`` / ``cpython-314`` 两种写法
_ABI_TOKEN = re.compile(r"(?:^|[._-])(?:cp|cpython-?)(\d{2,3})(?=$|[._-])")


def _extension_abi(path: Path) -> str | None:
    """从 C 扩展文件名中解析出 ABI 标签（归一化为 ``cp314`` 形式）。

    兼容多种真实命名：``etree.cpython-314-darwin.so``、``_cffi_backend.cp39-win_amd64.pyd``、
    ``81d243..cpython-314-darwin.so``。
    """
    m = _ABI_TOKEN.search(path.name)
    if m:
        return f"cp{m.group(1)}"
    return None


def runtime_abi_compatible(path: str | os.PathLike) -> bool:
    """判断某个 runtime 目录内的 C 扩展是否与当前解释器 ABI 匹配。

    旧版把不同 Python 版本装进同一目录，高版本的 ``etree.cpython-314-*.so``
    会让低版本解释器导入 ``lxml`` 时抛 ``cannot import name 'etree'``。
    因此只有当目录内没有「其它 ABI 的二进制」时才允许作为兜底注入。
    """
    p = Path(path)
    if not p.is_dir():
        return False
    current = abi_tag()
    for pattern in ("*.so", "*.pyd", "*.dylib"):
        for lib in p.rglob(pattern):
            tag = _extension_abi(lib)
            if tag is not None and tag != current:
                return False
    return True


# --------------------------------------------------------------------------- #
# 系统工具查找
# --------------------------------------------------------------------------- #
#: 各平台下系统工具的候选安装位置（PATH 未命中时按顺序探测）。
_TOOL_CANDIDATES: dict[str, dict[str, list[str]]] = {
    "soffice": {
        # macOS：LibreOffice 官方镜像只安装 .app，不会自动把二进制放进 PATH
        "macos": [
            "/Applications/LibreOffice.app/Contents/MacOS/soffice",
            str(Path.home() / "Applications/LibreOffice.app/Contents/MacOS/soffice"),
        ],
        # Windows：默认装在 Program Files。``soffice.com`` 是控制台入口，
        # 会同步等待转换完成；``soffice.exe`` 是 GUI 包装，headless 下可能
        # 先返回再写文件，因此把 .com 排在前面（缺失时仍会回退 .exe）。
        "windows": [
            r"C:\Program Files\LibreOffice\program\soffice.com",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.com",
            r"C:\Program Files\LibreOffice\program\soffice.exe",
            r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        ],
        "linux": [
            "/usr/bin/soffice",
            "/usr/local/bin/soffice",
            "/opt/libreoffice/program/soffice",
            "/snap/bin/libreoffice",
        ],
    },
    "pandoc": {
        "windows": [
            r"C:\Program Files\Pandoc\pandoc.exe",
            str(Path.home() / "AppData/Local/Pandoc/pandoc.exe"),
        ],
        "macos": ["/opt/homebrew/bin/pandoc", "/usr/local/bin/pandoc"],
        "linux": ["/usr/bin/pandoc", "/usr/local/bin/pandoc"],
    },
    "pdftoppm": {
        "windows": [r"C:\Program Files\poppler\Library\bin\pdftoppm.exe"],
        "macos": ["/opt/homebrew/bin/pdftoppm", "/usr/local/bin/pdftoppm"],
        "linux": ["/usr/bin/pdftoppm"],
    },
    "pdfinfo": {
        "windows": [r"C:\Program Files\poppler\Library\bin\pdfinfo.exe"],
        "macos": ["/opt/homebrew/bin/pdfinfo", "/usr/local/bin/pdfinfo"],
        "linux": ["/usr/bin/pdfinfo"],
    },
    "pdftotext": {
        "windows": [r"C:\Program Files\poppler\Library\bin\pdftotext.exe"],
        "macos": ["/opt/homebrew/bin/pdftotext", "/usr/local/bin/pdftotext"],
        "linux": ["/usr/bin/pdftotext"],
    },
    "qpdf": {
        "windows": [r"C:\Program Files\qpdf\bin\qpdf.exe"],
        "macos": ["/opt/homebrew/bin/qpdf", "/usr/local/bin/qpdf"],
        "linux": ["/usr/bin/qpdf"],
    },
    "tesseract": {
        "windows": [r"C:\Program Files\Tesseract-OCR\tesseract.exe"],
        "macos": ["/opt/homebrew/bin/tesseract", "/usr/local/bin/tesseract"],
        "linux": ["/usr/bin/tesseract"],
    },
}


def candidate_paths(name: str, platform_name: str | None = None) -> list[str]:
    """返回某工具在当前平台的候选路径列表（按优先级）。"""
    family = os_family(platform_name)
    return list(_TOOL_CANDIDATES.get(name, {}).get(family, []))


def find_tool(name: str, platform_name: str | None = None) -> str | None:
    """查找系统工具，返回绝对路径或 ``None``。

    顺序：PATH（Windows 自动补 ``.exe``）→ 平台候选安装路径。
    """
    family = os_family(platform_name)
    names = [name]
    if family == "windows" and not name.lower().endswith((".exe", ".cmd", ".bat", ".com")):
        names = [name + ".exe", name + ".com", name]
    for candidate in names:
        found = shutil.which(candidate)
        if found:
            return found
    for path in candidate_paths(name, platform_name):
        if Path(path).is_file():
            return path
    return None


def missing_tool_hint(name: str, platform_name: str | None = None) -> str:
    """给出缺失工具的安装提示（用于 doctor / init 报告）。"""
    family = os_family(platform_name)
    hints = {
        "soffice": {
            "macos": "brew install --cask libreoffice",
            "windows": "安装 LibreOffice，或把安装目录 program 加入 PATH",
            "linux": "sudo apt install libreoffice（或发行版对应包管理器）",
        },
        "pandoc": {
            "macos": "brew install pandoc",
            "windows": "winget install --id JohnMacFarlane.Pandoc",
            "linux": "sudo apt install pandoc",
        },
        "pdftoppm": {
            "macos": "brew install poppler",
            "windows": "安装 poppler for Windows 并加入 PATH",
            "linux": "sudo apt install poppler-utils",
        },
    }
    if name in hints:
        return hints[name].get(family, f"安装 {name}")
    if name in ("pdfinfo", "pdftotext"):
        return missing_tool_hint("pdftoppm", platform_name)
    return f"安装 {name} 并确保其位于 PATH"


# --------------------------------------------------------------------------- #
# LibreOffice profile URI
# --------------------------------------------------------------------------- #
def lo_profile_uri(profile: str | os.PathLike) -> str:
    """把临时 profile 目录转成 LibreOffice ``-env:UserInstallation`` 所需的 URI。

    必须用 ``Path.as_uri()``：手工拼 ``file://`` 在 Windows 会得到
    ``file://C:\\Users\\...``（缺少第三根斜杠），含空格路径也不会被转义。
    """
    p = Path(profile)
    if not p.is_absolute():
        p = p.resolve()
    return p.as_uri()


def lo_profile_arg(profile: str | os.PathLike) -> str:
    """返回可直接放入 soffice 命令行的 ``-env:UserInstallation=...`` 参数。"""
    return f"-env:UserInstallation={lo_profile_uri(profile)}"


# --------------------------------------------------------------------------- #
# 控制台编码
# --------------------------------------------------------------------------- #
def configure_stdio() -> None:
    """让 stdout/stderr 使用 UTF-8 且不因无法编码的字符崩溃。

    Windows 默认控制台编码为 cp936/cp1252，打印中文或箭头符号会抛
    ``UnicodeEncodeError``，导致 CLI 在成功写出文件后仍以非零码退出。
    """
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass


# --------------------------------------------------------------------------- #
# 国内镜像源（中国网络环境下的快速安装）
# --------------------------------------------------------------------------- #
#: pip 镜像源候选（按质量/可用性排序；官方 PyPI 作为最后兜底）。
PIP_INDEX_MIRRORS: tuple[str, ...] = (
    "https://pypi.tuna.tsinghua.edu.cn/simple",       # 清华 TUNA
    "https://mirrors.aliyun.com/pypi/simple/",        # 阿里云
    "https://mirrors.cloud.tencent.com/pypi/simple/", # 腾讯云
    "https://pypi.org/simple",                        # 官方兜底
)


def pip_index_mirrors() -> list[str]:
    """返回 pip 镜像候选列表（可被环境变量 ``OPEN_OFFICE_PIP_INDEX`` 覆盖为单个优先源）。"""
    override = os.environ.get("OPEN_OFFICE_PIP_INDEX", "").strip()
    if override:
        return [override] + [m for m in PIP_INDEX_MIRRORS if m != override]
    return list(PIP_INDEX_MIRRORS)


def is_slow_network(platform_name: str | None = None) -> bool:
    """是否建议优先走国内镜像。

    判定依据：时区/语言环境（``Asia/Shanghai``、``zh_CN``）或环境变量
    ``OPEN_OFFICE_CN_MIRROR=1``。无法判定时返回 False（先试官方）。
    这不联网，纯本地判断，避免每次初始化都探测网络。
    """
    flag = os.environ.get("OPEN_OFFICE_CN_MIRROR", "").strip().lower()
    if flag in ("1", "true", "yes", "on"):
        return True
    if flag in ("0", "false", "no", "off"):
        return False
    for var in ("LANG", "LC_ALL", "LC_MESSAGES"):
        if "zh_" in os.environ.get(var, "").lower():
            return True
    try:
        tz = os.environ.get("TZ", "")
        if "Shanghai" in tz or "Chongqing" in tz:
            return True
        if Path("/etc/localtime").is_symlink():
            if "Shanghai" in os.readlink("/etc/localtime"):
                return True
    except OSError:
        pass
    return False
