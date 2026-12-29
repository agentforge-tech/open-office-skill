#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON
from common.docx_utils import set_fonts
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

def main():
    p=argparse.ArgumentParser(description="Create a DOCX from a JSON specification.")
    p.add_argument("spec", help="JSON file")
    p.add_argument("output")
    a=p.parse_args(); spec=json.loads(Path(a.spec).read_text(encoding="utf-8"))
    doc=Document(); sec=doc.sections[0]
    sec.top_margin=Cm(spec.get("margin_cm",2.2)); sec.bottom_margin=Cm(spec.get("margin_cm",2.2)); sec.left_margin=Cm(spec.get("margin_cm",2.4)); sec.right_margin=Cm(spec.get("margin_cm",2.4))
    styles=doc.styles
    set_fonts(styles["Normal"], ascii_font=spec.get("latin_font", spec.get("body_font","Noto Sans CJK SC")), hansi_font=spec.get("latin_font", spec.get("body_font","Noto Sans CJK SC")), east_asia_font=spec.get("east_asia_font", spec.get("body_font","Noto Sans CJK SC")), size_pt=spec.get("body_size",10.5))
    for item in spec.get("content",[]):
        typ=item.get("type","paragraph")
        if typ=="heading":
            para=doc.add_heading(item.get("text",""), level=max(1,min(9,int(item.get("level",1)))))
        elif typ=="paragraph":
            para=doc.add_paragraph(item.get("text",""))
        elif typ=="bullet":
            para=doc.add_paragraph(item.get("text",""), style="List Bullet")
        elif typ=="table":
            header=item.get("header") or []
            rows=([header] if header else [])+list(item.get("rows",[]))
            cols=max((len(r) for r in rows), default=1)
            table=doc.add_table(rows=len(rows), cols=cols); table.style=item.get("style","Table Grid")
            # 逐行取 row.cells：Table.cell(r,c) 每次都会重建整张表的单元格列表，大表会退化为 O(n^2)
            for row_obj,row in zip(table.rows, rows):
                for cell,val in zip(row_obj.cells, row): cell.text=str(val)
            continue
        elif typ=="page_break":
            doc.add_page_break(); continue
        else:
            raise ValueError(f"Unsupported content type: {typ}")
        align=item.get("align")
        if align: para.alignment={"left":WD_ALIGN_PARAGRAPH.LEFT,"center":WD_ALIGN_PARAGRAPH.CENTER,"right":WD_ALIGN_PARAGRAPH.RIGHT,"justify":WD_ALIGN_PARAGRAPH.JUSTIFY}[align]
    Path(a.output).parent.mkdir(parents=True,exist_ok=True); doc.save(a.output); print(Path(a.output).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
