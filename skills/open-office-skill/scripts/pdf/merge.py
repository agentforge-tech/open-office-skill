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
from pypdf import PdfWriter
p=argparse.ArgumentParser();p.add_argument("output");p.add_argument("inputs",nargs="+");a=p.parse_args();w=PdfWriter()
for f in a.inputs:w.append(f)
w.write(a.output);w.close();print(Path(a.output).resolve())
