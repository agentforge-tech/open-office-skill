#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse, subprocess, sys, tempfile
from pathlib import Path

p=argparse.ArgumentParser(description="Render an Office/PDF artifact to PNG pages for visual review.")
p.add_argument("input");p.add_argument("outdir");p.add_argument("--dpi",type=int,default=144);a=p.parse_args()
root=Path(__file__).resolve().parents[2];src=Path(a.input).resolve();out=Path(a.outdir).resolve();out.mkdir(parents=True,exist_ok=True)
if src.suffix.lower()==".pdf": pdf=src
else:
    tmp=Path(tempfile.mkdtemp(prefix="agenthub-office-render-"))
    subprocess.run([sys.executable,str(root/"scripts/convert/office_convert.py"),str(src),"--to","pdf","--outdir",str(tmp)],check=True)
    candidates=list(tmp.glob("*.pdf"))
    if not candidates: raise SystemExit("LibreOffice did not produce a PDF")
    pdf=candidates[0]
subprocess.run([sys.executable,str(root/"scripts/convert/render_pdf.py"),str(pdf),"--outdir",str(out),"--dpi",str(a.dpi)],check=True)
