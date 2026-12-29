#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ags-open-office-skill 一键冒烟验证脚本。

用途：init.py 完成后（或任何时刻）验证 DOCX / PPTX / XLSX / PDF 四种格式的
核心读写链路是否可用。环境就绪后直接运行：

    office-run <此脚本路径>        # 便捷启动器
    或
    PYTHONPATH=<runtime> python3 <此脚本路径>

输出 JSON 格式结果：每项 ok 表示该格式可正常创建 + 读回；exit code 0 表示全部通过。
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

# 将脚本自身目录与 cwd 移出 sys.path，避免遮蔽标准库模块（如 inspect）
_self_dir = str(Path(__file__).resolve().parent)
sys.path = [p for p in sys.path if p not in ("", _self_dir)]
# 若通过 office-python 启动，runtime 已注入；这里按解释器 ABI 兜底注入
_skill_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_skill_root / "scripts" / "common"))
from platform_support import runtime_abi_compatible, runtime_base, runtime_target  # noqa: E402

# 旧共享目录可能含其它 ABI 的 C 扩展，仅在兼容时才注入
for _cand in (runtime_target(), runtime_base() / "python"):
    if not _cand.is_dir() or str(_cand) in sys.path:
        continue
    if _cand.name == "python" and not runtime_abi_compatible(_cand):
        continue
    sys.path.insert(0, str(_cand))


def _tmpdir() -> Path:
    return Path(tempfile.mkdtemp(prefix="office-smoke-"))


def smoke_docx(outdir: Path) -> dict:
    from docx import Document
    p = outdir / "smoke.docx"
    doc = Document()
    doc.add_heading("Smoke", level=1)
    doc.add_paragraph("hello 中文")
    doc.save(p)
    back = Document(p)
    texts = [x.text for x in back.paragraphs]
    return {"file": str(p), "ok": "hello 中文" in texts, "detail": texts}


def smoke_pptx(outdir: Path) -> dict:
    from pptx import Presentation
    from pptx.util import Inches
    p = outdir / "smoke.pptx"
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "Smoke 标题"
    prs.save(p)
    back = Presentation(p)
    return {"file": str(p), "ok": len(back.slides) == 1, "detail": f"slides={len(back.slides)}"}


def smoke_xlsx(outdir: Path) -> dict:
    from openpyxl import Workbook, load_workbook
    p = outdir / "smoke.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "smoke"
    ws["A1"] = "值"; ws["A2"] = 42
    wb.save(p)
    back = load_workbook(p, data_only=True)
    return {"file": str(p), "ok": back["smoke"]["A2"].value == 42, "detail": back.sheetnames}


def smoke_pdf(outdir: Path) -> dict:
    from pypdf import PdfReader, PdfWriter
    p = outdir / "smoke.pdf"
    w = PdfWriter()
    w.add_blank_page(width=200, height=200)
    with open(p, "wb") as f:
        w.write(f)
    back = PdfReader(str(p))
    return {"file": str(p), "ok": len(back.pages) == 1, "detail": f"pages={len(back.pages)}"}


def main() -> int:
    outdir = _tmpdir()
    checks = {
        "docx": smoke_docx(outdir),
        "pptx": smoke_pptx(outdir),
        "xlsx": smoke_xlsx(outdir),
        "pdf": smoke_pdf(outdir),
    }
    all_ok = all(c["ok"] for c in checks.values())
    print(json.dumps({"python": sys.executable, "all_ok": all_ok, "checks": checks},
                     ensure_ascii=False, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
