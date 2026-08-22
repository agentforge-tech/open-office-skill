#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
_self_dir=str(_P(__file__).resolve().parent)
_sys.path=[p for p in _sys.path if p not in ("",_self_dir)]

import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON  # noqa: F401

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches,Pt

def _action(op): return op.get("op") or op.get("action") or (_ for _ in ()).throw(ValueError("operation requires 'op'"))
def _slide_idx(op): return int(op.get("slide",op.get("slide_index")))
def _shape(slide,op):
    name=op.get("shape_name")
    if name:
        for s in slide.shapes:
            if s.name==name: return s
        raise ValueError(f"shape not found: {name}")
    idx=op.get("shape",op.get("shape_index"))
    if idx is None: raise ValueError("shape selector required")
    return slide.shapes[int(idx)]
def _rgb(v): return RGBColor.from_string(str(v).replace("#",""))
def _delete_slide(prs,idx):
    slide_id=prs.slides._sldIdLst[int(idx)]; prs.part.drop_rel(slide_id.rId); prs.slides._sldIdLst.remove(slide_id)
def _format_text(sh,op):
    if not sh.has_text_frame: raise ValueError("shape has no text frame")
    align=op.get("align",op.get("alignment"))
    for p in sh.text_frame.paragraphs:
        if align: p.alignment={"left":PP_ALIGN.LEFT,"center":PP_ALIGN.CENTER,"right":PP_ALIGN.RIGHT}[align]
        for r in p.runs:
            font=op.get("font",op.get("font_name")); size=op.get("size_pt",op.get("font_size"))
            if font: r.font.name=font
            if size is not None: r.font.size=Pt(float(size))
            if "bold" in op: r.font.bold=bool(op["bold"])
            if "italic" in op: r.font.italic=bool(op["italic"])
            if "color" in op: r.font.color.rgb=_rgb(op["color"])

def apply_operation(prs,op):
    a=_action(op)
    if a=="add_slide": prs.slides.add_slide(prs.slide_layouts[int(op.get("layout",6))]); return
    if a=="delete_slide": _delete_slide(prs,_slide_idx(op)); return
    slide=prs.slides[_slide_idx(op)]
    if a=="add_textbox":
        sh=slide.shapes.add_textbox(Inches(float(op.get("left_in",op.get("left",1)))),Inches(float(op.get("top_in",op.get("top",1)))),Inches(float(op.get("width_in",op.get("width",4)))),Inches(float(op.get("height_in",op.get("height",1)))))
        sh.text=str(op.get("text",""));
        if op.get("name"): sh.name=op["name"]
        _format_text(sh,op)
    elif a=="add_image":
        kwargs={};
        if "width_in" in op or "width" in op: kwargs["width"]=Inches(float(op.get("width_in",op.get("width"))))
        if "height_in" in op or "height" in op: kwargs["height"]=Inches(float(op.get("height_in",op.get("height"))))
        sh=slide.shapes.add_picture(str(op["path"]),Inches(float(op.get("left_in",op.get("left",1)))),Inches(float(op.get("top_in",op.get("top",1)))),**kwargs)
        if op.get("name"): sh.name=op["name"]
    else:
        sh=_shape(slide,op)
        if a in ("set_shape_text","set_text"):
            if not sh.has_text_frame: raise ValueError("shape has no text frame")
            sh.text=str(op.get("text",""))
        elif a in ("set_text_style","format_text"): _format_text(sh,op)
        elif a=="move_resize":
            for k,attr in (("left_in","left"),("top_in","top"),("width_in","width"),("height_in","height")):
                alt=k.replace("_in",""); val=op.get(k,op.get(alt))
                if val is not None: setattr(sh,attr,Inches(float(val)))
        elif a=="set_fill": sh.fill.solid(); sh.fill.fore_color.rgb=_rgb(op["color"])
        elif a=="set_line":
            sh.line.color.rgb=_rgb(op["color"])
            if "width_pt" in op: sh.line.width=Pt(float(op["width_pt"]))
        elif a=="delete_shape": el=sh._element; el.getparent().remove(el)
        elif a=="rename_shape": sh.name=op["name"]
        else: raise ValueError(f"unsupported PPTX operation: {a}")

def main():
    p=argparse.ArgumentParser(description="Apply precise, ordered PPTX edits from JSON without rebuilding the presentation.")
    p.add_argument("input"); p.add_argument("operations",help="JSON array or {operations:[...]}"); p.add_argument("output"); a=p.parse_args()
    spec=json.loads(Path(a.operations).read_text(encoding="utf-8")); ops=spec.get("operations",[]) if isinstance(spec,dict) else spec
    if not isinstance(ops,list): raise ValueError("operations must be a JSON array")
    prs=Presentation(a.input)
    for i,op in enumerate(ops,1):
        try: apply_operation(prs,op)
        except Exception as exc: raise RuntimeError(f"operation #{i} failed: {op}") from exc
    Path(a.output).parent.mkdir(parents=True,exist_ok=True); prs.save(a.output)
    print(json.dumps({"output":str(Path(a.output).resolve()),"operations":len(ops)},ensure_ascii=False))
if __name__=="__main__": main()
