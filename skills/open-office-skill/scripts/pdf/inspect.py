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
from pypdf import PdfReader
p=argparse.ArgumentParser();p.add_argument("input");p.add_argument("--text-limit",type=int,default=2000);a=p.parse_args();r=PdfReader(a.input);out=[]
for i,page in enumerate(r.pages,1):
    text=(page.extract_text() or "")[:a.text_limit]
    box=page.mediabox
    out.append({"page":i,"width":float(box.width),"height":float(box.height),"rotation":page.rotation,"text":text})
print(json.dumps({"pages":len(r.pages),"encrypted":r.is_encrypted,"detail":out},ensure_ascii=False,indent=2))

import argparse,json,sys
from pathlib import Path
