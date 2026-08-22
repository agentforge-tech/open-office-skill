#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
p=argparse.ArgumentParser(description="Normalize DOCX typography, spacing, margins, and table readability.")
p.add_argument("input"); p.add_argument("output"); p.add_argument("--body-font",default="Noto Sans CJK SC"); p.add_argument("--heading-font",default="Noto Sans CJK SC"); p.add_argument("--body-size",type=float,default=10.5); p.add_argument("--margin-cm",type=float,default=2.2); a=p.parse_args()
doc=Document(a.input)
for sec in doc.sections:
    sec.top_margin=Cm(a.margin_cm); sec.bottom_margin=Cm(a.margin_cm); sec.left_margin=Cm(a.margin_cm); sec.right_margin=Cm(a.margin_cm)
normal=doc.styles["Normal"]; normal.font.name=a.body_font; normal.font.size=Pt(a.body_size); normal._element.rPr.rFonts.set(qn("w:eastAsia"),a.body_font)
for idx,size in [(1,18),(2,15),(3,13),(4,11.5)]:
    name=f"Heading {idx}"
    if name in doc.styles:
        s=doc.styles[name]; s.font.name=a.heading_font; s.font.size=Pt(size); s.font.bold=True; s._element.rPr.rFonts.set(qn("w:eastAsia"),a.heading_font)
for para in doc.paragraphs:
    pf=para.paragraph_format; pf.space_after=Pt(6); pf.line_spacing=1.25
    if para.style and para.style.name.startswith("Heading"):
        pf.space_before=Pt(10); pf.space_after=Pt(5); pf.keep_with_next=True
    elif para.text.strip():
        para.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
for table in doc.tables:
    table.style="Table Grid"
    for ri,row in enumerate(table.rows):
        for cell in row.cells:
            for para in cell.paragraphs:
                para.paragraph_format.space_after=Pt(2); para.paragraph_format.line_spacing=1.05
                for run in para.runs: run.font.name=a.body_font; run.font.size=Pt(9.5); run._element.rPr.rFonts.set(qn("w:eastAsia"),a.body_font)
                if ri==0:
                    for run in para.runs: run.font.bold=True
Path(a.output).parent.mkdir(parents=True,exist_ok=True); doc.save(a.output); print(Path(a.output).resolve())
