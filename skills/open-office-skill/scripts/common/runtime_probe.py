#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Runtime/capability probe for open-office-skill.

Discovers Python runtime and system Office tools without hard-coded user paths. Missing
system tools are reported as capability degradation; the probe does not install OS packages.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

_skill_root = Path(__file__).resolve().parents[2]

CANDIDATE_ROOTS = [
    Path.home() / ".sandbox-agent" / "runtime" / "open-office-skill" / "python",
    Path("/opt/open-office-skill/runtime/python"),
    Path("/usr/local/lib/open-office-skill/python"),
]
SYSTEM_TOOLS = ("soffice", "pandoc", "pdftoppm", "pdfinfo", "pdftotext", "qpdf", "tesseract")


def build_report() -> dict:
    current_runtime = next((p for p in sys.path if Path(p).name == "python" and (Path(p) / "docx").is_dir()), None)
    report = {
        "skill_root": str(_skill_root),
        "python_executable": sys.executable,
        "current_runtime_in_syspath": current_runtime,
        "detected_runtime": None,
        "launcher_dir": str(Path.home() / ".local" / "bin"),
        "launchers": {"office-python": shutil.which("office-python"), "office-run": shutil.which("office-run")},
        "recommended_pythonpath": None,
        "importable": {},
        "system_tools": {name: shutil.which(name) for name in SYSTEM_TOOLS},
        "capabilities": {},
        "degraded": [],
    }
    if current_runtime:
        report["detected_runtime"] = current_runtime
    else:
        for root in CANDIDATE_ROOTS:
            if root.is_dir():
                report["detected_runtime"] = str(root); break
    rt = report["detected_runtime"]
    if rt:
        report["recommended_pythonpath"] = rt
        if rt not in sys.path: sys.path.insert(0, rt)
    for mod in ("docx", "pptx", "openpyxl", "pypdf"):
        try:
            __import__(mod); report["importable"][mod] = True
        except Exception:
            report["importable"][mod] = False

    tools = report["system_tools"]
    report["capabilities"] = {
        "office_to_pdf": bool(tools["soffice"]),
        "semantic_conversion": bool(tools["pandoc"]),
        "pdf_render": bool(tools["pdftoppm"]),
        "pdf_metadata": bool(tools["pdfinfo"]),
        "pdf_bbox_text": bool(tools["pdftotext"]),
        "pdf_repair": bool(tools["qpdf"]),
        "ocr": bool(tools["tesseract"]),
        "python_docx": bool(report["importable"].get("docx")),
        "python_pptx": bool(report["importable"].get("pptx")),
        "python_xlsx": bool(report["importable"].get("openpyxl")),
        "python_pdf": bool(report["importable"].get("pypdf")),
    }
    report["degraded"] = [name for name, available in report["capabilities"].items() if not available]
    return report


def main() -> int:
    p = argparse.ArgumentParser(description="Probe open-office-skill Python runtime and system-tool capabilities without installing OS packages.")
    p.add_argument("--json-only", action="store_true", help="print only the JSON report")
    args = p.parse_args()
    report = build_report()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.json_only:
        return 0
    print()
    if report["detected_runtime"]:
        print("# 推荐用法（无需硬编码路径）")
        print(f'export PATH="{report["launcher_dir"]}:$PATH"')
        print("office-python your_script.py")
    else:
        print("# 未发现 Skill runtime：请先运行 auto/init.py；系统工具缺失会在 capabilities/degraded 中单独体现。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
