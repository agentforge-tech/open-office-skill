#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ags-open-office-skill 自适应初始化器（跨平台版）

安装策略（优先级从高到低）：
  1. 【本地离线】优先从 skill 内置 wheels 目录安装（按平台标签 + any 通用目录）
  2. 【联网兜底】本地 wheel 缺失/不兼容/安装失败时，自动回退 PyPI 在线安装

Runtime 目录（关键变更）：
    按「解释器 ABI + 系统 + 架构」隔离，例如
        ~/.sandbox-agent/runtime/open-office-skill/python/cp314-darwin-arm64/
    旧版把不同 Python 版本装进同一个 --target 目录，高版本安装的 C 扩展
    （如 lxml/etree.cpython-314-*.so）会覆盖低版本，导致
        ImportError: cannot import name 'etree' from 'lxml'
    隔离后每个解释器只看到自己 ABI 匹配的包。

wheels 目录约定（放在本 skill 根目录下，目录名与 wheel 平台标签一一对应）：
    wheels/any/             纯 Python（所有平台通用，唯一存放处）
    wheels/macos-arm64/     macOS Apple Silicon（macosx_*_arm64）
    wheels/macos-universal2/macOS 通用二进制（macosx_*_universal2，Intel + Apple Silicon）
    wheels/macos-x86_64/    macOS Intel（macosx_*_x86_64）
    wheels/win-amd64/       Windows x64（win_amd64）
    wheels/<其他>/          未来新平台按同一命名规则扩展

    去重规则：universal2 同一份二进制支持两种 macOS 架构，只放 macos-universal2；
    纯 Python wheel 只放 any。两者都不在架构目录重复存放。

能力分级（status）：
    READY                    Python 依赖 + 系统工具齐备
    CORE_READY               四件套读写可用，缺 soffice/pandoc/poppler 等扩展能力
    PYTHON_RUNTIME_INCOMPLETE Python 依赖缺失或导入失败（真正阻断）
    SYSTEM_RUNTIME_MISSING   旧状态，仅在 --strict 下出现

    除 PYTHON_RUNTIME_INCOMPLETE 外都会生成启动器，避免「缺一个渲染工具
    就让整套初始化不可用」的连带失败。

兼容性：
    - **推荐 Python 3.12**：内置 wheels 按 cp312 打包，可完全离线安装
    - Python 3.10+ 也可用，但需联网安装（pip 约 7 秒，体积小无需内置）
    - Python <3.10 会被明确拒绝（Pillow 12.x 硬性要求）
    - macOS 自带 python3 常为 3.9，会被拒绝并提示安装 3.12
    - 不需要 root（全部装到用户目录 --target）
    - POSIX 生成 sh 启动器，Windows 生成 .cmd 启动器
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
import time

SKILL_ROOT = Path(__file__).resolve().parents[1]
REQ_FILE = SKILL_ROOT / "requirements.txt"
WHEELS_DIR = SKILL_ROOT / "wheels"

# 复用跨平台基础设施（统一解释器标签、工具探测与 profile URI 规则）
_SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from common.platform_support import (  # noqa: E402
    configure_stdio,
    find_tool,
    interpreter_tag,
    is_slow_network,
    is_windows,
    launcher_dir,
    missing_tool_hint,
    os_family,
    path_sep,
    pip_index_mirrors,
    runtime_abi_compatible,
)

#: 推荐 Python 版本：内置离线 wheel 就是按它打包的
RECOMMENDED_PYTHON = (3, 12)

#: 最低 Python 版本：Pillow>=12 要求 >=3.10，是整个依赖集的下界
MIN_PYTHON = (3, 10)

#: 低版本 Python（3.8/3.9）可用的「纯 Python 能力集」。
#:
#: 背景：Pillow 12 要求 >=3.10，因此完整四件套在 3.8/3.9 上装不了；但 openpyxl /
#: XlsxWriter / pypdf 等纯 Python 包只要求 >=3.8，足以支撑 Excel 与 PDF 的读写。
#: 遇到低版本解释器时不再直接判死，而是安装这个子集，让 xlsx_* / pdf_* 工具可用，
#: 避免 Agent 因为拿不到任何工具而退回「裸写 openpyxl + 手工校验」。
DEGRADED_PURE_PYTHON = (
    "openpyxl",
    "XlsxWriter",
    "et_xmlfile",
    "pypdf",
    "typing_extensions",
)

REQUIRED_PYTHON_HINT = (
    f"推荐 Python {RECOMMENDED_PYTHON[0]}.{RECOMMENDED_PYTHON[1]}（内置离线包即按此版本打包，可完全离线安装）。\n"
    f"  macOS:   brew install python@3.12\n"
    f"  Windows: winget install Python.Python.3.12\n"
    f"  Linux:   apt install python3.12\n"
    f"其他 3.10+ 版本也可用，但会走在线安装（约 7 秒，需联网）。"
)

RUNTIME_ROOT = Path.home() / ".sandbox-agent" / "runtime" / "open-office-skill"
PY_TARGET = RUNTIME_ROOT / "python" / interpreter_tag()
REPORT_DIR = Path.home() / ".sandbox-agent" / "reports" / "open-office-skill"
READY_CACHE = RUNTIME_ROOT / f".ready-{interpreter_tag()}.json"

# 系统工具：CORE 能力不依赖它们，缺失只降级
SYSTEM_CAPABILITIES = {
    "pandoc": ["pandoc", "--version"],
    "libreoffice": ["soffice", "--version"],
    "pdf_render": ["pdftoppm", "-v"],
    "pdf_info": ["pdfinfo", "-v"],
}

#: 依赖系统工具的扩展能力说明，用于报告与 doctor
CAPABILITY_REQUIREMENTS = {
    "pandoc": "pandoc",
    "libreoffice": "soffice",
    "pdf_render": "pdftoppm",
    "pdf_info": "pdfinfo",
}

DIST_IMPORT = {
    "python-docx": "docx",
    "python-pptx": "pptx",
    "openpyxl": "openpyxl",
    "pypdf": "pypdf",
    "reportlab": "reportlab",
    "Pillow": "PIL",
    "lxml": "lxml",
    "typing_extensions": "typing_extensions",
    "XlsxWriter": "xlsxwriter",
    "et_xmlfile": "et_xmlfile",
    "charset-normalizer": "charset_normalizer",
}

_ARCH_BY_MACHINE = {
    "x86_64": "amd64",
    "amd64": "amd64",
    "aarch64": "arm64",
    "arm64": "arm64",
    "riscv64": "riscv64",
    "ppc64le": "ppc64le",
    "s390x": "s390x",
}


def python_version_ok() -> bool:
    """当前解释器是否满足最低版本要求。"""
    return sys.version_info[:2] >= MIN_PYTHON


def _candidate_interpreters() -> list[str]:
    """列举本机可能可用的 Python 解释器命令（含常见安装位置）。"""
    names: list[str] = []
    for minor in range(12, 9, -1):           # 3.12 → 3.10，新版本优先
        names += [f"python3.{minor}", f"python{minor}"]
        if is_windows():
            names += [f"py -3.{minor}"]
    names += ["python3", "python"]

    found: list[str] = []
    for name in names:
        exe = shutil.which(name.split()[0])
        if exe:
            found.append(name)

    # Homebrew / pyenv / 官方安装器常见路径（macOS 上 PATH 里未必有）
    #
    # 仅在 POSIX 执行：Windows 上 Path.home() 带盘符，拼出的模式会被 Path.glob 判为
    # 非相对模式而抛 NotImplementedError（见下方 Windows 分支的同类说明）。
    if not is_windows():
        for pattern in (
            "/opt/homebrew/bin/python3.*",
            "/usr/local/bin/python3.*",
            str(Path.home() / ".pyenv/versions/*/bin/python3"),
            str(Path.home() / "miniconda3/bin/python3"),
            str(Path.home() / "anaconda3/bin/python3"),
        ):
            for hit in sorted(Path("/").glob(pattern.lstrip("/")), reverse=True):
                if hit.is_file() and os.access(hit, os.X_OK):
                    found.append(str(hit))

    # Windows 官方安装器默认目录（安装时未勾选 Add to PATH 时 PATH 里找不到）
    #
    # 注意：这里必须用「基准目录 + 相对 glob」的形式，不能对 Path("/") 传带盘符的
    # 绝对模式 —— pathlib 的 Path.glob 明确拒绝非相对模式
    # （NotImplementedError: Non-relative patterns are unsupported），
    # 会在 Windows 上直接抛异常打断初始化。
    if is_windows():
        local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        program_files = os.environ.get("ProgramFiles") or r"C:\Program Files"
        for base, relative in (
            (Path(local_app), "Programs/Python/Python3*/python.exe"),
            (Path(program_files), "Python3*/python.exe"),
            (Path("C:\\"), "Python3*/python.exe"),
        ):
            try:
                for hit in sorted(base.glob(relative), reverse=True):
                    if hit.is_file():
                        found.append(str(hit))
            except OSError:
                continue
    return found


def find_suitable_interpreter() -> tuple[str | None, str]:
    """查找满足版本要求且能覆盖内置 wheel 的解释器。

    返回 ``(解释器命令, 说明)``；找不到时返回 ``(None, 原因)``。

    背景：内置 wheel 按 ABI 打包（如 cp314）。用户机器上的默认 python3 可能是
    3.9（macOS 自带）或 3.12，直接用它初始化会因缺少对应 wheel 而失败。这里主动
    找一个「版本够且 wheel 覆盖」的解释器，把「用户必须自己搞清楚用哪个 Python」
    变成自动完成。
    """
    wanted = abi_tag_of_current_build()
    candidates = _candidate_interpreters()
    checked: list[str] = []

    for cand in candidates:
        exe = cand.split()[0]
        args = cand.split()[1:]
        path = shutil.which(exe) or exe
        if not Path(path).is_file():
            continue
        try:
            proc = subprocess.run(
                [path] + args + ["-c", "import sys;print('%d.%d' % sys.version_info[:2])"],
                capture_output=True, text=True, timeout=15,
                encoding="utf-8", errors="replace",
            )
            if proc.returncode != 0:
                continue
            ver = proc.stdout.strip()
        except Exception:
            continue
        major, minor = (int(x) for x in ver.split(".")[:2])
        if (major, minor) < MIN_PYTHON:
            checked.append(f"{cand} ({ver}, too old)")
            continue
        # 该解释器是否有对应 ABI 的内置 wheel
        tag = f"cp{major}{minor}"
        if _wheel_abi_available(tag):
            return cand, f"python {ver} with bundled {tag} wheels"
        checked.append(f"{cand} ({ver}, no bundled wheels for {tag})")

    return None, "no interpreter with bundled wheels; " + "; ".join(checked[:6])


def abi_tag_of_current_build() -> str:
    """内置 wheel 打包时使用的 ABI 标签（按目录内实际文件名判断）。"""
    for d in WHEELS_DIR.glob("*"):
        if not d.is_dir():
            continue
        for whl in d.glob("*.whl"):
            m = re.search(r"cp(\d{2,3})", whl.name)
            if m:
                return f"cp{m.group(1)}"
    return abi_tag_of_runtime()


def abi_tag_of_runtime() -> str:
    """当前解释器的 ABI 标签。"""
    return f"cp{sys.version_info.major}{sys.version_info.minor}"


def _wheel_abi_available(tag: str) -> bool:
    """内置 wheels 是否覆盖指定 ABI（纯 Python 包不算，必须有二进制包）。"""
    for d in WHEELS_DIR.glob("*"):
        if not d.is_dir():
            continue
        for whl in d.glob("*.whl"):
            if tag in whl.name:
                return True
    return False


def _adopt_legacy_runtime() -> str | None:
    """把 ABI 兼容的旧共享 runtime **移动**到隔离目录。

    0.1.6 及之前把所有依赖装在 ``runtime/python`` 共享目录。升级后若该目录的
    C 扩展与当前解释器 ABI 兼容，直接改名为隔离目录即可，避免重新下载 ~50MB。

    这里必须用「移动」而不是「复制」：
    - 复制会让同一份依赖在磁盘上存两份（约 50MB 冗余）；
    - 更严重的是旧目录会继续被当作兜底注入点，一旦它被清理，隔离目录里只剩
      指向旧路径的残留（实测会导致四件套突然 ImportError）。移动后旧路径消失，
      状态只有一份，不会出现「迁移成功但环境被旧目录回滚」的困惑。
    """
    legacy = RUNTIME_ROOT / "python"
    if PY_TARGET.exists() or not legacy.is_dir():
        return None
    if not runtime_abi_compatible(legacy):
        return None
    try:
        import shutil as _sh
        # 注意：PY_TARGET 位于 legacy 内部（python/ -> python/<tag>/），
        # 不能直接 rename 到目标位置（目录不能移进自身），也不能先复制再删除
        # 源目录——那样会把刚复制的目标一起删掉。因此先原子搬到同级临时目录，
        # 再搬到最终位置。
        staging = RUNTIME_ROOT / f".legacy-{interpreter_tag()}"
        try:
            if staging.exists():
                _sh.rmtree(staging, ignore_errors=True)
            legacy.rename(staging)                 # 同一文件系统：原子移动，零拷贝
            PY_TARGET.parent.mkdir(parents=True, exist_ok=True)
            staging.rename(PY_TARGET)
            action = "moved"
        except OSError:
            # 跨卷（如 Windows 上 HOME 与临时目录不同盘）时退化为复制+删除
            PY_TARGET.parent.mkdir(parents=True, exist_ok=True)
            _sh.copytree(legacy, PY_TARGET, dirs_exist_ok=True)
            _sh.rmtree(staging, ignore_errors=True)
            # 只删源目录中的残留项，避免误删刚建好的目标目录
            for entry in legacy.iterdir():
                if entry.resolve() == PY_TARGET.resolve():
                    continue
                if entry.is_dir():
                    _sh.rmtree(entry, ignore_errors=True)
                else:
                    entry.unlink(missing_ok=True)
            try:
                legacy.rmdir()
            except OSError:
                pass
            action = "copied"
        return f"{action} ABI-compatible legacy runtime: {legacy} -> {PY_TARGET}"
    except OSError as exc:
        return f"legacy adopt skipped: {exc}"


def detect_arch() -> str:
    """检测当前运行架构，返回归一化架构名；未知时返回原值或 'unknown'。"""
    m = platform.machine().lower()
    return _ARCH_BY_MACHINE.get(m, m or "unknown")


#: arch（由 platform.machine() 归一化）→ 平台专属 wheels 子目录名。
#: 目录名与 wheel 平台标签保持一致，避免「目录叫 amd64、里面是 macosx_*_x86_64」的歧义。
PLATFORM_WHEEL_DIR = {
    ("macos", "arm64"): "macos-arm64",
    ("macos", "amd64"): "macos-x86_64",
    ("windows", "amd64"): "win-amd64",
    ("windows", "arm64"): "win-arm64",
    ("linux", "amd64"): "manylinux-x86_64",
    ("linux", "arm64"): "manylinux-aarch64",
}


def wheel_platform_dir(arch: str) -> str:
    """返回当前平台的 wheels 子目录名（与 wheel 平台标签对齐）。"""
    family = os_family()
    if arch == "unknown":
        return "unknown"
    return PLATFORM_WHEEL_DIR.get((family, arch), f"{family}-{arch}")


def shared_wheel_dir(arch: str) -> str | None:
    """返回当前平台可用的「通用二进制」wheel 目录名，没有则返回 None。

    macOS 的 ``universal2`` wheel 同一份二进制同时支持 Intel 与 Apple Silicon。
    若把它分别放进 macos-arm64 / macos-x86_64，会造成同一文件存两份（纯浪费体积）。
    这里统一放到 ``macos-universal2``（目录名即 wheel 平台标签），两个架构都从该目录取。
    """
    if os_family() == "macos" and arch in ("arm64", "amd64"):
        return "macos-universal2"
    return None


def wheel_dirs_for(arch: str) -> list[str]:
    """返回某架构应使用的 wheels 子目录（按优先级，含 any 与共享目录）。

    pip 会依次在 ``--find-links`` 指定的目录中查找；顺序不影响正确性，
    但 any（纯 Python）与 shared（通用二进制）应优先于架构专属目录。
    """
    dirs = ["any"]
    shared = shared_wheel_dir(arch)
    if shared:
        dirs.append(shared)
    plat = wheel_platform_dir(arch)
    if plat != "unknown":
        dirs.append(plat)
    return dirs


def parse_requirements(only: tuple[str, ...] | None = None) -> list[tuple[str, str]]:
    """读取 requirements.txt 的固定版本清单。

    ``only`` 非空时只返回其中的分发包（用于低版本 Python 的降级能力集）。
    """
    out: list[tuple[str, str]] = []
    for raw in REQ_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "==" not in line:
            raise RuntimeError(f"Only pinned requirements are supported: {line}")
        name, version = line.split("==", 1)
        name = name.strip()
        if only is not None and name not in only:
            continue
        out.append((name, version.strip()))
    return out


def degraded_mode() -> bool:
    """当前解释器是否只能走「纯 Python 能力集」（Python 3.8/3.9）。"""
    return not python_version_ok()


def required_requirements() -> list[tuple[str, str]]:
    """当前解释器需要安装的依赖清单（低版本返回降级能力集）。"""
    if degraded_mode():
        return parse_requirements(DEGRADED_PURE_PYTHON)
    return parse_requirements()


def command_status(name: str, argv: list[str]) -> dict:
    """探测系统命令；使用 find_tool 以便命中 macOS/Windows 的非 PATH 安装位置。"""
    exe = find_tool(argv[0])
    if not exe:
        return {"ok": False, "path": None, "version": None,
                "hint": missing_tool_hint(argv[0])}
    try:
        p = subprocess.run([exe] + list(argv[1:]), capture_output=True, text=True,
                           timeout=20, encoding="utf-8", errors="replace")
        text = (p.stdout or p.stderr or "").strip().splitlines()
        return {"ok": p.returncode == 0, "path": exe,
                "version": text[0] if text else None, "hint": None}
    except Exception as exc:
        return {"ok": False, "path": exe, "version": str(exc), "hint": None}


def python_env() -> dict[str, str]:
    env = os.environ.copy()
    current = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(PY_TARGET) + (path_sep() + current if current else "")
    return env


def installed_version(dist_name: str) -> str | None:
    code = (
        "import importlib.metadata as m; "
        f"print(m.version({dist_name!r}))"
    )
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                       env=python_env(), encoding="utf-8", errors="replace")
    if p.returncode != 0:
        return None
    return p.stdout.strip() or None


def import_ok(module: str) -> bool:
    p = subprocess.run(
        [sys.executable, "-c", f"import {module}"],
        capture_output=True,
        text=True,
        env=python_env(),
        encoding="utf-8",
        errors="replace",
    )
    return p.returncode == 0


def python_status() -> tuple[list[dict], list[str]]:
    """校验依赖：版本匹配 **且** 实际可导入才算 ok。

    旧实现只看版本号，导致「版本对但 ABI 不匹配」的 C 扩展（如 lxml）被误判为
    已安装，永久跳过重装。加入 import 实测后，这类损坏会被识别并触发修复。
    """
    rows = []
    missing = []
    for name, expected in required_requirements():
        actual = installed_version(name)
        module = DIST_IMPORT[name]
        version_ok = actual == expected
        import_state = import_ok(module) if version_ok else False
        ok = version_ok and import_state
        rows.append({"name": name, "expected": expected, "actual": actual, "ok": ok,
                     "import_ok": import_state})
        if not ok:
            missing.append(f"{name}=={expected}")
    return rows, missing


def req_hash() -> str:
    """requirements.txt 内容哈希，作为缓存失效依据。"""
    return hashlib.sha256(REQ_FILE.read_bytes()).hexdigest()


def _runtime_fingerprint() -> str:
    """解释器 + 目标目录指纹：任一变化都应使 ready 缓存失效。"""
    return f"{interpreter_tag()}|{PY_TARGET}"


#: 缓存命中时必须能导入的核心模块（一次子进程覆盖四件套，成本极低）
CORE_IMPORTS = ("docx", "pptx", "openpyxl", "pypdf")

#: 低版本 Python（纯 Python 能力集）实际提供的能力对应模块
DEGRADED_IMPORTS = ("openpyxl", "pypdf")


def required_imports() -> tuple[str, ...]:
    """当前能力等级需要验证可导入的模块集合。"""
    return DEGRADED_IMPORTS if degraded_mode() else CORE_IMPORTS


def core_imports_ok() -> bool:
    """一次性验证四件套核心模块可导入。

    ready cache 只靠「版本号 + 目录存在」判断是不够的：目录可能残留 ABI 不匹配的
    二进制，或安装被中断只写了一半。缓存命中前做一次哨兵导入，避免把坏环境误判为
    READY 并跳过修复。
    """
    code = "import " + ", ".join(required_imports())
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                       env=python_env(), encoding="utf-8", errors="replace")
    return p.returncode == 0


def ready_cache_valid(arch: str) -> list[dict] | None:
    """
    读取 ready 缓存：requirements 哈希 + 架构 + 解释器指纹 + runtime 目录均匹配时，
    返回缓存的 python 依赖健康行（跳过逐包子进程校验，二次运行提速）。
    任一条件不满足或缓存损坏则返回 None（走完整校验）。
    """
    if not READY_CACHE.exists() or not PY_TARGET.is_dir():
        return None
    try:
        data = json.loads(READY_CACHE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if data.get("req_hash") != req_hash():
        return None
    if data.get("arch") != arch:
        return None
    if data.get("runtime") != _runtime_fingerprint():
        return None
    rows = data.get("python_rows")
    if not isinstance(rows, list) or not rows:
        return None
    # 仅信任全部 ok 的缓存
    if not all(r.get("ok") for r in rows):
        return None
    # 版本号正确不代表导入可用（ABI 混装 / 半截安装），必须实测
    if not core_imports_ok():
        return None
    return rows


def write_ready_cache(arch: str, py_rows: list[dict]) -> None:
    try:
        RUNTIME_ROOT.mkdir(parents=True, exist_ok=True)
        READY_CACHE.write_text(
            json.dumps({"req_hash": req_hash(), "arch": arch,
                        "runtime": _runtime_fingerprint(),
                        "python_rows": py_rows}, ensure_ascii=False),
            encoding="utf-8",
        )
    except OSError:
        pass


def pip_available() -> bool:
    """当前解释器是否带有可用 pip（便携 Python / 精简安装可能缺 pip）。"""
    try:
        p = subprocess.run([sys.executable, "-m", "pip", "--version"],
                           capture_output=True, text=True, timeout=30,
                           encoding="utf-8", errors="replace")
        return p.returncode == 0
    except Exception:
        return False


def ensure_pip() -> tuple[bool, str]:
    """确保 ``python -m pip`` 可用；缺失时用内置 ensurepip 补装。

    便携 Python（python-build-standalone）若裁剪了 ensurepip/pip，后续
    ``pip install`` 会直接报 No module named pip，导致整个初始化失败。
    """
    if pip_available():
        return True, "pip ok"
    try:
        p = subprocess.run([sys.executable, "-m", "ensurepip", "--upgrade"],
                           capture_output=True, text=True, timeout=300,
                           encoding="utf-8", errors="replace")
        if p.returncode == 0 and pip_available():
            return True, "pip bootstrapped via ensurepip"
        return False, f"ensurepip failed: {(p.stderr or p.stdout or '')[-400:]}"
    except Exception as exc:
        return False, f"ensurepip error: {exc}"


def build_pip_base_cmd() -> list[str]:
    return [
        sys.executable, "-m", "pip", "install",
        "--disable-pip-version-check", "--no-cache-dir", "--upgrade",
        "--target", str(PY_TARGET),
    ]


def pip_install(cmd: list[str], env: dict[str, str]) -> tuple[bool, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600,
                           encoding="utf-8", errors="replace")
        out = (p.stdout or "") + (p.stderr or "")
        return p.returncode == 0, out[-800:]
    except Exception as exc:
        return False, str(exc)


def _norm(name: str) -> str:
    """pip 分发包名规范化：统一小写、下划线转连字符。"""
    return name.strip().lower().replace("_", "-")


def available_local_specs(arch: str) -> list[str]:
    """
    返回当前平台可用的本地 wheel 覆盖的包名（含 any 通用目录 + 平台目录）。
    只统计实际存在的 wheel 文件，避免声明了却缺文件。
    """
    dirs = [WHEELS_DIR / d for d in wheel_dirs_for(arch)]
    names: set[str] = set()
    for d in dirs:
        if not d.is_dir():
            continue
        for f in d.glob("*.whl"):
            # wheel 命名：{name}-{version}(-{build})?-{python}-{abi}-{platform}.whl
            parts = f.name.split("-")
            name_parts = []
            for part in parts:
                if part and part[0].isdigit():
                    break
                name_parts.append(part)
            if not name_parts:
                continue
            names.add(_norm("-".join(name_parts)))
    return sorted(names)


def local_wheel_dirs(arch: str) -> list[str]:
    """当前平台实际存在的本地 wheel 目录（any + 共享 + 平台目录）。"""
    dirs = []
    for d in wheel_dirs_for(arch):
        p = WHEELS_DIR / d
        if p.is_dir():
            dirs.append(str(p))
    return dirs


def install_from_local(specs: list[str], arch: str) -> tuple[bool, str]:
    """尝试从本地 wheels 目录离线安装。返回 (成功?, 输出摘要)。"""
    find_links = local_wheel_dirs(arch)
    if not find_links:
        return False, f"no local wheel dirs for platform={wheel_platform_dir(arch)}"
    cmd = build_pip_base_cmd() + ["--no-index"]
    for fl in find_links:
        cmd += ["--find-links", fl]
    cmd += list(specs)
    ok, out = pip_install(cmd, python_env())
    if ok:
        return True, f"offline install ok via {find_links}"
    return False, f"offline install failed: {out}"


def install_from_internet(specs: list[str], index_url: str | None = None) -> tuple[bool, str]:
    """联网兜底：按国内镜像优先的顺序尝试安装。

    中国网络环境下官方 PyPI 常常很慢或超时，因此默认依次尝试
    ``platform_support.PIP_INDEX_MIRRORS``（清华 / 阿里云 / 腾讯云 → 官方）。
    任一镜像成功即返回；全部失败时把最后一次输出带回给调用方。
    可用 ``--pip-index`` 或环境变量 ``OPEN_OFFICE_PIP_INDEX`` 指定优先源。
    """
    indexes = [index_url] if index_url else pip_index_mirrors()
    failures: list[str] = []
    for idx in indexes:
        cmd = build_pip_base_cmd() + [
            "-i", idx, "--trusted-host", _trusted_host(idx),
            "--timeout", "20", "--retries", "1",
        ] + list(specs)
        ok, out = pip_install(cmd, python_env())
        if ok:
            return True, f"online install ok via {idx}"
        failures.append(f"{idx}: {out[-200:]}")
    return False, "online install failed: " + " | ".join(failures)


def _trusted_host(index_url: str) -> str:
    """从 index URL 提取 host，供 pip ``--trusted-host`` 在证书缺失时使用。"""
    from urllib.parse import urlparse
    try:
        return urlparse(index_url).netloc or index_url
    except ValueError:
        return index_url


def dir_size(path: Path) -> int:
    total = 0
    if not path.exists():
        return 0
    for p in path.rglob("*"):
        try:
            if p.is_file():
                total += p.stat().st_size
        except OSError:
            pass
    return total


def mib(n: int) -> float:
    return round(n / 1024 / 1024, 2)


BIN_DIR = launcher_dir()


def _posix_launcher(py: str, target: str) -> str:
    """POSIX sh 启动器内容。

    用 ``${PYTHONPATH:+:...}`` 而不是 ``target:${PYTHONPATH:-}``：后者在
    PYTHONPATH 为空时会留下一个尾冒号，Python 会把空项解析成当前目录并插入
    sys.path，可能被同名脚本遮蔽标准库/依赖包（runtime.py 就专门清掉空项）。
    """
    import shlex
    return (
        "#!/bin/sh\n"
        "# open-office-skill runtime launcher (generated by auto/init.py)\n"
        f'PYTHONPATH="{shlex.quote(target)}${{PYTHONPATH:+:$PYTHONPATH}}" exec {shlex.quote(py)} "$@"\n'
    )


def _windows_launcher(py: str, target: str) -> str:
    """Windows .cmd 启动器内容（PYTHONPATH 用分号分隔）。

    仅当已有 PYTHONPATH 时才追加；否则 ``target;`` 的空项会被 Python 当作
    当前目录加入 sys.path。全部使用 ASCII 文本，避免 cmd 按 cp936 解析 UTF-8 乱码。
    """
    return (
        "@echo off\r\n"
        "rem open-office-skill runtime launcher (generated by auto/init.py)\r\n"
        "setlocal\r\n"
        "set \"PYTHONUTF8=1\"\r\n"
        "set \"PYTHONIOENCODING=utf-8\"\r\n"
        f'set "_OO_RUNTIME={target}"\r\n'
        # 不能用括号块：块内 %PYTHONPATH% 在解析期就展开，未定义时会拼出 "target;"
        # 尾空项（Python 会把它当成当前目录加入 sys.path）。分两行各自解析即可。
        "if defined PYTHONPATH set \"PYTHONPATH=%_OO_RUNTIME%;%PYTHONPATH%\"\r\n"
        "if not defined PYTHONPATH set \"PYTHONPATH=%_OO_RUNTIME%\"\r\n"
        f'"{py}" %*\r\n'
        "exit /b %ERRORLEVEL%\r\n"
    )


def ensure_path_entry(launcher_path: Path) -> str:
    """把启动器目录写入用户级 PATH（只做一次，失败不阻断初始化）。

    问题背景：init.py 生成的 office-python.cmd 一直待在
    %LOCALAPPDATA%\open-office-skill\bin，但从未进入 PATH，导致后续所有
    ``office-python ...`` 调用报 CommandNotFoundException，Agent 只能逐个探测环境。

    - Windows：改注册表 HKCU\Environment\Path（用户级，不需要管理员权限），
      并广播 WM_SETTINGCHANGE，让新开的终端立刻生效；
    - POSIX：写入 ~/.local/bin 的 PATH 片段（~/.profile / ~/.bashrc 已加入则跳过）。

    返回状态字符串，供报告与 CLI 提示使用。
    """
    entry = str(launcher_path)
    if is_windows():
        try:
            import winreg
            key_path = r"Environment"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0,
                                winreg.KEY_READ | winreg.KEY_WRITE) as key:
                try:
                    current, _ = winreg.QueryValueEx(key, "Path")
                except FileNotFoundError:
                    current = ""
                parts = [p for p in (current or "").split(";") if p]
                if entry.lower() in (p.lower() for p in parts):
                    return "already-present"
                parts.append(entry)
                winreg.SetValueEx(key, "Path", 0, winreg.REG_EXPAND_SZ, ";".join(parts))
            # 通知系统环境变量已变更（新开的终端会重新读取 PATH）
            try:
                import ctypes
                HWND_BROADCAST = 0xFFFF
                WM_SETTINGCHANGE = 0x001A
                ctypes.windll.user32.SendMessageTimeoutW(
                    HWND_BROADCAST, WM_SETTINGCHANGE, 0, "Environment", 0, 1000, None)
            except Exception:
                pass
            return "added"
        except Exception as exc:          # 注册表不可写时不能阻断初始化
            return f"failed: {exc}"
    profile = Path.home() / ".profile"
    line = f'export PATH="{entry}:$PATH"'
    try:
        text = profile.read_text(encoding="utf-8") if profile.exists() else ""
        if line in text:
            return "already-present"
        with profile.open("a", encoding="utf-8") as fh:
            if text and not text.endswith("\n"):
                fh.write("\n")
            fh.write(line + "\n")
        return "added"
    except OSError as exc:
        return f"failed: {exc}"


def install_launchers() -> list[Path]:
    """
    生成 office-python / office-run 便捷启动器（消除手动拼 PYTHONPATH 的成本）。
    POSIX 输出 sh 脚本，Windows 输出 .cmd；目录不可写时静默跳过。
    """
    created: list[Path] = []
    try:
        BIN_DIR.mkdir(parents=True, exist_ok=True)
    except OSError:
        return created

    py = str(sys.executable)
    target = str(PY_TARGET)
    windows = is_windows()
    content = _windows_launcher(py, target) if windows else _posix_launcher(py, target)
    suffix = ".cmd" if windows else ""

    for name in ("office-python", "office-run"):
        p = BIN_DIR / f"{name}{suffix}"
        try:
            with open(p, "w", encoding="utf-8", newline="" if windows else None) as fh:
                fh.write(content)
            if not windows:
                p.chmod(0o755)
            created.append(p)
        except OSError:
            continue
    return created


def _params_literal(body: str = "{}") -> str:
    """按当前平台生成可直接复制的 ``--params`` 参数（POSIX 单引号 / Windows 双引号）。

    cmd / PowerShell 不会剥离单引号，文档里照抄 ``'{}'`` 会原样传给 Python 导致
    JSON 解析失败，因此 Windows 下统一用双引号。
    """
    if os_family() == "windows":
        return '"' + body.replace('"', '\\"') + '"'
    return "'" + body.replace("'", "'\\''") + "'"


def _code_fence() -> str:
    """命令示例使用的代码块语言标记（Windows 用 bat，其余 bash）。"""
    return "bat" if os_family() == "windows" else "bash"


def write_report(report: dict) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "init.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    system = report.get("system") or {}
    python_rows = report.get("python") or []
    # 从报告行推导缺失依赖，不能引用 main() 的局部变量（否则依赖缺失分支会 NameError）
    python_missing = [row.get("name") for row in python_rows if not row.get("ok")]
    fence = _code_fence()
    params_empty = _params_literal("{}")
    lines = [
        "# OpenOffice Skill initialization report (adaptive, cross-platform)",
        "",
        f"- status: **{report.get('status')}**",
        f"- elapsed: **{report.get('elapsed_seconds')} s**",
        f"- platform: **{report.get('platform', '-')}** / arch **{report.get('detected_arch', '-')}**",
        f"- interpreter: **{report.get('interpreter', '-')}**",
        f"- install_mode: **{report.get('install_mode')}**",
        f"- network_install: **{report.get('network_install')}**",
        f"- python runtime size: **{report.get('python_runtime_mib')} MiB**",
        "",
        "## System capabilities",
        "",
    ]
    for key, value in system.items():
        icon = "OK" if value.get("ok") else "MISSING"
        detail = value.get("version") or value.get("path") or "-"
        lines.append(f"- {icon} `{key}`: {detail}")
        if not value.get("ok") and value.get("hint"):
            lines.append(f"  - install: `{value['hint']}`")
    lines += ["", "## Python dependencies", ""]
    for row in python_rows:
        icon = "OK" if row.get("ok") else "MISSING"
        lines.append(f"- {icon} `{row.get('name')}` expected `{row.get('expected')}`, actual `{row.get('actual')}`")
        if row.get("actual") and not row.get("ok") and not row.get("import_ok", True):
            lines.append("  - version matches but import failed: ABI mismatch, reinstall required")
    lines += ["", "## Quick start", ""]
    lines.append("环境就绪后，无需手动设置 PYTHONPATH，直接使用便捷启动器：")
    lines.append("")
    lines.append(f"```{fence}")
    launcher_path = report.get("launcher_dir", str(BIN_DIR))
    if os_family() == "windows":
        lines.append(f'set "PATH={launcher_path};%PATH%"')
    else:
        lines.append(f'export PATH="{launcher_path}:$PATH"')
    smoke_script = SKILL_ROOT / "scripts" / "common" / "smoke.py"
    cli_script = SKILL_ROOT / "scripts" / "cli" / "office_cli.py"
    windows = os_family() == "windows"
    # Windows 路径常含空格（用户名 / Program Files），路径参数必须加引号
    smoke_arg = f'"{smoke_script}"' if windows else str(smoke_script)
    cli_arg = f'"{cli_script}"' if windows else str(cli_script)
    lines.append("office-python --version")
    if windows:
        lines.append(f"office-run {smoke_arg}")
    else:
        lines.append(f"office-run {smoke_arg}   # 一键验证四格式可用")
    lines.append("```")
    lines.append("")
    lines.append("四件套统一 CLI（推荐）：")
    lines.append("")
    lines.append(f"```{fence}")
    lines.append(f"office-python {cli_arg} --tool list_tools --params {params_empty}")
    lines.append("```")
    lines.append("")
    lines.append("等效于系统 Python 的替代写法：")
    lines.append("")
    if os_family() == "windows":
        lines.append("```bat")
        lines.append(f'set "PYTHONPATH={report.get("runtime_path")}"')
        lines.append(f'python "{SKILL_ROOT / "scripts" / "common" / "smoke.py"}"')
        lines.append("```")
    else:
        lines.append("```bash")
        lines.append(f'export PYTHONPATH="{report.get("runtime_path")}"')
        lines.append(f"python3 {SKILL_ROOT / 'scripts' / 'common' / 'smoke.py'}")
        lines.append("```")

    # 下一步最小步骤：按状态只给必要动作，避免用户面对一屏说明不知从哪开始
    lines += ["", "## Next step", ""]
    status_now = report.get("status")
    degraded = report.get("degraded_capabilities") or []
    if status_now == "PYTHON_RUNTIME_INCOMPLETE":
        lines.append("**Python 依赖未就绪，四件套不可用。** 先修复依赖：")
        lines.append("")
        if os_family() == "windows":
            lines.append("```bat")
            lines.append("auto\\bootstrap.cmd                   :: 一键引导（缺 Python 也能用）")
            lines.append("py -3 auto/init.py                   :: 重试（离线优先）")
            lines.append("py -3 auto/init.py --force-online    :: 仍失败则强制联网")
            lines.append("```")
        else:
            lines.append("```bash")
            lines.append("python3 auto/init.py            # 重试（离线优先）")
            lines.append("python3 auto/init.py --force-online   # 仍失败则强制联网")
            lines.append("```")
        if python_missing:
            lines.append("")
            lines.append(f"缺失：{', '.join(python_missing)}")
    elif degraded:
        lines.append("**四件套读写已可用**，以下扩展能力暂不可用（不影响创建/编辑/检查）：")
        lines.append("")
        for name in degraded:
            hint = (system.get(name) or {}).get("hint") or missing_tool_hint(name)
            lines.append(f"- `{name}`：`{hint}`")
        lines.append("")
        lines.append(f"```{fence}")
        lines.append(f"office-python scripts/cli/office_cli.py --tool quickstart --params {params_empty}")
        lines.append("```")
    else:
        lines.append("**环境完全就绪**，可直接开始：")
        lines.append("")
        lines.append(f"```{fence}")
        lines.append(f"office-python scripts/cli/office_cli.py --tool list_tools --params {params_empty}")
        lines.append("```")

    (REPORT_DIR / "init.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _relaunch(cand: str) -> int:
    """用指定解释器重新执行本脚本，透传原有参数。"""
    parts = cand.split()
    exe = shutil.which(parts[0]) or parts[0]
    rel = subprocess.run(
        [exe] + parts[1:] + [str(Path(__file__).resolve())] + sys.argv[1:],
        env=os.environ.copy(),
    )
    return rel.returncode


def _interpreter_ready() -> bool:
    """当前解释器是否既满足最低版本、又有可用的内置 wheel。

    只有这两条都满足，才可能在无网络环境下完成安装；否则应换解释器。
    若本平台本身没有内置 wheel（如 Linux），则不因缺少 wheel 而拒绝——
    此时只能联网安装，仍可继续。
    """
    if not python_version_ok():
        return False
    has_any_platform_wheel = any(
        whl.suffix == ".whl" and "none-any" not in whl.name
        for d in WHEELS_DIR.glob("*") if d.is_dir()
        for whl in d.glob("*.whl")
    )
    if not has_any_platform_wheel:
        return True                      # 没有平台 wheel 可用，交由联网兜底
    return _wheel_abi_available(abi_tag_of_runtime())


def main() -> int:
    configure_stdio()  # Windows 控制台默认 cp936，打印中文/箭头符号会崩
    parser = argparse.ArgumentParser(
        description="Adaptive OpenOffice Skill initializer (offline-first, PyPI fallback, macOS/Linux/Windows).")
    parser.add_argument("--check-only", action="store_true", help="Only inspect; never install.")
    parser.add_argument("--force-online", action="store_true", help="Skip local wheels; force PyPI install.")
    parser.add_argument("--allow-degraded", action="store_true",
                        help="Deprecated: missing system tools no longer fail by default.")
    parser.add_argument("--strict", action="store_true",
                        help="Fail if any system tool (soffice/pandoc/poppler) is missing.")
    parser.add_argument("--wheels-dir", default=str(WHEELS_DIR), help="Path to wheels directory.")
    parser.add_argument("--force-check", action="store_true", help="Ignore ready-cache and re-verify all dependencies.")
    parser.add_argument("--pip-index", default=None,
                        help="Preferred pip index URL (default: China mirrors first, then PyPI).")
    args = parser.parse_args()

    start = time.monotonic()

    # 解释器自检
    #
    # 三条路径，按代价从低到高：
    #   1) 版本过低              -> 先找本机更高版本解释器切换；找不到则进入「降级能力集」
    #                              （只装纯 Python 的 xlsx/pdf 依赖），而不是直接判死；
    #   2) 版本够但无内置 wheel  -> 先尝试换到有内置包的版本（离线更快），
    #                              换不到也不阻断：直接联网安装即可（pip 很快）；
    #   3) 都满足                -> 走离线优先。
    #
    # 历史行为是「版本过低直接 return 3」，导致 Python 3.8/3.9 机器上 Agent 拿不到
    # 任何工具、只能裸写 openpyxl；现在改为能力分级降级，至少保住 Excel/PDF 能力。
    if not python_version_ok():
        cand, reason = find_suitable_interpreter()
        if cand:
            print(f"[SWITCH] Python {sys.version.split()[0]} is too old; re-launching with {cand}")
            return _relaunch(cand)
        print(f"[DEGRADED] Python {sys.version.split()[0]} < "
              f"{MIN_PYTHON[0]}.{MIN_PYTHON[1]}: 启用纯 Python 能力集 "
              f"({', '.join(DEGRADED_PURE_PYTHON)})，Excel/PDF 可用，Word/PPT 不可用。")
        print(f"[HINT] {REQUIRED_PYTHON_HINT}")

    if not degraded_mode() and not _wheel_abi_available(abi_tag_of_runtime()):
        cand, reason = find_suitable_interpreter()
        if cand:
            print(f"[SWITCH] Python {sys.version.split()[0]} has no bundled wheels; "
                  f"switching to {cand} (offline-ready)")
            return _relaunch(cand)
        # 找不到更合适的版本：直接联网装，不必让用户人工判断
        if not args.force_online:
            print(f"[INFO] no bundled wheels for {abi_tag_of_runtime()}; "
                  f"will install from PyPI (network required)")
            args.force_online = True
    elif degraded_mode():
        # 降级模式：低版本解释器的 ABI 与内置 cp312 包不匹配，只能联网安装纯 Python 依赖
        if not args.force_online:
            print(f"[INFO] Python {sys.version.split()[0]} 使用纯 Python 能力集，"
                  f"内置包 ABI 不匹配，走联网安装")
            args.force_online = True

    # 升级路径：旧共享 runtime 若 ABI 兼容，直接迁移，免去重新下载
    adopt_note = None if args.check_only else _adopt_legacy_runtime()
    if adopt_note:
        print(f"[MIGRATE] {adopt_note}")

    before = dir_size(PY_TARGET)
    arch = detect_arch()
    wheels_dir = Path(args.wheels_dir)

    system = {name: command_status(name, argv) for name, argv in SYSTEM_CAPABILITIES.items()}

    # ready 缓存命中：跳过逐包子进程校验（requirements/解释器/runtime 未变时）
    cache_hit = False
    py_rows: list[dict] = []
    missing: list[str] = []
    if not args.check_only and not args.force_check:
        cached = ready_cache_valid(arch)
        if cached is not None:
            py_rows, missing = cached, []
            cache_hit = True

    if not cache_hit:
        py_rows, missing = python_status()

    install_mode = "none"
    network_install = False

    print(f"[CHECK] platform: {os_family()} / arch: {arch}")
    print(f"[CHECK] interpreter: {interpreter_tag()}")
    print(f"[CHECK] runtime target: {PY_TARGET}")
    print("[CHECK] system runtime")
    for name, status in system.items():
        print(f"  {'OK' if status['ok'] else 'MISSING'} {name}: "
              f"{status.get('version') or status.get('path') or '-'}")
        if not status.get("ok") and status.get("hint"):
            print(f"    hint: {status['hint']}")
    print(f"[CHECK] Python packages to install: {', '.join(missing) if missing else 'none'}"
          + (" (from ready-cache)" if cache_hit else ""))

    # 明确提示 wheel 目录缺失：Windows ARM64 目前没有内置目录，会静默走联网，需说明原因
    if missing and not args.check_only and not (wheels_dir / wheel_platform_dir(arch)).is_dir():
        print(f"[WARN] 没有内置 wheels/{wheel_platform_dir(arch)} 目录："
              f"该平台将走联网安装（Windows ARM64 暂未打包离线 wheels）。")

    if missing and not args.check_only:
        pip_ok, pip_msg = ensure_pip()
        if not pip_ok:
            print(f"[WARN] pip unavailable: {pip_msg}")
        if not args.force_online:
            local_covers = set(available_local_specs(arch))
            local_missing = [s for s in missing if _norm(s.split("==", 1)[0]) in local_covers]
            remote_missing = [s for s in missing if _norm(s.split("==", 1)[0]) not in local_covers]
            print(f"[INSTALL] wheels platform dir: {wheel_platform_dir(arch)}; "
                  f"local covers {len(local_missing)} pkgs, remote-only {len(remote_missing)} pkgs")
            if not local_covers:
                print(f"[INSTALL] no bundled wheels for {os_family()}/{arch}: "
                      f"offline-first unavailable on this platform, falling back to PyPI")
            if local_missing:
                ok, info = install_from_local(local_missing, arch)
                print(f"[INSTALL] offline attempt -> {'OK' if ok else 'FAIL'} ({info[:160]})")
                if ok:
                    install_mode = f"offline:{wheel_platform_dir(arch)}"
                    # 离线装完立即复检：已满足的依赖不能再走联网，否则离线优先形同虚设
                    py_rows, remaining = python_status()
                    if not remaining:
                        print("[INSTALL] all dependencies satisfied offline; skip PyPI")
                        missing = []
                    else:
                        missing = remaining
            if missing:
                print(f"[INSTALL] fallback to PyPI for: {', '.join(missing)}")
                ok, info = install_from_internet(missing, args.pip_index)
                print(f"[INSTALL] online attempt -> {'OK' if ok else 'FAIL'} ({info[:160]})")
                if ok:
                    network_install = True
                    install_mode = install_mode + "+online" if install_mode != "none" else "online"
        else:
            print("[INSTALL] force-online: installing all from mirrors/PyPI")
            ok, info = install_from_internet(missing, args.pip_index)
            print(f"[INSTALL] online attempt -> {'OK' if ok else 'FAIL'} ({info[:160]})")
            network_install = ok
            install_mode = "online"

        py_rows, missing = python_status()

    system_missing = [name for name, status in system.items() if not status["ok"]]
    python_missing = [row["name"] for row in py_rows if not row["ok"]]

    if python_missing:
        status = "PYTHON_RUNTIME_INCOMPLETE"
    elif degraded_mode():
        # 低版本 Python 只有纯 Python 能力集：不是完全就绪，但 Excel/PDF 可用
        status = "DEGRADED_CORE"
    elif system_missing:
        status = "SYSTEM_RUNTIME_MISSING" if args.strict else "CORE_READY"
    else:
        status = "READY"

    after = dir_size(PY_TARGET)
    # 只要四件套 Python 能力可用就生成启动器，不被系统工具连带阻断
    launchers = install_launchers() if status != "PYTHON_RUNTIME_INCOMPLETE" else []
    path_entry_status = "skipped"
    if launchers and not args.check_only:
        # 启动器只写文件不会自动生效：把 bin 目录加入用户级 PATH，
        # 否则 Agent 调用 `office-python` 会直接 CommandNotFoundException。
        path_entry_status = ensure_path_entry(BIN_DIR)
    if status in ("READY", "CORE_READY", "SYSTEM_RUNTIME_MISSING", "DEGRADED_CORE") and not args.check_only:
        write_ready_cache(arch, py_rows)
    report = {
        "status": status,
        "elapsed_seconds": round(time.monotonic() - start, 3),
        "platform": os_family(),
        "detected_arch": arch,
        "interpreter": interpreter_tag(),
        "install_mode": install_mode,
        "network_install": network_install,
        "ready_cache_hit": cache_hit,
        "system": system,
        "python": py_rows,
        "system_missing": system_missing,
        "python_missing": python_missing,
        "degraded_capabilities": [
            CAPABILITY_REQUIREMENTS[name] for name in system_missing if name in CAPABILITY_REQUIREMENTS
        ],
        "degraded_python_mode": degraded_mode(),
        "available_capabilities": (
            ["xlsx_read_write", "pdf_read_write"] if degraded_mode()
            else ["docx", "xlsx", "pptx", "pdf"]
        ),
        "python_runtime_mib": mib(after),
        "python_runtime_delta_mib": mib(max(0, after - before)),
        "runtime_path": str(PY_TARGET),
        "runtime_base": str(RUNTIME_ROOT / "python"),
        "launcher_dir": str(BIN_DIR),
        "launchers": [str(p) for p in launchers],
        "path_entry_status": path_entry_status,
        "wheels_exist": {
            "any": (wheels_dir / "any").is_dir(),
            "shared_dir": shared_wheel_dir(arch),
            "shared": bool(shared_wheel_dir(arch)) and (wheels_dir / shared_wheel_dir(arch)).is_dir(),
            "platform_dir": wheel_platform_dir(arch),
            "platform": (wheels_dir / wheel_platform_dir(arch)).is_dir(),
        },
    }
    write_report(report)
    print(f"[DONE] platform={os_family()} arch={arch} mode={install_mode} status={status}"
          + (" cache=hit" if cache_hit else "") + f"; report={REPORT_DIR / 'init.md'}")

    if python_missing:
        if degraded_mode():
            print("[ERROR] 纯 Python 能力集（openpyxl/pypdf）未就绪。请检查网络或用 --force-online 重试。")
        else:
            print("[ERROR] Python 依赖未就绪，四件套不可用。请检查网络或用 --force-online 重试。")
        return 2
    if status == "DEGRADED_CORE":
        print("[WARN] 当前 Python "
              f"{sys.version_info.major}.{sys.version_info.minor} 低于推荐版本，已启用降级能力集："
              "Excel/PDF 读写可用，Word/PPT 不可用。")
        print("[HINT] 升级到 Python 3.10+ 可解锁完整四件套（见上方 HINT）。")
    if system_missing:
        print(f"[WARN] 四件套读写已可用（{status}）；以下扩展能力降级：{', '.join(system_missing)}")
        for name in system_missing:
            hint = system[name].get("hint")
            if hint:
                print(f"       {name}: {hint}")

    init_cmd = "py -3 auto/init.py" if os_family() == "windows" else "python3 auto/init.py"
    if status == "PYTHON_RUNTIME_INCOMPLETE":
        print(f"[NEXT] 依赖未就绪：重跑 `{init_cmd}`，仍失败则加 --force-online")
    elif status == "DEGRADED_CORE":
        print("[NEXT] 降级模式已就绪：可用 xlsx_* / pdf_* 工具；升级 Python 3.10+ 解锁全量")
    elif system_missing:
        print("[NEXT] 四件套已可用；需要转换/渲染时按上面 hint 安装对应工具")
    else:
        print("[NEXT] 完全就绪，可直接调用 CLI：--tool list_tools")

    if launchers:
        print(f"[QUICKSTART] launchers ready: {', '.join(str(p) for p in launchers)}")
        print(f"[QUICKSTART] PATH entry: {path_entry_status} ({BIN_DIR})")
        if os_family() == "windows":
            print(f'[QUICKSTART] 当前终端立即生效: set "PATH={BIN_DIR};%PATH%"')
        else:
            print(f'[QUICKSTART] 当前终端立即生效: export PATH="{BIN_DIR}:$PATH"')
        print("[QUICKSTART] office-python --version")
        print(f"[QUICKSTART] office-run {SKILL_ROOT / 'scripts' / 'common' / 'smoke.py'}")
        print(f"[QUICKSTART] office-python {SKILL_ROOT / 'scripts' / 'cli' / 'office_cli.py'} "
              f"--tool doctor --params {_params_literal('{}')}")

    if status in ("READY", "CORE_READY", "DEGRADED_CORE"):
        return 0
    if status == "SYSTEM_RUNTIME_MISSING":
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
