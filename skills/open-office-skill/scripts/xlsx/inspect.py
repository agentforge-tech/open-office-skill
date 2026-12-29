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
from openpyxl import load_workbook
def main():
    p=argparse.ArgumentParser();p.add_argument("input");p.add_argument("--max-rows",type=int,default=20);a=p.parse_args();wb=load_workbook(a.input,data_only=False);out=[]
    for ws in wb.worksheets:
        preview=[]
        for row in ws.iter_rows(min_row=1,max_row=min(ws.max_row,a.max_rows),values_only=False):
            preview.append([c.value for c in row[:min(ws.max_column,20)]])
        out.append({"sheet":ws.title,"rows":ws.max_row,"cols":ws.max_column,"freeze":str(ws.freeze_panes) if ws.freeze_panes else None,"auto_filter":ws.auto_filter.ref,"preview":preview})
    print(json.dumps({"sheets":out},ensure_ascii=False,indent=2,default=str))

    import argparse,json,sys
    from pathlib import Path


if __name__ == "__main__":
    raise SystemExit(main())
