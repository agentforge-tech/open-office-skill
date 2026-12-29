#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse,csv,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON
from openpyxl import Workbook
def main():
    p=argparse.ArgumentParser(description="Create XLSX from CSV or JSON rows.");p.add_argument("input");p.add_argument("output");p.add_argument("--sheet",default="Sheet1");a=p.parse_args();inp=Path(a.input);wb=Workbook();ws=wb.active;ws.title=a.sheet
    if inp.suffix.lower()==".csv":
        rows=list(csv.reader(inp.open(encoding="utf-8-sig",newline="")))
    else:
        data=json.loads(inp.read_text(encoding="utf-8"));rows=data["rows"] if isinstance(data,dict) and "rows" in data else data
    for row in rows: ws.append(list(row))
    wb.save(a.output);print(Path(a.output).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
