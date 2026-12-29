#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 requirements.txt 的依赖下载为 skill 内置 wheels（离线开箱即用）。

用法::

    python3 bin/sync_wheels.py --platform macos-arm64
    python3 bin/sync_wheels.py --platform all
    python3 bin/sync_wheels.py --platform win-amd64 --python 3.12

设计目标：让 ``auto/init.py`` 的离线优先策略在 **所有主流平台** 真正生效。
旧版只内置了 manylinux（Linux cp311）的二进制 wheel，macOS/Windows 上
``--no-index`` 必然失败，只能联网回退，导致“离线优先”名存实亡。

产物布局（目录名与 wheel 平台标签一一对应）::

    wheels/any/              纯 Python（所有平台共用，唯一存放处）
    wheels/macos-arm64/      macOS Apple Silicon（macosx_*_arm64）
    wheels/macos-universal2/ macOS 通用二进制（macosx_*_universal2）
    wheels/macos-x86_64/     macOS Intel（macosx_*_x86_64）
    wheels/win-amd64/        Windows x64（win_amd64）
    wheels/manylinux-x86_64/ Linux x86_64
    wheels/manylinux-aarch64/Linux aarch64

**去重规则**：``universal2`` wheel 同一份二进制同时支持两种 macOS 架构，
统一收纳到 ``macos-universal2``，不再在两个架构目录各存一份。否则 lxml 这类
大包会被重复计入（实测可省约 8 MB）。纯 Python wheel 也只放 ``any``。

只下载 wheel、不下载 sdist：Skill 内置包应保证「解压即可用」，避免运行时编译。
"""
from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ags-open-office-skill"
REQ_FILE = SKILL / "requirements.txt"
WHEELS_DIR = SKILL / "wheels"

#: 平台目录 → pip 平台标签
PLATFORMS = {
    "manylinux-x86_64": [
        "manylinux2014_x86_64", "manylinux_2_17_x86_64", "manylinux_2_28_x86_64",
    ],
    "manylinux-aarch64": [
        "manylinux2014_aarch64", "manylinux_2_17_aarch64", "manylinux_2_28_aarch64",
    ],
    "macos-arm64": ["macosx_11_0_arm64", "macosx_12_0_arm64", "macosx_13_0_arm64", "macosx_14_0_arm64"],
    "macos-x86_64": ["macosx_10_9_x86_64", "macosx_11_0_x86_64", "macosx_12_0_x86_64"],
    "win-amd64": ["win_amd64"],
}

#: 纯 Python 包：进 wheels/any，所有平台通用
PURE_PYTHON = {
    "python-docx", "python-pptx", "openpyxl", "pypdf",
    "reportlab", "typing_extensions", "xlsxwriter", "et_xmlfile",
}


def parse_requirements() -> list[str]:
    out = []
    for raw in REQ_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        out.append(line)
    return out


def dist_name(spec: str) -> str:
    return spec.split("==", 1)[0].strip().lower().replace("_", "-")


def pip_download(specs: list[str], dest: Path, *, platforms: list[str] | None,
                 abi: str, python_version: str) -> tuple[bool, str]:
    """下载指定平台的 wheel（仅 wheel，不含 sdist）。"""
    cmd = [sys.executable, "-m", "pip", "download",
           "--only-binary=:all:", "--no-deps", "--dest", str(dest),
           "--python-version", python_version, "--implementation", "cp"]
    if platforms:
        for p in platforms:
            cmd += ["--platform", p]
    else:
        cmd += ["--abi", abi]
    cmd += specs
    proc = subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    return proc.returncode == 0, (proc.stdout or "") + (proc.stderr or "")


def detect_python_version() -> str:
    return f"{sys.version_info.major}.{sys.version_info.minor}"


def abi_tag(python_version: str) -> str:
    major, minor = python_version.split(".")[:2]
    return f"cp{major}{minor}"


def sync_any(python_version: str, force: bool) -> dict:
    """同步纯 Python 包到 wheels/any。"""
    dest = WHEELS_DIR / "any"
    dest.mkdir(parents=True, exist_ok=True)
    specs = [s for s in parse_requirements() if dist_name(s) in PURE_PYTHON]
    # any 目录只需要一次的纯 Python wheel，用 abi3/none 标签下载
    with tempfile.TemporaryDirectory() as td:
        ok, out = pip_download(specs, Path(td), platforms=None,
                              abi="none", python_version=python_version)
        moved = []
        if ok:
            for whl in sorted(Path(td).glob("*.whl")):
                target = dest / whl.name
                if target.exists() and not force:
                    continue
                shutil.copy2(whl, target)
                moved.append(whl.name)
        return {"dest": str(dest), "ok": ok, "added": moved,
                "output": out[-400:] if not ok else ""}


def is_universal2(whl: Path) -> bool:
    """判断是否为 macOS universal2 wheel（同时支持 Intel 与 Apple Silicon）。"""
    return "universal2" in whl.name


def sync_platform(platform: str, python_version: str, force: bool) -> dict:
    """同步某平台的二进制依赖；universal2 统一投放到 macos-universal2。"""
    dest = WHEELS_DIR / platform
    dest.mkdir(parents=True, exist_ok=True)
    shared = WHEELS_DIR / "macos-universal2" if platform.startswith("macos-") else None
    if shared:
        shared.mkdir(parents=True, exist_ok=True)
    # 平台目录只需要二进制包：纯 Python 已在 wheels/any，重复放到架构目录是浪费
    specs = [s for s in parse_requirements() if dist_name(s) not in PURE_PYTHON]
    with tempfile.TemporaryDirectory() as td:
        ok, out = pip_download(specs, Path(td), platforms=PLATFORMS[platform],
                              abi=abi_tag(python_version), python_version=python_version)
        moved = []
        if ok:
            for whl in sorted(Path(td).glob("*.whl")):
                # 纯 Python wheel 已统一放 wheels/any，架构目录不再重复保留
                if "(none-any)" in whl.name or "-none-any.whl" in whl.name:
                    continue
                # universal2 属于两架构共用，放 shared 目录避免重复存两份
                target_dir = shared if (shared and is_universal2(whl)) else dest
                target = target_dir / whl.name
                if target.exists() and not force:
                    continue
                shutil.copy2(whl, target)
                moved.append(f"{target_dir.name}/{whl.name}")
        return {"dest": str(dest), "ok": ok, "added": moved,
                "output": out[-600:] if not ok else ""}


def main() -> int:
    p = argparse.ArgumentParser(description="Sync bundled wheels for offline install per platform.")
    p.add_argument("--platform", default="all",
                   help="one of: " + ", ".join(PLATFORMS) + ", or all")
    p.add_argument("--python", default=detect_python_version(),
                   help="target python version, e.g. 3.12 (default: current minor)")
    p.add_argument("--force", action="store_true", help="overwrite existing wheels")
    p.add_argument("--skip-any", action="store_true", help="do not refresh wheels/any")
    args = p.parse_args()

    results = []
    if not args.skip_any:
        print(f"[SYNC] pure-python -> wheels/any (py{args.python})")
        r = sync_any(args.python, args.force)
        results.append(("any", r))
        print(f"  {'OK' if r['ok'] else 'FAIL'} added={len(r['added'])}")
        if not r["ok"]:
            print(f"  {r['output']}")

    targets = list(PLATFORMS) if args.platform == "all" else [args.platform]
    for plat in targets:
        if plat not in PLATFORMS:
            print(f"[SYNC] unknown platform: {plat}")
            return 2
        print(f"[SYNC] {plat} (cp{args.python.replace('.', '')})")
        r = sync_platform(plat, args.python, args.force)
        results.append((plat, r))
        print(f"  {'OK' if r['ok'] else 'FAIL'} added={len(r['added'])}")
        for name in r["added"]:
            print(f"    + {name}")
        if not r["ok"]:
            print(f"  {r['output']}")

    print()
    total = 0
    for dirpath in sorted(WHEELS_DIR.iterdir()):
        if dirpath.is_dir():
            size = sum(f.stat().st_size for f in dirpath.glob("*.whl"))
            total += size
            print(f"  {dirpath.name:<16} {len(list(dirpath.glob('*.whl'))):>2} wheels  {size / 1024 / 1024:5.1f} MiB")
    print(f"  {'total':<16} {total / 1024 / 1024:5.1f} MiB")

    failed = [name for name, r in results if not r["ok"]]
    if failed:
        print(f"\n[WARN] failed: {', '.join(failed)}")
        return 1
    print("\n[DONE] all wheel sets ready")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
