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
from pypdf import PdfReader,PdfWriter
p=argparse.ArgumentParser();p.add_argument("input");p.add_argument("outdir");a=p.parse_args();r=PdfReader(a.input);out=Path(a.outdir);out.mkdir(parents=True,exist_ok=True)
for i,page in enumerate(r.pages,1):
    w=PdfWriter();w.add_page(page);dest=out/f"page-{i}.pdf";w.write(dest);w.close();print(dest.resolve())
