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
from openpyxl import load_workbook
from openpyxl.styles import Alignment,Font,PatternFill,Border,Side
from openpyxl.utils import get_column_letter
def main():
    p=argparse.ArgumentParser(description="Apply professional report formatting to an XLSX workbook.");p.add_argument("input");p.add_argument("output");p.add_argument("--header-row",type=int,default=1);p.add_argument("--freeze",default="A2");a=p.parse_args();wb=load_workbook(a.input)
    thin=Side(style="thin",color="D9D9D9")
    for ws in wb.worksheets:
        if ws.max_row<1: continue
        ws.freeze_panes=a.freeze
        ws.auto_filter.ref=ws.dimensions
        for cell in ws[a.header_row]:
            cell.font=Font(bold=True);cell.fill=PatternFill("solid",fgColor="EDEDED");cell.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True);cell.border=Border(bottom=thin)
        for row in ws.iter_rows(min_row=a.header_row+1):
            for cell in row:
                cell.alignment=Alignment(vertical="top",wrap_text=True)
        for ci in range(1,ws.max_column+1):
            maxlen=0
            for row in range(1,min(ws.max_row,500)+1):
                v=ws.cell(row,ci).value
                if v is not None:maxlen=max(maxlen,len(str(v)))
            ws.column_dimensions[get_column_letter(ci)].width=min(max(10,maxlen+2),45)
        ws.sheet_view.showGridLines=False
    wb.save(a.output);print(Path(a.output).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
