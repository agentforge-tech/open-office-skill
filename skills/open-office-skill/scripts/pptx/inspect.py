#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
import argparse, json
# 移除脚本自身目录，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p != _self_dir]
_sys.path.insert(0, str(_P(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON
from pptx import Presentation
p=argparse.ArgumentParser();p.add_argument("input");a=p.parse_args();prs=Presentation(a.input);slides=[]
for si,slide in enumerate(prs.slides,1):
    shapes=[]
    for sh in slide.shapes:
        shapes.append({"name":sh.name,"type":str(sh.shape_type),"left":sh.left,"top":sh.top,"width":sh.width,"height":sh.height,"text":getattr(sh,"text","")[:1000]})
    slides.append({"slide":si,"shapes":shapes})
print(json.dumps({"width":prs.slide_width,"height":prs.slide_height,"slides":slides},ensure_ascii=False,indent=2))

import argparse,json,sys
from pathlib import Path
