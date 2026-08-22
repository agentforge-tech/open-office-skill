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
from docx import Document
p=argparse.ArgumentParser(); p.add_argument("input"); a=p.parse_args(); doc=Document(a.input)
result={"paragraphs":[],"tables":[],"sections":len(doc.sections)}
for i,para in enumerate(doc.paragraphs):
    if para.text.strip(): result["paragraphs"].append({"index":i,"style":para.style.name if para.style else None,"text":para.text})
for ti,t in enumerate(doc.tables): result["tables"].append({"index":ti,"rows":len(t.rows),"cols":len(t.columns),"preview":[[c.text for c in r.cells] for r in t.rows[:5]]})
print(json.dumps(result,ensure_ascii=False,indent=2))

import argparse, json, sys
from pathlib import Path
