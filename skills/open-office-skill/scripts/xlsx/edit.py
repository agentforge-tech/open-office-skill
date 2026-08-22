#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
_self_dir=str(_P(__file__).resolve().parent)
_sys.path=[p for p in _sys.path if p not in ("",_self_dir)]

import argparse,json,sys
from copy import copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON  # noqa: F401

from openpyxl import load_workbook
from openpyxl.chart import BarChart,LineChart,PieChart,Reference
from openpyxl.styles import Alignment,Border,Font,PatternFill,Side
from openpyxl.utils import column_index_from_string

def _action(op): return op.get("op") or op.get("action") or (_ for _ in ()).throw(ValueError("operation requires 'op'"))
def _ws(wb,op):
    name=op.get("sheet") or wb.active.title
    if name not in wb.sheetnames: raise ValueError(f"sheet not found: {name}")
    return wb[name]
def _cells(ws,ref):
    if ":" in ref:
        for row in ws[ref]:
            for c in row: yield c
    else: yield ws[ref]
def _style(cell,op):
    f=op.get("font")
    if f: cell.font=Font(name=f.get("name"),size=f.get("size"),bold=f.get("bold"),italic=f.get("italic"),underline=f.get("underline"),color=str(f.get("color")).replace("#","") if f.get("color") else None)
    fill=op.get("fill")
    if fill:
        color=fill.get("color") if isinstance(fill,dict) else fill; cell.fill=PatternFill("solid",fgColor=str(color).replace("#",""))
    a=op.get("alignment")
    if a: cell.alignment=Alignment(horizontal=a.get("horizontal"),vertical=a.get("vertical"),wrap_text=a.get("wrap_text"),text_rotation=a.get("text_rotation",0),shrink_to_fit=a.get("shrink_to_fit"),indent=a.get("indent",0))
    b=op.get("border")
    if b:
        style=b.get("style","thin") if isinstance(b,dict) else "thin"; color=b.get("color","D9D9D9") if isinstance(b,dict) else "D9D9D9"; side=Side(style=style,color=str(color).replace("#","")); cell.border=Border(left=side,right=side,top=side,bottom=side)
    if "number_format" in op: cell.number_format=op["number_format"]

def apply_operation(wb,op):
    a=_action(op)
    if a=="add_sheet": wb.create_sheet(op["title"],int(op["index"]) if "index" in op else None); return
    if a=="delete_sheet": del wb[op["sheet"]]; return
    if a=="rename_sheet": wb[op["sheet"]].title=op["title"]; return
    if a=="copy_sheet":
        c=wb.copy_worksheet(wb[op["sheet"]]); c.title=op.get("title",c.title); return
    ws=_ws(wb,op)
    if a=="set_cell": ws[op["cell"]]=op.get("value")
    elif a=="set_formula":
        formula=str(op["formula"]); ws[op["cell"]]=formula if formula.startswith("=") else "="+formula
    elif a in ("write_range","set_range"):
        start=ws[op["start"]];
        for ro,row in enumerate(op.get("values",[])):
            for co,val in enumerate(row): ws.cell(start.row+ro,start.column+co).value=val
    elif a=="insert_rows": ws.insert_rows(int(op["idx"]),int(op.get("amount",1)))
    elif a=="delete_rows": ws.delete_rows(int(op["idx"]),int(op.get("amount",1)))
    elif a=="insert_cols":
        idx=column_index_from_string(op["idx"]) if isinstance(op["idx"],str) else int(op["idx"]); ws.insert_cols(idx,int(op.get("amount",1)))
    elif a=="delete_cols":
        idx=column_index_from_string(op["idx"]) if isinstance(op["idx"],str) else int(op["idx"]); ws.delete_cols(idx,int(op.get("amount",1)))
    elif a=="merge_cells": ws.merge_cells(op["range"])
    elif a=="unmerge_cells": ws.unmerge_cells(op["range"])
    elif a in ("set_style","style_cells"):
        for c in _cells(ws,op["range"]): _style(c,op)
    elif a=="copy_style":
        src=ws[op["source"]]
        for c in _cells(ws,op["target"]):
            c.font=copy(src.font); c.fill=copy(src.fill); c.border=copy(src.border); c.alignment=copy(src.alignment); c.number_format=src.number_format; c.protection=copy(src.protection)
    elif a=="set_column_width": ws.column_dimensions[str(op["column"])].width=float(op["width"])
    elif a=="set_row_height": ws.row_dimensions[int(op["row"])].height=float(op["height"])
    elif a=="freeze_panes": ws.freeze_panes=op.get("cell")
    elif a=="auto_filter": ws.auto_filter.ref=op.get("range") or ws.dimensions
    elif a in ("hide_gridlines","set_gridlines"): ws.sheet_view.showGridLines=(not bool(op.get("hidden",True))) if a=="hide_gridlines" else bool(op.get("show",True))
    elif a=="set_print_area": ws.print_area=op["range"]
    elif a=="add_chart":
        ctype=op.get("chart_type","bar"); chart={"bar":BarChart,"line":LineChart,"pie":PieChart}[ctype]()
        data=Reference(ws,min_col=int(op["data_min_col"]),min_row=int(op["data_min_row"]),max_col=int(op.get("data_max_col",op["data_min_col"])),max_row=int(op["data_max_row"]))
        chart.add_data(data,titles_from_data=bool(op.get("titles_from_data",True)))
        if "category_col" in op:
            cats=Reference(ws,min_col=int(op["category_col"]),min_row=int(op.get("category_min_row",int(op["data_min_row"])+1)),max_row=int(op["data_max_row"])); chart.set_categories(cats)
        chart.title=op.get("title"); chart.width=float(op.get("width",12)); chart.height=float(op.get("height",7)); ws.add_chart(chart,op.get("anchor","H2"))
    else: raise ValueError(f"unsupported XLSX operation: {a}")

def main():
    p=argparse.ArgumentParser(description="Apply precise, ordered XLSX operations from JSON without rebuilding the workbook.")
    p.add_argument("input"); p.add_argument("operations",help="JSON array or {operations:[...]}"); p.add_argument("output"); a=p.parse_args()
    spec=json.loads(Path(a.operations).read_text(encoding="utf-8")); ops=spec.get("operations",[]) if isinstance(spec,dict) else spec
    if not isinstance(ops,list): raise ValueError("operations must be a JSON array")
    wb=load_workbook(a.input,data_only=False)
    for i,op in enumerate(ops,1):
        try: apply_operation(wb,op)
        except Exception as exc: raise RuntimeError(f"operation #{i} failed: {op}") from exc
    Path(a.output).parent.mkdir(parents=True,exist_ok=True); wb.save(a.output)
    print(json.dumps({"output":str(Path(a.output).resolve()),"operations":len(ops)},ensure_ascii=False))
if __name__=="__main__": main()
