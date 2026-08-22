#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON  # noqa: F401
from common.docx_utils import add_page_field, set_first_line_chars, set_fonts, set_section, set_table_layout

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.shared import Cm, Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph

ALIGN={"left":WD_ALIGN_PARAGRAPH.LEFT,"center":WD_ALIGN_PARAGRAPH.CENTER,"right":WD_ALIGN_PARAGRAPH.RIGHT,"justify":WD_ALIGN_PARAGRAPH.JUSTIFY}

def _action(op): return op.get("op") or op.get("action") or (_ for _ in ()).throw(ValueError("operation requires 'op'"))
def _idx(op, *names, default=None):
    for n in names:
        if n in op: return int(op[n])
    if default is not None: return int(default)
    raise ValueError(f"missing index; expected one of {names}")
def _paragraph(doc, op):
    i=_idx(op,"paragraph","index"); i=i if i>=0 else len(doc.paragraphs)+i
    return doc.paragraphs[i]
def _insert_after(paragraph,text="",style=None):
    new_p=OxmlElement("w:p"); paragraph._p.addnext(new_p); p=Paragraph(new_p,paragraph._parent)
    if style: p.style=style
    if text: p.add_run(text)
    return p
def _delete_paragraph(p):
    el=p._element; el.getparent().remove(el); p._p=p._element=None

def _set_run(run,spec):
    if "text" in spec: run.text=str(spec["text"])
    font=spec.get("font") or spec.get("name")
    ascii_font=spec.get("ascii_font",font)
    hansi_font=spec.get("hansi_font",font)
    east_asia_font=spec.get("east_asia_font",spec.get("eastAsia_font",font))
    if any((ascii_font,hansi_font,east_asia_font)):
        set_fonts(run, ascii_font=ascii_font, hansi_font=hansi_font, east_asia_font=east_asia_font)
    size=spec.get("size_pt",spec.get("size"))
    if size is not None: run.font.size=Pt(float(size))
    if "bold" in spec: run.font.bold=bool(spec["bold"])
    if "italic" in spec: run.font.italic=bool(spec["italic"])
    if "underline" in spec: run.font.underline=bool(spec["underline"])
    if "color" in spec: run.font.color.rgb=RGBColor.from_string(str(spec["color"]).replace("#",""))

def _format_paragraph(p,spec):
    align=spec.get("align",spec.get("alignment"))
    if align: p.alignment=ALIGN[align]
    pf=p.paragraph_format
    if "space_before_pt" in spec: pf.space_before=Pt(float(spec["space_before_pt"]))
    if "space_after_pt" in spec: pf.space_after=Pt(float(spec["space_after_pt"]))
    if "line_spacing" in spec: pf.line_spacing=float(spec["line_spacing"])
    if "first_line_indent_cm" in spec: pf.first_line_indent=Cm(float(spec["first_line_indent_cm"]))
    if "first_line_chars" in spec: set_first_line_chars(p,float(spec["first_line_chars"]),spec.get("first_line_twips"))
    if "keep_with_next" in spec: pf.keep_with_next=bool(spec["keep_with_next"])
    if "page_break_before" in spec: pf.page_break_before=bool(spec["page_break_before"])
    if spec.get("run"):
        if not p.runs: p.add_run("")
        for r in p.runs: _set_run(r,spec["run"])

def _header_footer_paragraph(section, kind: str, paragraph_index: int = 0):
    container = section.header if kind == "header" else section.footer
    while len(container.paragraphs) <= paragraph_index:
        container.add_paragraph("")
    return container.paragraphs[paragraph_index]

def apply_operation(doc,op):
    a=_action(op)
    if a=="replace_text":
        old,new=str(op["old"]),str(op.get("new",""))
        containers=list(doc.paragraphs)+[p for t in doc.tables for row in t.rows for cell in row.cells for p in cell.paragraphs]
        for p in containers:
            for r in p.runs:
                if old in r.text: r.text=r.text.replace(old,new)
    elif a=="set_paragraph_text":
        p=_paragraph(doc,op); p.clear(); p.add_run(str(op.get("text","")))
    elif a=="insert_paragraph_before": _paragraph(doc,op).insert_paragraph_before(str(op.get("text","")),style=op.get("style"))
    elif a=="insert_paragraph_after": _insert_after(_paragraph(doc,op),str(op.get("text","")),op.get("style"))
    elif a=="delete_paragraph": _delete_paragraph(_paragraph(doc,op))
    elif a in ("set_paragraph_format","format_paragraph"): _format_paragraph(_paragraph(doc,op),op)
    elif a=="set_run_format":
        p=_paragraph(doc,op); _set_run(p.runs[_idx(op,"run")],op)
    elif a=="set_fonts":
        target=op.get("target","paragraph")
        if target=="run":
            p=_paragraph(doc,op); targets=[p.runs[_idx(op,"run")]]
        elif target=="paragraph":
            p=_paragraph(doc,op); targets=list(p.runs) or [p.add_run("")]
        elif target=="style":
            targets=[doc.styles[str(op["style"])]]
        else:
            raise ValueError("set_fonts target must be run, paragraph, or style")
        for target_obj in targets:
            set_fonts(target_obj,
                      ascii_font=op.get("ascii_font",op.get("font")),
                      hansi_font=op.get("hansi_font",op.get("font")),
                      east_asia_font=op.get("east_asia_font",op.get("font")),
                      size_pt=op.get("size_pt"),bold=op.get("bold"),italic=op.get("italic"))
    elif a=="first_line_chars":
        set_first_line_chars(_paragraph(doc,op),float(op.get("chars",2.0)),op.get("fallback_twips"))
    elif a in ("append_heading","add_heading"): doc.add_heading(str(op.get("text","")),level=max(1,min(9,int(op.get("level",1)))))
    elif a in ("append_paragraph","add_paragraph"):
        p=doc.add_paragraph(str(op.get("text","")),style=op.get("style")); _format_paragraph(p,op)
    elif a in ("append_page_break","add_page_break"): doc.add_page_break()
    elif a=="add_table":
        rows=op.get("rows",[]); cols=max((len(r) for r in rows),default=int(op.get("cols",1)))
        t=doc.add_table(rows=max(len(rows),1),cols=cols); t.style=op.get("style","Table Grid")
        # Write data before merge so merged-cell collapse cannot invalidate row/column indexing.
        for ri,row in enumerate(rows):
            for ci,val in enumerate(row): t.cell(ri,ci).text=str(val)
        for merge in op.get("merges",[]):
            if isinstance(merge,dict):
                sr,sc,er,ec=(int(merge[k]) for k in ("start_row","start_col","end_row","end_col"))
            else:
                sr,sc,er,ec=map(int,merge)
            t.cell(sr,sc).merge(t.cell(er,ec))
        if op.get("widths_cm"): set_table_layout(t,op["widths_cm"])
    elif a in ("set_cell","set_table_cell"):
        ti=_idx(op,"table","table_index"); doc.tables[ti].cell(int(op["row"]),int(op["col"])).text=str(op.get("text",""))
    elif a=="add_table_row":
        t=doc.tables[_idx(op,"table","table_index")]; row=t.add_row()
        for i,v in enumerate(op.get("values",[])[:len(row.cells)]): row.cells[i].text=str(v)
    elif a in ("merge_cells","merge_table_cells"):
        t=doc.tables[_idx(op,"table","table_index")]; t.cell(int(op["start_row"]),int(op["start_col"])).merge(t.cell(int(op["end_row"]),int(op["end_col"])))
    elif a=="set_table_layout":
        t=doc.tables[_idx(op,"table","table_index")]; set_table_layout(t,op["widths_cm"])
    elif a=="set_margins":
        sections=doc.sections if op.get("all_sections",False) else [doc.sections[int(op.get("section",0))]]
        for sec in sections:
            for key,attr in (("top_cm","top_margin"),("bottom_cm","bottom_margin"),("left_cm","left_margin"),("right_cm","right_margin")):
                if key in op: setattr(sec,attr,Cm(float(op[key])))
    elif a=="set_section":
        sec=doc.sections[int(op.get("section",0))]
        set_section(sec,orientation=op.get("orientation"),start_type=op.get("start_type"),
                    top_cm=op.get("top_cm"),bottom_cm=op.get("bottom_cm"),left_cm=op.get("left_cm"),right_cm=op.get("right_cm"),
                    header_linked_to_previous=op.get("header_linked_to_previous"),
                    footer_linked_to_previous=op.get("footer_linked_to_previous"),
                    different_first_page_header_footer=op.get("different_first_page_header_footer"))
    elif a in ("set_header_text","set_footer_text"):
        kind="header" if a=="set_header_text" else "footer"
        p=_header_footer_paragraph(doc.sections[int(op.get("section",0))],kind,int(op.get("paragraph",0)))
        p.text=str(op.get("text",""))
    elif a=="add_page_field":
        kind=str(op.get("location","footer")).lower()
        if kind not in {"header","footer"}: raise ValueError("location must be header or footer")
        p=_header_footer_paragraph(doc.sections[int(op.get("section",0))],kind,int(op.get("paragraph",0)))
        if op.get("clear",False): p.clear()
        add_page_field(p,prefix=str(op.get("prefix","")),suffix=str(op.get("suffix","")),font_size_pt=op.get("size_pt"))
        if op.get("align"): p.alignment=ALIGN[op["align"]]
    elif a=="add_picture":
        p=_paragraph(doc,op) if ("paragraph" in op or "index" in op) else doc.add_paragraph(); run=p.add_run(); kwargs={}
        if "width_in" in op: kwargs["width"]=Inches(float(op["width_in"]))
        if "height_in" in op: kwargs["height"]=Inches(float(op["height_in"]))
        run.add_picture(str(op["path"]),**kwargs)
        if op.get("align"): p.alignment=ALIGN[op["align"]]
    else: raise ValueError(f"unsupported DOCX operation: {a}")

def main():
    p=argparse.ArgumentParser(description="Apply precise, ordered DOCX edits from JSON without rebuilding the document.")
    p.add_argument("input"); p.add_argument("operations",help="JSON array or {operations:[...]}"); p.add_argument("output"); a=p.parse_args()
    spec=json.loads(Path(a.operations).read_text(encoding="utf-8")); ops=spec.get("operations",[]) if isinstance(spec,dict) else spec
    if not isinstance(ops,list): raise ValueError("operations must be a JSON array")
    doc=Document(a.input)
    for i,op in enumerate(ops,1):
        try: apply_operation(doc,op)
        except Exception as exc: raise RuntimeError(f"operation #{i} failed: {op}") from exc
    Path(a.output).parent.mkdir(parents=True,exist_ok=True); doc.save(a.output)
    print(json.dumps({"output":str(Path(a.output).resolve()),"operations":len(ops)},ensure_ascii=False))
if __name__=="__main__": main()
