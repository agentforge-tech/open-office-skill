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
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas
p=argparse.ArgumentParser();p.add_argument("spec");p.add_argument("output");a=p.parse_args();spec=json.loads(Path(a.spec).read_text(encoding="utf-8"));pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"));c=canvas.Canvas(a.output,pagesize=A4);w,h=A4
for page in spec.get("pages",[]):
    y=h-60;c.setFont("STSong-Light",16);c.drawString(50,y,page.get("title",""));y-=35;c.setFont("STSong-Light",10.5)
    for line in page.get("lines",[]):
        c.drawString(50,y,str(line));y-=18
        if y<60:c.showPage();y=h-60;c.setFont("STSong-Light",10.5)
    c.showPage()
c.save();print(Path(a.output).resolve())
