#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse,io,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON
from pypdf import PdfReader,PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
p=argparse.ArgumentParser(description="Add page numbers and/or a text watermark to a PDF.");p.add_argument("input");p.add_argument("output");p.add_argument("--watermark");p.add_argument("--page-numbers",action="store_true");a=p.parse_args();pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"));r=PdfReader(a.input);w=PdfWriter()
for i,page in enumerate(r.pages,1):
    width=float(page.mediabox.width);height=float(page.mediabox.height);buf=io.BytesIO();c=canvas.Canvas(buf,pagesize=(width,height));c.setFont("STSong-Light",9)
    if a.page_numbers:c.drawCentredString(width/2,18,str(i))
    if a.watermark:
        c.saveState();c.setFillAlpha(.15);c.translate(width/2,height/2);c.rotate(35);c.setFont("STSong-Light",32);c.drawCentredString(0,0,a.watermark);c.restoreState()
    c.save();buf.seek(0);overlay=PdfReader(buf).pages[0];page.merge_page(overlay);w.add_page(page)
w.write(a.output);w.close();print(Path(a.output).resolve())
