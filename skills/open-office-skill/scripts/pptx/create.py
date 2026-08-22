#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.enum.text import PP_ALIGN
p=argparse.ArgumentParser();p.add_argument("spec");p.add_argument("output");a=p.parse_args();spec=json.loads(Path(a.spec).read_text(encoding="utf-8"));prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
for s in spec.get("slides",[]):
    slide=prs.slides.add_slide(prs.slide_layouts[6]); title=s.get("title","")
    box=slide.shapes.add_textbox(Inches(.7),Inches(.45),Inches(12),Inches(.7));tf=box.text_frame;tf.text=title;tf.paragraphs[0].font.size=Pt(28);tf.paragraphs[0].font.bold=True
    body=s.get("bullets",[])
    if body:
        b=slide.shapes.add_textbox(Inches(.9),Inches(1.5),Inches(11.6),Inches(5.2));bt=b.text_frame;bt.clear()
        for i,text in enumerate(body):
            para=bt.paragraphs[0] if i==0 else bt.add_paragraph();para.text=str(text);para.font.size=Pt(18);para.space_after=Pt(8)
prs.save(a.output);print(Path(a.output).resolve())
