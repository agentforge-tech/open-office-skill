#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON
from pptx import Presentation
from pptx.util import Pt
p=argparse.ArgumentParser(description="Normalize PPTX typography while preserving shape geometry.");p.add_argument("input");p.add_argument("output");p.add_argument("--font",default="Noto Sans CJK SC");p.add_argument("--title-size",type=float,default=28);p.add_argument("--body-size",type=float,default=18);a=p.parse_args();prs=Presentation(a.input)
for slide in prs.slides:
    for sh in slide.shapes:
        if not getattr(sh,"has_text_frame",False): continue
        is_title = sh == slide.shapes.title if slide.shapes.title is not None else False
        for para in sh.text_frame.paragraphs:
            for run in para.runs:
                run.font.name=a.font; run.font.size=Pt(a.title_size if is_title else a.body_size)
                if is_title: run.font.bold=True
prs.save(a.output);print(Path(a.output).resolve())
