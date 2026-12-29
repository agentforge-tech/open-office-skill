#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON
from docx import Document
def main():
    p=argparse.ArgumentParser(); p.add_argument("input"); p.add_argument("output"); p.add_argument("old"); p.add_argument("new"); a=p.parse_args(); doc=Document(a.input)
    def replace_para(para):
        if a.old not in para.text: return 0
        full=para.text.replace(a.old,a.new)
        for r in para.runs: r.text=""
        (para.runs[0] if para.runs else para.add_run()).text=full
        return 1
    count=sum(replace_para(p) for p in doc.paragraphs)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells: count += sum(replace_para(p) for p in cell.paragraphs)
    doc.save(a.output); print(f"replacements={count}\n{Path(a.output).resolve()}")


if __name__ == "__main__":
    raise SystemExit(main())
