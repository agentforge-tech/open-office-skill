#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
open-office-skill 自适应架构初始化器（增强版）

安装策略（优先级从高到低）：
  1. 【本地离线】优先从 skill 内置 wheels 目录安装（按当前架构 + any 通用目录）
  2. 【联网兜底】本地 wheel 缺失/不兼容/安装失败时，自动回退 PyPI 在线安装

wheels 目录约定（放在本 skill 根目录下）：
    wheels/any/    纯 Python 通用 wheel（跨架构）
    wheels/amd64/  x86_64 平台相关 wheel
    wheels/arm64/  aarch64 平台相关 wheel
    wheels/<其他>/  未来新架构可继续扩展（如 riscv64 / ppc64le / s390x）

架构检测规则（platform.machine()）：
    x86_64 | amd64           -> amd64
    aarch64 | arm64          -> arm64
    riscv64                  -> riscv64
    ppc64le                  -> ppc64le
    s390x                    -> s390x
    其余                     -> unknown（直接走联网兜底，不强依赖本地 wheel）

兼容性：
    - Python 3.8+；不需要 root（全部装到用户目录 --target）
    - 依赖包存在多个补丁版本时优先用 requirements.txt 锁定版本
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import time

SKILL_ROOT = Path(__file__).resolve().parents[1]
REQ_FILE = SKILL_ROOT / "requirements.txt"
WHEELS_DIR = SKILL_ROOT / "wheels"
RUNTIME_ROOT = Path.home() / ".sandbox-agent" / "runtime" / "open-office-skill"
PY_TARGET = RUNTIME_ROOT / "python"
REPORT_DIR = Path.home() / ".sandbox-agent" / "reports" / "open-office-skill"
READY_CACHE = RUNTIME_ROOT / ".ready.json"

SYSTEM_CAPABILITIES = {
    "pandoc": ["pandoc", "--version"],
    "libreoffice": ["soffice", "--version"],
    "pdf_render": ["pdftoppm", "-v"],
    "pdf_info": ["pdfinfo", "-v"],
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


def detect_arch() -> str:
    """检测当前运行架构，返回归一化架构名；未知时返回 'unknown'。"""
    m = platform.machine().lower()
    return _ARCH_BY_MACHINE.get(m, m or "unknown")


def parse_requirements() -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for raw in REQ_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "==" not in line:
            raise RuntimeError(f"Only pinned requirements are supported: {line}")
        name, version = line.split("==", 1)
        out.append((name.strip(), version.strip()))
    return out


def command_status(name: str, argv: list[str]) -> dict:
    exe = shutil.which(argv[0])
    if not exe:
        return {"ok": False, "path": None, "version": None}
    try:
        p = subprocess.run(argv, capture_output=True, text=True, timeout=15)
        text = (p.stdout or p.stderr or "").strip().splitlines()
        return {"ok": p.returncode == 0, "path": exe, "version": text[0] if text else None}
    except Exception as exc:
        return {"ok": False, "path": exe, "version": str(exc)}


def python_env() -> dict[str, str]:
    env = os.environ.copy()
    current = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(PY_TARGET) + (os.pathsep + current if current else "")
    return env


def installed_version(dist_name: str) -> str | None:
    code = (
        "import importlib.metadata as m; "
        f"print(m.version({dist_name!r}))"
    )
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=python_env())
    if p.returncode != 0:
        return None
    return p.stdout.strip() or None


def import_ok(module: str) -> bool:
    p = subprocess.run(
        [sys.executable, "-c", f"import {module}"],
        capture_output=True,
        text=True,
        env=python_env(),
    )
    return p.returncode == 0


def python_status() -> tuple[list[dict], list[str]]:
    rows = []
    missing = []
    for name, expected in parse_requirements():
        actual = installed_version(name)
        module = DIST_IMPORT[name]
        # 版本精确匹配即视为已安装；import 检查作为健康信息保留在报告中，
        # 但不因 import 失败（如 tmpfs noexec、缺系统库等环境限制）误判为缺失而重装。
        version_ok = actual == expected
        import_state = import_ok(module) if version_ok else False
        ok = version_ok
        rows.append({"name": name, "expected": expected, "actual": actual, "ok": ok,
                     "import_ok": import_state})
        if not ok:
            missing.append(f"{name}=={expected}")
    return rows, missing


def req_hash() -> str:
    """requirements.txt 内容哈希，作为缓存失效依据。"""
    return hashlib.sha256(REQ_FILE.read_bytes()).hexdigest()


def ready_cache_valid(arch: str) -> list[dict] | None:
    """
    读取 ready 缓存：requirements 哈希 + 架构 + runtime 目录均匹配时，
    返回缓存的 python 依赖健康行（跳过 22 次子进程校验，二次运行提速）。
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
    rows = data.get("python_rows")
    if not isinstance(rows, list) or not rows:
        return None
    # 仅信任全部 ok 的缓存
    if not all(r.get("ok") for r in rows):
        return None
    return rows


def write_ready_cache(arch: str, py_rows: list[dict]) -> None:
    try:
        RUNTIME_ROOT.mkdir(parents=True, exist_ok=True)
        READY_CACHE.write_text(
            json.dumps({"req_hash": req_hash(), "arch": arch, "python_rows": py_rows},
                       ensure_ascii=False),
            encoding="utf-8",
        )
    except OSError:
        pass


def build_pip_base_cmd() -> list[str]:
    return [
        sys.executable, "-m", "pip", "install",
        "--disable-pip-version-check", "--no-cache-dir", "--upgrade",
        "--target", str(PY_TARGET),
    ]


def pip_install(cmd: list[str], env: dict[str, str]) -> tuple[bool, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600)
        out = (p.stdout or "") + (p.stderr or "")
        return p.returncode == 0, out[-800:]
    except Exception as exc:
        return False, str(exc)


def _norm(name: str) -> str:
    """pip 分发包名规范化：统一小写、下划线转连字符。"""
    return name.strip().lower().replace("_", "-")


def available_local_specs(arch: str) -> list[str]:
    """
    返回当前架构可用的本地 wheel 覆盖的包名（含 any 通用目录 + 架构目录）。
    只统计实际存在的 wheel 文件，避免声明了却缺文件。
    """
    dirs = [WHEELS_DIR / "any"]
    if arch != "unknown":
        dirs.append(WHEELS_DIR / arch)
    names: set[str] = set()
    for d in dirs:
        if not d.is_dir():
            continue
        for f in d.glob("*.whl"):
            # 从文件名解析分发名：wheel 命名规范为 {name}-{version}(-{build})?-{python}-{abi}-{platform}.whl
            # 例：openpyxl-3.1.5-py2.py3-none-any.whl -> 分发名 openpyxl
            #     lxml-6.1.1-cp311-cp311-manylinux_2_26_aarch64...whl -> 分发名 lxml
            parts = f.name.split("-")
            # 找出第一个纯数字版本段，前面的即分发名
            name_parts = []
            for part in parts:
                if part and part[0].isdigit():
                    break
                name_parts.append(part)
            if not name_parts:
                continue
            names.add(_norm("-".join(name_parts)))
    return sorted(names)


def install_from_local(specs: list[str], arch: str) -> tuple[bool, str]:
    """尝试从本地 wheels 目录离线安装。返回 (成功?, 输出摘要)。"""
    find_links = []
    for d in ("any", arch):
        p = WHEELS_DIR / d
        if p.is_dir():
            find_links.append(str(p))
    if not find_links:
        return False, f"no local wheel dirs for arch={arch}"
    # 用 --no-index 完全离线
    cmd = build_pip_base_cmd() + ["--no-index"]
    for fl in find_links:
        cmd += ["--find-links", fl]
    cmd += list(specs)
    ok, out = pip_install(cmd, python_env())
    if ok:
        return True, f"offline install ok via {find_links}"
    return False, f"offline install failed: {out}"


def install_from_internet(specs: list[str]) -> tuple[bool, str]:
    """联网兜底：从 PyPI 安装。"""
    cmd = build_pip_base_cmd() + list(specs)
    ok, out = pip_install(cmd, python_env())
    if ok:
        return True, "online install ok via PyPI"
    return False, f"online install failed: {out}"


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


BIN_DIR = Path.home() / ".local" / "bin"


def install_launchers() -> list[Path]:
    """
    生成 office-python / office-run 便捷启动器（消除手动拼 PYTHONPATH 的成本）。
    生成到 ~/.local/bin，若目录不可写则静默跳过（report 中会体现）。
    """
    created: list[Path] = []
    try:
        BIN_DIR.mkdir(parents=True, exist_ok=True)
    except OSError:
        return created
    py = shlex.quote(str(sys.executable))
    target = shlex.quote(str(PY_TARGET))
    launcher = (
        "#!/bin/sh\n"
        "# open-office-skill runtime launcher (generated by auto/init.py)\n"
        f'PYTHONPATH="{target}:${{PYTHONPATH:-}}" exec {py} "$@"\n'
    )
    for name in ("office-python", "office-run"):
        p = BIN_DIR / name
        try:
            p.write_text(launcher, encoding="utf-8")
            p.chmod(0o755)
            created.append(p)
        except OSError:
            continue
    return created


def write_report(report: dict) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "init.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# OpenOffice Skill initialization report (adaptive)",
        "",
        f"- status: **{report['status']}**",
        f"- elapsed: **{report['elapsed_seconds']} s**",
        f"- detected_arch: **{report['detected_arch']}**",
        f"- install_mode: **{report['install_mode']}**",
        f"- network_install: **{report['network_install']}**",
        f"- python runtime size: **{report['python_runtime_mib']} MiB**",
        "",
        "## System capabilities",
        "",
    ]
    for key, value in report["system"].items():
        icon = "OK" if value["ok"] else "MISSING"
        lines.append(f"- {icon} `{key}`: {value.get('version') or value.get('path') or '-'}")
    lines += ["", "## Python dependencies", ""]
    for row in report["python"]:
        icon = "OK" if row["ok"] else "MISSING"
        lines.append(f"- {icon} `{row['name']}` expected `{row['expected']}`, actual `{row['actual']}`")
    lines += ["", "## Quick start", ""]
    lines.append("环境就绪后，无需手动设置 PYTHONPATH，直接使用便捷启动器：")
    lines.append("")
    lines.append("```bash")
    lines.append(f'export PATH="{report["launcher_dir"]}:$PATH"')
    lines.append("office-python --version")
    lines.append(f"office-run {SKILL_ROOT / 'scripts' / 'common' / 'smoke.py'}   # 一键验证四格式可用")
    lines.append("```")
    lines.append("")
    lines.append("等效于系统 Python 的替代写法：")
    lines.append("")
    lines.append("```bash")
    lines.append(f'export PYTHONPATH="{report["runtime_path"]}"')
    lines.append(f"python3 {SKILL_ROOT / 'scripts' / 'common' / 'smoke.py'}")
    lines.append("```")
    (REPORT_DIR / "init.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Adaptive OpenOffice Skill initializer (offline-first, PyPI fallback).")
    parser.add_argument("--check-only", action="store_true", help="Only inspect; never install.")
    parser.add_argument("--force-online", action="store_true", help="Skip local wheels; force PyPI install.")
    parser.add_argument("--allow-degraded", action="store_true", help="Do not fail if image-level Office commands are missing.")
    parser.add_argument("--wheels-dir", default=str(WHEELS_DIR), help="Path to wheels directory.")
    parser.add_argument("--force-check", action="store_true", help="Ignore ready-cache and re-verify all dependencies.")
    args = parser.parse_args()

    start = time.monotonic()
    before = dir_size(PY_TARGET)
    arch = detect_arch()
    wheels_dir = Path(args.wheels_dir)

    system = {name: command_status(name, argv) for name, argv in SYSTEM_CAPABILITIES.items()}

    # ready 缓存命中：跳过 22 次子进程逐包校验（requirements/架构/runtime 未变时）
    cache_hit = False
    if not args.check_only and not args.force_check:
        cached = ready_cache_valid(arch)
        if cached is not None:
            py_rows, missing = cached, []
            cache_hit = True

    if not cache_hit:
        py_rows, missing = python_status()

    install_mode = "none"
    network_install = False

    print(f"[CHECK] detected arch: {arch}")
    print(f"[CHECK] system runtime")
    for name, status in system.items():
        print(f"  {'OK' if status['ok'] else 'MISSING'} {name}: {status.get('version') or status.get('path') or '-'}")
    print(f"[CHECK] Python packages to install: {', '.join(missing) if missing else 'none'}"
          + (" (from ready-cache)" if cache_hit else ""))

    if missing and not args.check_only:
        if not args.force_online:
            # 策略 1：本地 wheel 离线安装（按架构 + any）
            local_covers = set(available_local_specs(arch))
            local_missing = [s for s in missing if _norm(s.split("==", 1)[0]) in local_covers]
            remote_missing = [s for s in missing if _norm(s.split("==", 1)[0]) not in local_covers]
            print(f"[INSTALL] arch={arch} local wheel covers: {len(local_missing)} pkgs, remote-only: {len(remote_missing)} pkgs")
            if local_missing:
                ok, info = install_from_local(local_missing, arch)
                print(f"[INSTALL] offline attempt -> {'OK' if ok else 'FAIL'} ({info[:120]})")
                if ok:
                    install_mode = f"offline:{arch}"
                    py_rows, missing2 = python_status()
                    if not missing2:
                        missing = []
                    else:
                        # 离线只装了部分，剩余继续走远程
                        missing = missing2
                        print(f"[INSTALL] remaining after offline: {[m for m in missing2]}")
            if missing:
                # 策略 2：远程兜底
                print(f"[INSTALL] fallback to PyPI for: {', '.join(missing)}")
                ok, info = install_from_internet(missing)
                print(f"[INSTALL] online attempt -> {'OK' if ok else 'FAIL'} ({info[:120]})")
                if ok:
                    network_install = True
                    install_mode = install_mode + "+online" if install_mode != "none" else "online"
        else:
            print("[INSTALL] force-online: installing all from PyPI")
            ok, info = install_from_internet(missing)
            print(f"[INSTALL] online attempt -> {'OK' if ok else 'FAIL'} ({info[:120]})")
            network_install = ok
            install_mode = "online"

        py_rows, missing = python_status()

    system_missing = [name for name, status in system.items() if not status["ok"]]
    python_missing = [row["name"] for row in py_rows if not row["ok"]]

    if python_missing:
        status = "PYTHON_RUNTIME_INCOMPLETE"
    elif system_missing:
        status = "DEGRADED" if args.allow_degraded else "SYSTEM_RUNTIME_MISSING"
    else:
        status = "READY"

    after = dir_size(PY_TARGET)
    launchers = install_launchers() if status in ("READY", "DEGRADED") else []
    if status in ("READY", "DEGRADED") and not args.check_only:
        write_ready_cache(arch, py_rows)
    report = {
        "status": status,
        "elapsed_seconds": round(time.monotonic() - start, 3),
        "detected_arch": arch,
        "install_mode": install_mode,
        "network_install": network_install,
        "ready_cache_hit": cache_hit,
        "system": system,
        "python": py_rows,
        "system_missing": system_missing,
        "python_missing": python_missing,
        "python_runtime_mib": mib(after),
        "python_runtime_delta_mib": mib(max(0, after - before)),
        "runtime_path": str(PY_TARGET),
        "launcher_dir": str(BIN_DIR),
        "launchers": [str(p) for p in launchers],
        "wheels_exist": {
            "any": (wheels_dir / "any").is_dir(),
            "amd64": (wheels_dir / "amd64").is_dir(),
            "arm64": (wheels_dir / "arm64").is_dir(),
        },
    }
    write_report(report)
    print(f"[DONE] arch={arch} mode={install_mode} status={status}"
          + (" cache=hit" if cache_hit else "") + f"; report={REPORT_DIR / 'init.md'}")

    if launchers:
        print(f"[QUICKSTART] launchers ready: {', '.join(str(p) for p in launchers)}")
        print(f'[QUICKSTART] export PATH="{BIN_DIR}:$PATH"')
        print("[QUICKSTART] office-python --version")
        print(f"[QUICKSTART] office-run {SKILL_ROOT / 'scripts' / 'common' / 'smoke.py'}")

    if status == "READY":
        return 0
    if status == "DEGRADED" and args.allow_degraded:
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())