#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Runtime/capability probe for open-office-skill.

Discovers Python runtime and system Office tools without hard-coded user paths. Missing
system tools are reported as capability degradation; the probe does not install OS packages.

跨平台要点：
- Python runtime 按解释器 ABI 隔离，优先使用当前解释器专属目录；
- 系统工具通过 ``find_tool`` 探测，可命中 macOS 的 .app 内部路径与 Windows 的
  ``Program Files`` 安装位置；
- 输出统一 UTF-8，避免 Windows 控制台编码报错。
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

_common = Path(__file__).resolve().parent
if str(_common) not in sys.path:
    sys.path.insert(0, str(_common))

from platform_support import (  # noqa: E402
    configure_stdio,
    find_tool,
    interpreter_tag,
    missing_tool_hint,
    os_family,
    path_sep,
    runtime_abi_compatible,
    runtime_base,
    runtime_target,
)

_skill_root = Path(__file__).resolve().parents[2]

SYSTEM_TOOLS = ("soffice", "pandoc", "pdftoppm", "pdfinfo", "pdftotext", "qpdf", "tesseract")
#: Python 依赖模块 → 能力名
PY_CAPABILITIES = {
    "docx": "python_docx",
    "pptx": "python_pptx",
    "openpyxl": "python_xlsx",
    "pypdf": "python_pdf",
}


def candidate_roots() -> list[Path]:
    """runtime 候选目录：当前解释器隔离目录优先，其后是旧共享目录与系统级位置。"""
    roots = [runtime_target()]
    legacy = runtime_base() / "python"
    if legacy.is_dir() and runtime_abi_compatible(legacy):
        roots.append(legacy)
    roots += [
        Path("/opt/open-office-skill/runtime/python"),
        Path("/usr/local/lib/open-office-skill/python"),
    ]
    return roots


def build_report() -> dict:
    current_runtime = next(
        (p for p in sys.path
         if (Path(p) / "docx").is_dir() or (Path(p).parent.name == "python")),
        None,
    )
    bin_dir = Path.home() / (".local/bin" if os_family() != "windows" else "AppData/Local/open-office-skill/bin")
    launcher_names = ("office-python", "office-run")
    launchers = {}
    for name in launcher_names:
        found = shutil.which(name)
        if not found:
            for suffix in ("", ".cmd", ".sh", ".exe"):
                p = bin_dir / f"{name}{suffix}"
                if p.is_file():
                    found = str(p)
                    break
        launchers[name] = found

    report = {
        "skill_root": str(_skill_root),
        "platform": os_family(),
        "interpreter": interpreter_tag(),
        "python_executable": sys.executable,
        "current_runtime_in_syspath": current_runtime,
        "detected_runtime": None,
        "launcher_dir": str(bin_dir),
        "launchers": launchers,
        "recommended_pythonpath": None,
        "importable": {},
        "system_tools": {},
        "tool_hints": {},
        "capabilities": {},
        "degraded": [],
    }

    if current_runtime:
        report["detected_runtime"] = current_runtime
    else:
        for root in candidate_roots():
            if root.is_dir():
                report["detected_runtime"] = str(root)
                break

    rt = report["detected_runtime"]
    if rt:
        report["recommended_pythonpath"] = rt
        if rt not in sys.path:
            sys.path.insert(0, rt)

    for mod in PY_CAPABILITIES:
        try:
            __import__(mod)
            report["importable"][mod] = True
        except Exception:
            report["importable"][mod] = False

    for name in SYSTEM_TOOLS:
        path = find_tool(name)
        report["system_tools"][name] = path
        if not path:
            report["tool_hints"][name] = missing_tool_hint(name)

    tools = report["system_tools"]
    report["capabilities"] = {
        "office_to_pdf": bool(tools.get("soffice")),
        "semantic_conversion": bool(tools.get("pandoc")),
        "pdf_render": bool(tools.get("pdftoppm")),
        "pdf_metadata": bool(tools.get("pdfinfo")),
        "pdf_bbox_text": bool(tools.get("pdftotext")),
        "pdf_repair": bool(tools.get("qpdf")),
        "ocr": bool(tools.get("tesseract")),
        **{cap: bool(report["importable"].get(mod)) for mod, cap in PY_CAPABILITIES.items()},
    }
    report["degraded"] = [name for name, available in report["capabilities"].items() if not available]
    # 四件套核心能力汇总：Python 侧全部可导入即视为 CORE_READY
    core_ok = all(report["importable"].get(m) for m in PY_CAPABILITIES)
    report["core_ready"] = core_ok
    report["status"] = "READY" if not report["degraded"] else ("CORE_READY" if core_ok else "PYTHON_RUNTIME_INCOMPLETE")
    return report


def main() -> int:
    configure_stdio()
    p = argparse.ArgumentParser(
        description="Probe open-office-skill Python runtime and system-tool capabilities without installing OS packages.")
    p.add_argument("--json-only", action="store_true", help="print only the JSON report")
    args = p.parse_args()
    report = build_report()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.json_only:
        return 0

    print()
    sep = ";" if os_family() == "windows" else ":"
    if report["detected_runtime"]:
        print("# 推荐用法（无需硬编码路径）")
        if os_family() == "windows":
            print(f'set "PATH={report["launcher_dir"]};%PATH%"')
        else:
            print(f'export PATH="{report["launcher_dir"]}:$PATH"')
        print("office-python your_script.py")
    else:
        print("# 未发现 Skill runtime：请先运行 auto/init.py；系统工具缺失会在 capabilities/degraded 中单独体现。")

    if report["degraded"]:
        print()
        print("# 降级能力与安装建议")
        for cap in report["degraded"]:
            tool = next((t for t, c in (
                ("soffice", "office_to_pdf"), ("pandoc", "semantic_conversion"),
                ("pdftoppm", "pdf_render"), ("pdfinfo", "pdf_metadata"),
                ("pdftotext", "pdf_bbox_text"), ("qpdf", "pdf_repair"),
                ("tesseract", "ocr"),
            ) if c == cap), None)
            hint = report["tool_hints"].get(tool, "") if tool else ""
            print(f"- {cap}" + (f": {hint}" if hint else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
